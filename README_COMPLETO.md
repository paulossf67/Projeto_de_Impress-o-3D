# Sistema de Impressão 3D - Documentação Completa

## 📋 Índice
1. [Visão Geral](#visão-geral)
2. [Instalação](#instalação)
3. [Arquitetura](#arquitetura)
4. [Componentes](#componentes)
5. [API REST](#api-rest)
6. [Autenticação](#autenticação)
7. [Uso](#uso)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

**Sistema de Impressão 3D** é uma plataforma completa e profissional para gerenciamento de impressoras 3D, desenvolvimento de modelos e análise de impressões.

### Características Principais

- ✅ **Geração de Modelos**: Engrenagens, texto 3D, relevos de fotos
- ✅ **Gerenciamento Completo**: BD SQLite com histórico
- ✅ **Múltiplas Interfaces**: CLI, Web, GUI, API REST
- ✅ **IA Integrada**: Claude para assistência
- ✅ **Monitoramento**: OctoPrint + Alertas em tempo real
- ✅ **Backup Automático**: Compressão + Restauração
- ✅ **Autenticação**: JWT + Permissões por Role
- ✅ **Relatórios**: PDF, TXT, CSV com análises

---

## 🚀 Instalação

### Pré-requisitos

```bash
Python 3.8+
pip
CadQuery (para geometria)
trimesh (para manipulação de malhas)
```

### Setup Rápido

```bash
# 1. Clonar/Descarregar
cd "g:\Python\Projeto_de_Impressão 3D"

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Criar diretórios necessários
mkdir -p dados saidas saidas/relatorios

# 4. Testar instalação
python exemplo_tudo_integrado.py
```

### requirements.txt

```
cadquery==2.3.0
trimesh==3.17.1
numpy==1.24.0
pillow==9.5.0
customtkinter==5.0.0
streamlit==1.28.0
plotly==5.17.0
fastapi==0.104.0
uvicorn==0.24.0
pydantic==2.4.0
pyjwt==2.8.0
requests==2.31.0
click==8.1.7
anthropic==0.7.0
```

---

## 🏗️ Arquitetura

```
Sistema 3D
├── Core (Geometria)
│   ├── engrenagens.py      (Perfil evolvente)
│   ├── texto.py            (Extrusão de texto)
│   └── relevo.py           (Lithophane + Heightmap)
│
├── Manipulação
│   ├── manipulacao.py      (Validação, transformação)
│   └── exportar.py         (STL, OBJ, PLY, 3MF)
│
├── Dados
│   ├── banco_dados.py      (SQLite + Histórico)
│   ├── gerenciador_presets.py (Configurações salvas)
│   └── gerenciador_backup.py  (Backup automático)
│
├── Integração
│   ├── octoprint_client.py  (Impressoras)
│   ├── fatiador_integrado.py (Slicer)
│   ├── sistema_alertas.py   (Monitoramento)
│   └── assistente_ia.py     (Claude)
│
├── Interfaces
│   ├── cli.py              (Linha de comando)
│   ├── main.py             (GUI CustomTkinter)
│   ├── dashboard_streamlit.py (Web básico)
│   ├── dashboard_avancado.py  (Web com gráficos)
│   └── api_rest.py         (FastAPI)
│
├── Autenticação
│   └── autenticacao.py     (JWT + Permissões)
│
└── Utilitários
    ├── visualizador_3d.py      (Preview)
    ├── visualizador_3d_gui.py  (Preview na GUI)
    └── gerador_relatorios_pdf.py (Exportações)
```

---

## 📦 Componentes Principais

### 1. **Engrenagens**
```python
from geometria import Engrenagem

eng = Engrenagem(modulo=2.0, num_dentes=20)
modelo = eng.gerar_modelo_3d()
modelo.export("engrenagem.stl")
```

### 2. **Texto 3D**
```python
from geometria import Texto3D

texto = Texto3D("Olá Mundo", tamanho=20, altura=5)
modelo = texto.gerar_texto_3d()
modelo.export("texto.stl")
```

### 3. **Banco de Dados**
```python
from banco_dados import BancoDados

db = BancoDados()
modelo_id = db.salvar_modelo(
    tipo="engrenagem",
    nome="Engrenagem 20T",
    caminho_arquivo="engrenagem.stl",
    parametros={"modulo": 2.0, "dentes": 20}
)
```

### 4. **Presets**
```python
from gerenciador_presets import GerenciadorPresets

presets = GerenciadorPresets(db)
parametros = presets.aplicar_preset("engrenagem_media")
```

### 5. **Alertas**
```python
from sistema_alertas import SistemaAlertas

alertas = SistemaAlertas(db)
alertas.adicionar_impressora_octoprint("Prusa", "http://192.168.1.100:5000", "api-key")
alertas.iniciar_monitoramento()  # Executa em background
```

### 6. **Backup**
```python
from gerenciador_backup import GerenciadorBackup

backup = GerenciadorBackup()
backup.criar_backup_manual()
backup.iniciar_backup_automatico(intervalo_horas=24)
```

---

## 🌐 API REST

### Iniciar Servidor

```bash
python api_rest.py
# 🚀 http://localhost:8000
# 📚 Docs: http://localhost:8000/docs
```

### Endpoints Principais

#### Health Check
```bash
GET /health
```

#### Modelos
```bash
GET /api/modelos              # Listar modelos
GET /api/modelos/1            # Detalhes do modelo
POST /api/modelos             # Criar modelo
DELETE /api/modelos/1         # Deletar modelo
```

#### Impressões
```bash
GET /api/impressoes           # Listar
POST /api/impressoes          # Registrar
PATCH /api/impressoes/1       # Atualizar
```

#### Presets
```bash
GET /api/presets              # Listar
POST /api/presets             # Criar
DELETE /api/presets/nome      # Deletar
```

#### Geração
```bash
POST /api/gerar/engrenagem    # Gerar engrenagem
POST /api/gerar/texto         # Gerar texto 3D
POST /api/fatiar              # Fatiar STL
```

#### Alertas
```bash
GET /api/alertas              # Listar alertas
GET /api/alertas/status       # Status geral
POST /api/alertas/octoprint   # Adicionar impressora
```

#### Backup
```bash
POST /api/backup              # Criar backup
GET /api/backup/listar        # Listar backups
POST /api/backup/restaurar    # Restaurar
```

#### Relatórios
```bash
GET /api/relatorios/modelos   # Relatório modelos
GET /api/relatorios/impressoes # Relatório impressões
GET /api/relatorios/completo  # Relatório completo
GET /api/relatorios/csv/modelos # CSV de modelos
```

#### Estatísticas
```bash
GET /api/stats                # Estatísticas gerais
```

---

## 🔐 Autenticação

### Setup

```python
from autenticacao import GerenciadorAutenticacao, PermissaoManager

auth = GerenciadorAutenticacao()

# Usuário padrão criado automaticamente
# username: admin
# password: admin123
```

### Criar Usuário

```python
auth.criar_usuario("paulo", "paulo@email.com", "senha123", role="editor")
```

### Fazer Login

```python
token = auth.autenticar("paulo", "senha123")
# token = "eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### Usar Token na API

```bash
curl -H "Authorization: Bearer TOKEN" http://localhost:8000/api/modelos
```

### Roles e Permissões

```
ADMIN - Acesso completo
EDITOR - Criar/editar modelos, impressões, presets
VIEWER - Apenas leitura
```

---

## 📖 Uso

### Via CLI

```bash
# Gerar engrenagem
python -m interface.cli engrenagem gerar-engrenagem --dentes 20

# Gerar texto
python -m interface.cli texto gerar-etiqueta --texto "TESTE"

# Validar malha
python -m interface.cli malha validar arquivo.stl

# Ver todos os comandos
python -m interface.cli --help
```

### Via GUI

```bash
python main.py
```

**Menu:**
- Início (home screen)
- Gerar → Engrenagem / Texto / Etiqueta
- Ferramentas → Validar / Simplificar
- Configuração → Preferências / Sobre

### Via Web Dashboard

```bash
streamlit run dashboard_avancado.py
# http://localhost:8501
```

**Páginas:**
1. Início (métricas + gráficos)
2. Modelos (histórico filtrado)
3. Impressões (análises)
4. Presets (gerenciador)
5. Relatórios (análises avançadas)

### Via IA

```bash
python assistente_ia.py
# Chat com Claude usando linguagem natural
```

### Via API

```python
import requests

# Gerar engrenagem via API
response = requests.post(
    "http://localhost:8000/api/gerar/engrenagem",
    json={
        "modulo": 2.0,
        "num_dentes": 20,
        "angulo_pressao": 20,
        "profundidade": 5,
        "face_width": 10
    }
)

print(response.json())
```

---

## 🔧 Troubleshooting

### Problema: "charmap codec can't encode"

**Solução:**
```bash
# Configure encoding UTF-8 no PowerShell
chcp 65001
python script.py
```

### Problema: "CadQuery not found"

**Solução:**
```bash
pip install cadquery --upgrade
```

### Problema: Trimesh API error

**Solução:**
```bash
pip install trimesh --upgrade
# Versão mínima: 3.17.0
```

### Problema: Porta 8000 em uso

**Solução:**
```bash
# Use outra porta
python api_rest.py --port 8001

# Ou mate processo
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Problema: OctoPrint não conecta

**Verificar:**
1. OctoPrint está rodando? (`http://192.168.1.100:5000`)
2. API key está correta? (Configurações → API)
3. Firewall permite conexão?

```python
from octoprint_client import OctoPrintClient

client = OctoPrintClient("http://192.168.1.100:5000", "API_KEY")
print(client.conectado())  # True se OK
```

### Problema: BD corrompido

**Restaurar:**
```python
from gerenciador_backup import GerenciadorBackup

backup = GerenciadorBackup()
backup.restaurar_backup("backup_2024.db.gz")
```

---

## 📊 Arquivos Importantes

| Arquivo | Tamanho | Função |
|---------|---------|--------|
| `banco_dados.py` | 350+ linhas | BD SQLite |
| `api_rest.py` | 400+ linhas | FastAPI endpoints |
| `autenticacao.py` | 300+ linhas | JWT + Users |
| `sistema_alertas.py` | 350+ linhas | Monitoramento |
| `gerenciador_backup.py` | 350+ linhas | Backup automático |
| `dashboard_avancado.py` | 500+ linhas | Web com Streamlit |

---

## 🚀 Deploy em Produção

### Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "api_rest:app", "--host", "0.0.0.0"]
```

### Docker Compose

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./dados:/app/dados
      - ./saidas:/app/saidas
  
  web:
    build: .
    command: streamlit run dashboard_avancado.py --server.port 8501
    ports:
      - "8501:8501"
```

---

## 📞 Suporte

- **Issues**: Reporte bugs no GitHub
- **Documentação**: Veja arquivos `.md` na pasta `docs/`
- **API Docs**: `http://localhost:8000/docs` (Swagger)
- **Exemplos**: Pasta `exemplos/`

---

## 📄 Licença

MIT License - Use livremente em projetos comerciais e pessoais

---

## 🎓 Aprenda Mais

- [CadQuery Docs](https://cadquery.readthedocs.io/)
- [Trimesh Docs](https://trimesh.org/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://streamlit.io/)

---

**Versão 2.0 - Sistema Completo de Impressão 3D** 🖨️
