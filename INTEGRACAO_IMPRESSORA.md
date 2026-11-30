# Integração com Impressora 3D

Guia para conectar o sistema de impressão 3D com sua impressora.

---

## 🖨️ Impressoras Suportadas

### Firmware Marlin
- Prusa i3 MK3S+
- Ender 3
- Ender 5
- Creality CR-10
- Anycubic i3 Mega

### Firmware Klipper
- Voron
- Prusa i3 MK3S+ com Klipper
- Creality com placa BTT

### Conexão via OctoPrint
- Funciona com **qualquer impressora**
- Interface web
- Monitoramento em tempo real

---

## 🔌 Opção 1: OctoPrint (Recomendado)

### Instalação do OctoPrint

1. **Raspberry Pi com OctoPrint**
```bash
# Em um Raspberry Pi ou Linux
curl https://get.octoprint.org -o get-octoprint.py
sudo python3 get-octoprint.py
```

2. **Docker (Qualquer máquina)**
```bash
docker pull octoprint/octoprint
docker run -d -p 5000:5000 --device /dev/ttyUSB0 octoprint/octoprint
```

3. **Acesso**: http://seu-rasp-ip:5000

### Configurar Impressora

1. Abra OctoPrint
2. Vá para: Configurações → Configuração → Impressora
3. Selecione seu modelo
4. Configure porta serial (Ex: /dev/ttyUSB0 ou COM3)
5. Teste conexão

### Usar com nosso Sistema

```python
from integracao_impressora import OctoPrintClient

# Conectar
cliente = OctoPrintClient("http://seu-rasp-ip:5000", api_key="sua-chave-api")

# Enviar arquivo
cliente.enviar_arquivo("modelo.gcode", selecionar_e_imprimir=False)

# Iniciar impressão
cliente.iniciar_impressao("modelo.gcode")

# Monitorar progresso
info = cliente.obter_info()
print(f"Progresso: {info['progress']}%")
print(f"Temperatura: {info['temperatura_atual']}°C")

# Pausar/Retomar
cliente.pausar()
cliente.retomar()

# Cancelar
cliente.cancelar()
```

---

## 🔌 Opção 2: Moonraker (Klipper)

### Instalação do Moonraker

```bash
# No seu Raspberry Pi
git clone https://github.com/Arksine/moonraker.git
cd moonraker
./scripts/install-moonraker.sh
```

### Configurar

Edite `/home/pi/moonraker.conf`:

```ini
[server]
host: 0.0.0.0
port: 7125

[file_manager]
enable_object_processing: True

[update_manager]
enable_auto_refresh: True
```

### Usar com nosso Sistema

```python
from integracao_impressora import MoonrakerClient

# Conectar
cliente = MoonrakerClient("http://seu-rasp-ip:7125")

# Enviar arquivo
cliente.enviar_arquivo("modelo.gcode")

# Iniciar
cliente.iniciar_impressao("modelo.gcode")

# Status
status = cliente.obter_status()
```

---

## 🔌 Opção 3: Conexão Direta (Via Serial/USB)

### Setup Mínimo

```python
from integracao_impressora import ImpressoraDirecta

# Conectar via USB
impressora = ImpressoraDirecta(
    porta="COM3",  # Windows: COM3, Linux: /dev/ttyUSB0, Mac: /dev/tty.usbserial
    velocidade=115200
)

# Enviar G-code
impressora.enviar("G28")  # Home
impressora.enviar("G0 X10 Y10")  # Mover

# Arquivos
impressora.enviar_arquivo("modelo.gcode")
```

---

## 📝 Fluxo Completo: Da Descrição à Impressão

```
1. Descrever o que quer (IA)
   👤: "Uma engrenagem de 20 dentes"
   
2. Gerar modelo 3D
   🔧: assistente_ia.py gera engrenagem.stl
   
3. Fatiar com slicer
   ⚙️: integracao_slicer.py gera gcode
   
4. Enviar para impressora
   📤: integracao_impressora.py envia
   
5. Monitorar impressão
   📊: Visualizar progresso em tempo real
   
6. Pronto!
   ✅: Peça impressa
```

### Script Exemplo

```python
from assistente_autonomo import AssistenteAutonomo
from integracao_slicer import SlicerManager
from integracao_impressora import OctoPrintClient

# 1. Gerar modelo
assistente = AssistenteAutonomo()
assistente.adicionar_requisicao(
    "engrenagem",
    {"modulo": 2.0, "num_dentes": 20}
)

# 2. Fatiar
slicer = SlicerManager("prusa")
gcode = slicer.fatiar("engrenagem.stl", "PLA")

# 3. Enviar e imprimir
octoprint = OctoPrintClient("http://rasp-ip:5000", "api-key")
octoprint.enviar_arquivo(gcode, selecionar_e_imprimir=True)

# 4. Monitorar
while True:
    info = octoprint.obter_info()
    print(f"Progresso: {info['progress']}%")
    
    if info['status'] == 'completo':
        print("Impressão concluída!")
        break
    
    time.sleep(10)
```

---

## 🔧 Implementação da Integração

Criarei um arquivo `integracao_impressora.py` com suporte a:

```python
class OctoPrintClient:
    """Cliente para OctoPrint."""
    
    def __init__(self, url, api_key):
        pass
    
    def enviar_arquivo(self, caminho, selecionar_e_imprimir=False):
        """Envia arquivo G-code."""
        pass
    
    def iniciar_impressao(self, arquivo):
        """Inicia impressão."""
        pass
    
    def obter_info(self):
        """Obtém informações da impressora."""
        pass
    
    def pausar(self):
        """Pausa impressão."""
        pass
    
    def retomar(self):
        """Retoma impressão."""
        pass
    
    def cancelar(self):
        """Cancela impressão."""
        pass


class MoonrakerClient:
    """Cliente para Moonraker (Klipper)."""
    pass


class ImpressoraDirecta:
    """Conexão direta via serial."""
    pass
```

---

## 🎓 Passo a Passo: Prusa + OctoPrint

### 1. Instalar OctoPrint em Raspberry Pi

```bash
# Instalar OS
# Descaregar Raspberry Pi OS Lite
# Gravar em cartão SD

# Conectar ao RPi e executar
curl https://get.octoprint.org -o get-octoprint.py
sudo python3 get-octoprint.py
```

### 2. Configurar Prusa

- Conecte USB ao Prusa
- Abra OctoPrint (http://raspberry-ip:5000)
- Clique em Configurações → Impressora
- Selecione "Prusa i3 MK3S+"
- Configure porta (ex: /dev/ttyUSB0)
- Clique em "Conectar"

### 3. Usar com nosso Sistema

```python
from integracao_impressora import OctoPrintClient

# Conectar
octoprint = OctoPrintClient(
    url="http://raspberry-ip:5000",
    api_key="sua-chave-api"  # Em OctoPrint → Configurações → API
)

# Enviar modelo
octoprint.enviar_arquivo("engrenagem.gcode")
octoprint.iniciar_impressao("engrenagem.gcode")

# Monitorar
while True:
    info = octoprint.obter_info()
    print(f"Temperatura: {info['temp']}°C")
    print(f"Progresso: {info['progress']}%")
```

---

## 📊 Monitoramento

### Dashboard de Impressão

```python
# Monitora impressora em tempo real
class MonitorImpressora:
    def __init__(self, cliente):
        self.cliente = cliente
    
    def relatorio_tempo_real(self):
        """Exibe relatório em tempo real."""
        while True:
            info = self.cliente.obter_info()
            
            print(f"""
Impressora: {info['status']}
Temperatura: {info['temp_atual']}/{info['temp_alvo']}°C
Leito: {info['leito_atual']}/{info['leito_alvo']}°C
Progresso: {info['progress']}%
Tempo restante: {info['tempo_restante']} min
Arquivo: {info['arquivo_atual']}
            """)
            
            time.sleep(5)
```

---

## 🚨 Troubleshooting

| Problema | Solução |
|----------|---------|
| Porta não encontrada | Verificar cabo USB, testar porta em outro aplicativo |
| Velocidade lenta | Usar porta USB 3.0, reduzir velocidade serial |
| Arquivo não envia | Verificar permissões, testar com arquivo menor |
| Sem comunicação | Reiniciar OctoPrint, verificar firewall |
| Temperatura errada | Recalibrar sensor, reinstalar firmware |

---

## ✅ Próximos Passos

1. Escolha sua solução (OctoPrint recomendado)
2. Configure sua impressora
3. Teste a conexão
4. Integre com nosso sistema
5. Aproveite! 🎉

---

**Mais informações:**
- OctoPrint: https://octoprint.org
- Moonraker: https://github.com/Arksine/moonraker
- Prusa: https://www.prusa3d.com
