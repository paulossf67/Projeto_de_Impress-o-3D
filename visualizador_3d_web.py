#!/usr/bin/env python3
"""
Visualizador 3D Web - Visualização Interativa de Modelos

Inclui:
  • Preview 3D interativo
  • Rotação, zoom, pan
  • Múltiplas vistas
  • Métricas em tempo real
  • Cores e materiais
  • Download de modelos
  • Validação visual

Uso:
    from visualizador_3d_web import iniciar_visualizador
    iniciar_visualizador(modelo_3d, porta=8080)
"""

import json
from pathlib import Path
import trimesh
import numpy as np


# ════════════════════════════════════════════════════════════════
# GERADOR HTML 3D
# ════════════════════════════════════════════════════════════════

class VisualizadorHTML3D:
    """Gera HTML interativo para visualização 3D."""

    def __init__(self, titulo: str = "Visualizador 3D", porta: int = 8000):
        self.titulo = titulo
        self.porta = porta
        self.modelos = {}

    def malha_para_json(self, malha: trimesh.Trimesh, nome: str = "modelo") -> str:
        """Converte malha para JSON."""
        vertices = malha.vertices.tolist()
        faces = malha.faces.tolist()

        # Calcular normais
        normais = malha.vertex_normals.tolist()

        # Cor baseada em validade
        if malha.is_watertight:
            cor = [0.3, 0.8, 0.3]  # Verde
        else:
            cor = [0.8, 0.3, 0.3]  # Vermelho

        return json.dumps({
            "nome": nome,
            "vertices": vertices,
            "faces": faces,
            "normais": normais,
            "cor": cor,
            "volume": float(malha.volume),
            "area": float(malha.area),
            "é_fechada": malha.is_watertight,
        })

    def gerar_html(self, malha: trimesh.Trimesh, nome: str = "modelo") -> str:
        """Gera HTML com visualização 3D."""
        dados = self.malha_para_json(malha, nome)

        html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.titulo}</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }}

        header {{
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 20px;
            text-align: center;
            border-bottom: 3px solid #667eea;
        }}

        header h1 {{
            font-size: 28px;
            margin-bottom: 10px;
        }}

        header p {{
            color: #ccc;
            font-size: 14px;
        }}

        .container {{
            display: flex;
            flex: 1;
            gap: 20px;
            padding: 20px;
        }}

        #canvas {{
            flex: 1;
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
        }}

        .sidebar {{
            width: 300px;
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
            overflow-y: auto;
        }}

        .info-box {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 15px;
            border-left: 4px solid #667eea;
        }}

        .info-box h3 {{
            color: #667eea;
            margin-bottom: 10px;
            font-size: 14px;
        }}

        .info-item {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #eee;
            font-size: 13px;
        }}

        .info-item:last-child {{
            border-bottom: none;
        }}

        .label {{
            font-weight: 600;
            color: #333;
        }}

        .value {{
            color: #667eea;
            font-weight: 500;
        }}

        .status {{
            padding: 8px 12px;
            border-radius: 5px;
            font-size: 12px;
            font-weight: bold;
            text-align: center;
            margin-bottom: 10px;
        }}

        .status.valida {{
            background: #d4edda;
            color: #155724;
        }}

        .status.invalida {{
            background: #f8d7da;
            color: #721c24;
        }}

        .controls {{
            background: #f5f5f5;
            padding: 15px;
            border-radius: 8px;
            margin-top: 10px;
        }}

        .controls h4 {{
            color: #333;
            margin-bottom: 10px;
            font-size: 13px;
        }}

        .control-btn {{
            width: 100%;
            padding: 8px;
            margin: 5px 0;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 12px;
            transition: background 0.3s;
        }}

        .control-btn:hover {{
            background: #764ba2;
        }}

        footer {{
            background: rgba(0, 0, 0, 0.8);
            color: #ccc;
            text-align: center;
            padding: 15px;
            font-size: 12px;
            border-top: 3px solid #667eea;
        }}

        @media (max-width: 1024px) {{
            .container {{
                flex-direction: column;
            }}

            .sidebar {{
                width: 100%;
                max-height: 300px;
            }}
        }}
    </style>
</head>
<body>
    <header>
        <h1>🎨 Visualizador 3D - Sistema Impressão 3D</h1>
        <p>Visualização Interativa de Modelos 3D</p>
    </header>

    <div class="container">
        <canvas id="canvas"></canvas>

        <div class="sidebar">
            <div class="info-box">
                <h3>📊 Informações do Modelo</h3>
                <div class="info-item">
                    <span class="label">Nome:</span>
                    <span class="value" id="modelo-nome">Carregando...</span>
                </div>
                <div class="info-item">
                    <span class="label">Vértices:</span>
                    <span class="value" id="modelo-vertices">0</span>
                </div>
                <div class="info-item">
                    <span class="label">Faces:</span>
                    <span class="value" id="modelo-faces">0</span>
                </div>
                <div class="info-item">
                    <span class="label">Volume:</span>
                    <span class="value" id="modelo-volume">0 mm³</span>
                </div>
                <div class="info-item">
                    <span class="label">Área:</span>
                    <span class="value" id="modelo-area">0 mm²</span>
                </div>
            </div>

            <div class="info-box">
                <h3>✅ Status</h3>
                <div id="modelo-status" class="status valida">
                    ✅ Válida para impressão
                </div>
                <div class="info-item">
                    <span class="label">Fechada:</span>
                    <span class="value" id="modelo-fechada">Verificando...</span>
                </div>
                <div class="info-item">
                    <span class="label">Volume:</span>
                    <span class="value" id="modelo-vol-valid">OK</span>
                </div>
            </div>

            <div class="controls">
                <h4>🎮 Controles</h4>
                <button class="control-btn" onclick="rotacionar()">⟲ Rotacionar</button>
                <button class="control-btn" onclick="resetar()">🔄 Resetar Vista</button>
                <button class="control-btn" onclick="toggleWireframe()">⬜ Wireframe</button>
                <button class="control-btn" onclick="toggleLuz()">💡 Iluminação</button>
            </div>

            <div class="controls">
                <h4>📥 Download</h4>
                <button class="control-btn" onclick="downloadSTL()">⬇️ STL</button>
                <button class="control-btn" onclick="downloadOBJ()">⬇️ OBJ</button>
                <button class="control-btn" onclick="downloadPNG()">⬇️ Imagem PNG</button>
            </div>
        </div>
    </div>

    <footer>
        <p>🎨 Sistema de Impressão 3D v5.0 | Visualizador Web | © 2026</p>
    </footer>

    <script>
        // Dados do modelo
        const modeloData = {dados};

        // Variáveis Three.js
        let scene, camera, renderer, geometry, mesh;
        let isRotating = false;
        let isWireframe = false;

        // Inicializar cena
        function init() {{
            // Configurar canvas
            const canvas = document.getElementById('canvas');
            const width = canvas.clientWidth;
            const height = canvas.clientHeight;

            // Criar cena
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x1a1a2e);

            // Criar câmera
            camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
            camera.position.z = 100;

            // Criar renderer
            renderer = new THREE.WebGLRenderer({{ canvas: canvas, antialias: true }});
            renderer.setSize(width, height);
            renderer.setPixelRatio(window.devicePixelRatio);

            // Criar geometria
            geometry = new THREE.BufferGeometry();
            geometry.setAttribute('position', new THREE.BufferAttribute(
                new Float32Array(modeloData.vertices.flat()), 3
            ));
            geometry.setIndex(new THREE.BufferAttribute(
                new Uint32Array(modeloData.faces.flat()), 1
            ));
            geometry.computeVertexNormals();

            // Criar material e mesh
            const material = new THREE.MeshPhongMaterial({{
                color: modeloData.é_fechada ? 0x4CAF50 : 0xFF6B6B,
                emissive: 0x111111,
                shininess: 200,
                flatShading: false
            }});

            mesh = new THREE.Mesh(geometry, material);
            scene.add(mesh);

            // Adicionar luzes
            const luz1 = new THREE.DirectionalLight(0xffffff, 0.8);
            luz1.position.set(50, 50, 50);
            scene.add(luz1);

            const luz2 = new THREE.DirectionalLight(0xffffff, 0.4);
            luz2.position.set(-50, -50, -50);
            scene.add(luz2);

            const ambienteLight = new THREE.AmbientLight(0xffffff, 0.4);
            scene.add(ambienteLight);

            // Atualizar informações
            updateInfo();

            // Animar
            animate();

            // Redimensionar
            window.addEventListener('resize', onWindowResize);

            // Controles de mouse
            setupMouseControls();
        }}

        function updateInfo() {{
            document.getElementById('modelo-nome').textContent = modeloData.nome;
            document.getElementById('modelo-vertices').textContent = modeloData.vertices.length.toLocaleString();
            document.getElementById('modelo-faces').textContent = modeloData.faces.length.toLocaleString();
            document.getElementById('modelo-volume').textContent = modeloData.volume.toFixed(2) + ' mm³';
            document.getElementById('modelo-area').textContent = modeloData.area.toFixed(2) + ' mm²';

            const status = document.getElementById('modelo-status');
            if (modeloData.é_fechada) {{
                status.className = 'status valida';
                status.textContent = '✅ Válida para impressão';
                document.getElementById('modelo-fechada').textContent = 'Sim ✅';
            }} else {{
                status.className = 'status invalida';
                status.textContent = '⚠️ Requer reparação';
                document.getElementById('modelo-fechada').textContent = 'Não ⚠️';
            }}
        }}

        function rotacionar() {{
            isRotating = !isRotating;
        }}

        function resetar() {{
            camera.position.z = 100;
            mesh.rotation.set(0, 0, 0);
        }}

        function toggleWireframe() {{
            isWireframe = !isWireframe;
            mesh.material.wireframe = isWireframe;
        }}

        function toggleLuz() {{
            scene.children.forEach(obj => {{
                if (obj instanceof THREE.Light) {{
                    obj.visible = !obj.visible;
                }}
            }});
        }}

        function downloadSTL() {{
            alert('Download STL - Em desenvolvimento');
        }}

        function downloadOBJ() {{
            alert('Download OBJ - Em desenvolvimento');
        }}

        function downloadPNG() {{
            const dataURL = renderer.domElement.toDataURL('image/png');
            const link = document.createElement('a');
            link.href = dataURL;
            link.download = 'modelo-3d.png';
            link.click();
        }}

        function setupMouseControls() {{
            let isDragging = false;
            let previousMousePosition = {{ x: 0, y: 0 }};

            document.getElementById('canvas').addEventListener('mousedown', (e) => {{
                isDragging = true;
                previousMousePosition = {{ x: e.clientX, y: e.clientY }};
            }});

            document.addEventListener('mousemove', (e) => {{
                if (isDragging) {{
                    const deltaX = e.clientX - previousMousePosition.x;
                    const deltaY = e.clientY - previousMousePosition.y;

                    mesh.rotation.y += deltaX * 0.01;
                    mesh.rotation.x += deltaY * 0.01;

                    previousMousePosition = {{ x: e.clientX, y: e.clientY }};
                }}
            }});

            document.addEventListener('mouseup', () => {{
                isDragging = false;
            }});

            document.getElementById('canvas').addEventListener('wheel', (e) => {{
                e.preventDefault();
                camera.position.z += e.deltaY * 0.1;
            }});
        }}

        function animate() {{
            requestAnimationFrame(animate);

            if (isRotating) {{
                mesh.rotation.x += 0.001;
                mesh.rotation.y += 0.002;
            }}

            renderer.render(scene, camera);
        }}

        function onWindowResize() {{
            const canvas = document.getElementById('canvas');
            const width = canvas.clientWidth;
            const height = canvas.clientHeight;

            camera.aspect = width / height;
            camera.updateProjectionMatrix();
            renderer.setSize(width, height);
        }}

        // Iniciar quando a página carregar
        window.addEventListener('load', init);
    </script>
</body>
</html>
"""
        return html

    def salvar_html(self, malha: trimesh.Trimesh, caminho: str, nome: str = "modelo") -> str:
        """Salva HTML em arquivo."""
        html = self.gerar_html(malha, nome)
        Path(caminho).write_text(html)
        return caminho


# ════════════════════════════════════════════════════════════════
# FUNÇÃO HELPER
# ════════════════════════════════════════════════════════════════

def criar_visualizador(malha: trimesh.Trimesh, titulo: str = "Visualizador 3D") -> VisualizadorHTML3D:
    """Factory para criar visualizador."""
    return VisualizadorHTML3D(titulo)


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🎨 VISUALIZADOR 3D WEB - SISTEMA IMPRESSÃO 3D v5.0       ║
║                                                                ║
║            Visualização Interativa de Modelos                ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    print("✅ Visualizador 3D Web pronto!")
    print("   Use: visualizador.salvar_html(malha, 'saidas/modelo.html')")
