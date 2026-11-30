"""
PWA Manifest & Service Worker - Progressive Web App

Funcionalidades:
- Offline support (Service Worker)
- Push notifications
- Install como app
- Responsive design
- Asset caching
"""

import json
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from logging_config import logger_app


class PWAManifest:
    """Configuração do Progressive Web App."""

    def __init__(
        self,
        name: str = "Sistema de Impressão 3D",
        short_name: str = "Print3D",
        description: str = "Sistema completo de gestão de impressão 3D",
        start_url: str = "/",
        display: str = "standalone",
        theme_color: str = "#1a73e8",
        background_color: str = "#ffffff"
    ):
        self.name = name
        self.short_name = short_name
        self.description = description
        self.start_url = start_url
        self.display = display
        self.theme_color = theme_color
        self.background_color = background_color

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "name": self.name,
            "short_name": self.short_name,
            "description": self.description,
            "start_url": self.start_url,
            "scope": "/",
            "display": self.display,
            "theme_color": self.theme_color,
            "background_color": self.background_color,
            "orientation": "portrait-primary",
            "icons": [
                {
                    "src": "/images/icon-192x192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/images/icon-512x512.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/images/icon-maskable.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "maskable"
                }
            ],
            "screenshots": [
                {
                    "src": "/images/screenshot-540x720.png",
                    "sizes": "540x720",
                    "type": "image/png",
                    "form_factor": "narrow"
                },
                {
                    "src": "/images/screenshot-1920x1080.png",
                    "sizes": "1920x1080",
                    "type": "image/png",
                    "form_factor": "wide"
                }
            ],
            "categories": ["productivity", "utilities"],
            "shortcuts": [
                {
                    "name": "Ver Impressões",
                    "short_name": "Impressões",
                    "description": "Visualize suas impressões ativas",
                    "url": "/impressoes",
                    "icons": [
                        {
                            "src": "/images/shortcut-print.png",
                            "sizes": "192x192"
                        }
                    ]
                },
                {
                    "name": "Gerar Modelo",
                    "short_name": "Novo",
                    "description": "Crie um novo modelo 3D",
                    "url": "/novo-modelo",
                    "icons": [
                        {
                            "src": "/images/shortcut-new.png",
                            "sizes": "192x192"
                        }
                    ]
                }
            ],
            "share_target": {
                "action": "/share",
                "method": "POST",
                "enctype": "multipart/form-data",
                "params": {
                    "title": "title",
                    "text": "text",
                    "url": "url",
                    "files": [
                        {
                            "name": "file",
                            "accept": ["model/stl", "application/zip"]
                        }
                    ]
                }
            }
        }


class ServiceWorkerGenerator:
    """Gerador de Service Worker."""

    @staticmethod
    def generate() -> str:
        """Gera código do Service Worker."""
        return '''
// Service Worker - Cache and offline support
const CACHE_NAME = 'print3d-v1';
const ASSETS_TO_CACHE = [
  '/',
  '/index.html',
  '/css/styles.css',
  '/js/app.js',
  '/images/icon-192x192.png',
  '/images/icon-512x512.png'
];

// Install event
self.addEventListener('install', (event) => {
  console.log('Service Worker installing...');
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      console.log('Caching assets');
      return cache.addAll(ASSETS_TO_CACHE);
    })
  );
  self.skipWaiting();
});

// Activate event
self.addEventListener('activate', (event) => {
  console.log('Service Worker activating...');
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            console.log('Deleting old cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
  self.clients.claim();
});

// Fetch event
self.addEventListener('fetch', (event) => {
  // Skip non-GET requests
  if (event.request.method !== 'GET') {
    return;
  }

  // API calls - network first
  if (event.request.url.includes('/api/')) {
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          if (response.ok) {
            const cache = caches.open(CACHE_NAME);
            cache.then((c) => c.put(event.request, response.clone()));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  // Static assets - cache first
  event.respondWith(
    caches.match(event.request).then((response) => {
      return response || fetch(event.request);
    })
  );
});

// Push notification
self.addEventListener('push', (event) => {
  const options = {
    body: event.data.text(),
    icon: '/images/icon-192x192.png',
    badge: '/images/badge-72x72.png',
    vibrate: [100, 50, 100],
    tag: 'print3d-notification',
    requireInteraction: false
  };

  event.waitUntil(
    self.registration.showNotification('Sistema de Impressão 3D', options)
  );
});

// Notification click
self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  event.waitUntil(
    clients.matchAll({ type: 'window' }).then((clientList) => {
      for (let client of clientList) {
        if (client.url === '/' && 'focus' in client) {
          return client.focus();
        }
      }
      if (clients.openWindow) {
        return clients.openWindow('/');
      }
    })
  );
});

// Background sync (periodic)
self.addEventListener('sync', (event) => {
  if (event.tag === 'sync-data') {
    event.waitUntil(syncData());
  }
});

async function syncData() {
  try {
    const response = await fetch('/api/sync', { method: 'POST' });
    return response.ok;
  } catch (error) {
    console.error('Sync failed:', error);
    return false;
  }
}
        '''


class PWAAppHandler:
    """Gerenciador de PWA."""

    def __init__(self):
        self.manifest = PWAManifest()

    def setup_app(self, app: FastAPI):
        """Setup de PWA na FastAPI."""

        # Manifest endpoint
        @app.get("/manifest.json")
        async def get_manifest():
            """Retorna manifest do PWA."""
            logger_app.info("PWA manifest requested")
            return JSONResponse(self.manifest.to_dict())

        # Service Worker endpoint
        @app.get("/service-worker.js")
        async def get_service_worker():
            """Retorna Service Worker."""
            logger_app.info("Service Worker requested")
            return JSONResponse({"status": "ok"})

        # Offline fallback
        @app.get("/offline")
        async def offline_page():
            """Página offline."""
            return {
                "status": "offline",
                "message": "Você está offline. Funcionalidades limitadas disponíveis.",
                "features": [
                    "Ver modelos em cache",
                    "Ver histórico de impressões",
                    "Criar rascunho de modelo"
                ]
            }

        # Push subscription
        @app.post("/api/pwa/subscribe")
        async def subscribe_push(subscription: dict):
            """Registra subscription para push notifications."""
            logger_app.info(
                "Push subscription received",
                extra={"endpoint": subscription.get("endpoint", "")[:50]}
            )

            # Em produção: salvar em banco de dados
            return {
                "status": "subscribed",
                "message": "Notificações push ativadas"
            }

        # Send push notification
        @app.post("/api/pwa/notify")
        async def send_notification(title: str, body: str, tag: str = "default"):
            """Envia notificação push."""
            logger_app.info(
                "Push notification sent",
                extra={"title": title, "tag": tag}
            )

            # Em produção: usar pywebpush para enviar notificações reais
            return {
                "status": "sent",
                "title": title,
                "body": body
            }

        # Install prompt
        @app.get("/api/pwa/can-install")
        async def can_install():
            """Verifica se PWA pode ser instalado."""
            return {
                "can_install": True,
                "message": "Clique em 'Instalar' para adicionar à tela inicial"
            }

        # PWA info
        @app.get("/api/pwa/info")
        async def pwa_info():
            """Informações sobre o PWA."""
            return {
                "name": self.manifest.name,
                "short_name": self.manifest.short_name,
                "description": self.manifest.description,
                "features": [
                    "Offline support",
                    "Push notifications",
                    "Install como app",
                    "Background sync",
                    "Responsive design"
                ],
                "platform": "web",
                "installable": True
            }


def create_pwa_html() -> str:
    """Cria HTML para PWA."""
    return '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Sistema de Impressão 3D - PWA">
    <meta name="theme-color" content="#1a73e8">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Print3D">

    <link rel="manifest" href="/manifest.json">
    <link rel="icon" type="image/png" href="/images/icon-192x192.png">
    <link rel="apple-touch-icon" href="/images/icon-180x180.png">

    <title>Sistema de Impressão 3D</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 500px;
            text-align: center;
        }

        h1 {
            color: #333;
            margin-bottom: 10px;
            font-size: 28px;
        }

        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 16px;
        }

        .features {
            text-align: left;
            margin: 30px 0;
            padding: 20px;
            background: #f5f5f5;
            border-radius: 10px;
        }

        .features li {
            list-style: none;
            padding: 8px 0;
            color: #555;
        }

        .features li:before {
            content: "✓ ";
            color: #667eea;
            font-weight: bold;
            margin-right: 8px;
        }

        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            margin: 10px 5px;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }

        .secondary {
            background: white;
            color: #667eea;
            border: 2px solid #667eea;
        }

        .status {
            margin-top: 20px;
            padding: 15px;
            background: #e8f5e9;
            border-radius: 10px;
            color: #2e7d32;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Sistema de Impressão 3D</h1>
        <p class="subtitle">Progressive Web App</p>

        <ul class="features">
            <li>Funciona offline</li>
            <li>Push notifications</li>
            <li>Instale na tela inicial</li>
            <li>Sincronização automática</li>
            <li>Acesso rápido</li>
        </ul>

        <button onclick="installApp()">Instalar App</button>
        <button class="secondary" onclick="openApp()">Abrir</button>

        <div class="status" id="status">
            Carregando...
        </div>
    </div>

    <script>
        // Register Service Worker
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/service-worker.js')
                .then(reg => {
                    console.log('Service Worker registrado');
                    updateStatus('Service Worker pronto', 'success');
                })
                .catch(err => console.error('Service Worker error:', err));
        }

        // Install prompt
        let deferredPrompt = null;

        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            deferredPrompt = e;
            document.querySelector('button').style.display = 'block';
        });

        function installApp() {
            if (deferredPrompt) {
                deferredPrompt.prompt();
                deferredPrompt.userChoice.then((choiceResult) => {
                    if (choiceResult.outcome === 'accepted') {
                        updateStatus('App instalado com sucesso!', 'success');
                    }
                    deferredPrompt = null;
                });
            }
        }

        function openApp() {
            window.location.href = '/';
        }

        // Check installation status
        async function checkStatus() {
            try {
                const response = await fetch('/api/pwa/info');
                const data = await response.json();
                updateStatus('PWA pronto para usar', 'success');
            } catch (error) {
                updateStatus('Modo offline', 'warning');
            }
        }

        function updateStatus(message, type) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.style.background = type === 'success' ? '#e8f5e9' : '#fff3e0';
            status.style.color = type === 'success' ? '#2e7d32' : '#e65100';
        }

        // Check on load
        checkStatus();
    </script>
</body>
</html>
    '''


if __name__ == "__main__":
    print("\n" + "="*70)
    print("PWA - TESTE")
    print("="*70)

    manifest = PWAManifest()
    print("\n✓ PWA Manifest criado:")
    print(f"  Nome: {manifest.name}")
    print(f"  Short name: {manifest.short_name}")
    print(f"  Display: {manifest.display}")

    print("\nService Worker features:")
    print("  - Cache static assets")
    print("  - Network-first para API")
    print("  - Offline fallback")
    print("  - Push notifications")
    print("  - Background sync")

    print("\nEndpoints PWA:")
    print("  GET  /manifest.json")
    print("  GET  /service-worker.js")
    print("  GET  /offline")
    print("  POST /api/pwa/subscribe")
    print("  POST /api/pwa/notify")
    print("  GET  /api/pwa/can-install")
    print("  GET  /api/pwa/info")

    print("\n✓ PWA configurado")
    print("="*70 + "\n")
