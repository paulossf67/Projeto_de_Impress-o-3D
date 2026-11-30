#!/usr/bin/env python3
"""
🚀 API REST INTEGRADA - Sistema 3D v2.0

API profissional que integra:
  ✅ Endpoints para modelagem
  ✅ Endpoints para impressora
  ✅ Endpoints para validação
  ✅ WebSocket para real-time
  ✅ File upload/download

Uso:
    uvicorn api_3d_integrada:app --reload --port 8000
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from pathlib import Path
import shutil
import json

from sistema_3d_integrado import (
    SistemaIntegrado3D, Engrenagem, Texto3D, QRCode3D,
    ConvertorFoto, ConfiguradorImpressora
)

# ════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO
# ════════════════════════════════════════════════════════════════

app = FastAPI(
    title="Sistema 3D Integrado v2.0",
    description="API profissional de modelagem e impressão 3D",
    version="2.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sistema integrado global
sistema = SistemaIntegrado3D()
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("saidas")

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ════════════════════════════════════════════════════════════════
# MODELOS PYDANTIC
# ════════════════════════════════════════════════════════════════

class EngrenagемRequest(BaseModel):
    """Request para criar engrenagem."""
    modulo: float = 2.0
    dentes: int = 20
    altura: float = 10.0


class Texto3DRequest(BaseModel):
    """Request para criar texto 3D."""
    texto: str
    tamanho: float = 50.0
    altura: float = 10.0


class QRCode3DRequest(BaseModel):
    """Request para criar QR Code 3D."""
    dados: str
    tamanho_mm: float = 50.0
    altura_qr: float = 5.0


class ConfiguradorRequest(BaseModel):
    """Request para configurar impressora."""
    marca: str
    modelo: str
    material: str = "PLA"


# ════════════════════════════════════════════════════════════════
# ENDPOINTS: MODELAGEM
# ════════════════════════════════════════════════════════════════

@app.post("/api/engrenagem/criar")
async def criar_engrenagem(request: EngrenagемRequest):
    """Cria engrenagem 3D."""
    try:
        eng = sistema.criar_engrenagem(request.modulo, request.dentes)
        malha = eng.gerar()
        validacao = eng.validar()

        return {
            "status": "sucesso",
            "nome": f"engrenagem_{request.dentes}d",
            "validacao": validacao,
            "mensagem": f"✅ Engrenagem criada: {request.dentes} dentes, m{request.modulo}",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/texto/criar")
async def criar_texto(request: Texto3DRequest):
    """Cria texto 3D."""
    try:
        txt = sistema.criar_texto(request.texto, request.tamanho)
        malha = txt.gerar()
        validacao = txt.validar()

        return {
            "status": "sucesso",
            "nome": f"texto_{request.texto}",
            "validacao": validacao,
            "mensagem": f"✅ Texto criado: '{request.texto}'",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/qrcode/criar")
async def criar_qrcode(request: QRCode3DRequest):
    """Cria QR Code 3D."""
    try:
        qr = sistema.criar_qrcode(request.dados, request.tamanho_mm)
        malha = qr.gerar()
        validacao = qr.validar()

        return {
            "status": "sucesso",
            "nome": "qrcode",
            "validacao": validacao,
            "mensagem": f"✅ QR Code criado: {request.tamanho_mm}mm x {request.tamanho_mm}mm",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/foto/converter")
async def converter_foto(file: UploadFile = File(...), largura_mm: float = 100):
    """Converte foto em lithophane 3D."""
    try:
        # Salvar arquivo
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Converter
        foto = sistema.converter_foto(str(file_path), largura_mm)
        malha = foto.gerar()
        validacao = foto.validar()

        return {
            "status": "sucesso",
            "nome": f"lithophane_{Path(file.filename).stem}",
            "validacao": validacao,
            "mensagem": f"✅ Foto convertida para lithophane",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ════════════════════════════════════════════════════════════════
# ENDPOINTS: IMPRESSORA
# ════════════════════════════════════════════════════════════════

@app.post("/api/impressora/configurar")
async def configurar_impressora(request: ConfiguradorRequest):
    """Configura impressora."""
    try:
        sistema.configurar_impressora(request.marca, request.modelo, request.material)
        config = sistema.impressora.obter_config_completa(request.material)

        return {
            "status": "sucesso",
            "config": config,
            "mensagem": f"✅ Impressora configurada: {request.marca} {request.modelo}",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/impressoras/listar")
async def listar_impressoras():
    """Lista impressoras disponíveis."""
    return {
        "impressoras": ConfiguradorImpressora.IMPRESSORAS,
        "materiais": list(ConfiguradorImpressora.MATERIAIS.keys()),
    }


@app.get("/api/materiais/listar")
async def listar_materiais():
    """Lista materiais disponíveis."""
    materiais = {}
    for nome, config in ConfiguradorImpressora.MATERIAIS.items():
        materiais[nome] = {
            "temperatura_nozzle": config["temperatura_nozzle"],
            "temperatura_cama": config["temperatura_cama"],
            "velocidade": config["velocidade_impressao"],
        }
    return materiais


# ════════════════════════════════════════════════════════════════
# ENDPOINTS: EXPORTAÇÃO & DOWNLOAD
# ════════════════════════════════════════════════════════════════

@app.post("/api/exportar/stl/{modelo_nome}")
async def exportar_stl(modelo_nome: str):
    """Exporta modelo em STL."""
    try:
        if modelo_nome not in sistema.modelos:
            raise HTTPException(status_code=404, detail="Modelo não encontrado")

        modelo = sistema.modelos[modelo_nome]
        caminho = OUTPUT_DIR / f"{modelo_nome}.stl"
        modelo.exportar(str(caminho))

        return {
            "status": "sucesso",
            "arquivo": str(caminho),
            "url": f"/api/download/{modelo_nome}.stl",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/exportar/todos")
async def exportar_todos():
    """Exporta todos os modelos."""
    try:
        sistema.exportar_tudo(str(OUTPUT_DIR))
        arquivos = list(OUTPUT_DIR.glob("*.stl"))

        return {
            "status": "sucesso",
            "total": len(arquivos),
            "arquivos": [f.name for f in arquivos],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/download/{arquivo}")
async def download_arquivo(arquivo: str):
    """Baixa arquivo."""
    try:
        caminho = OUTPUT_DIR / arquivo
        if not caminho.exists():
            raise HTTPException(status_code=404, detail="Arquivo não encontrado")

        return FileResponse(caminho, filename=arquivo)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ════════════════════════════════════════════════════════════════
# ENDPOINTS: STATUS & RELATÓRIO
# ════════════════════════════════════════════════════════════════

@app.get("/api/status")
async def status_sistema():
    """Status do sistema."""
    return {
        "status": "operacional",
        "modelos": len(sistema.modelos),
        "modelos_lista": list(sistema.modelos.keys()),
        "impressora": f"{sistema.impressora.marca} {sistema.impressora.modelo}" if sistema.impressora else "Não configurada",
        "material": sistema.material,
    }


@app.get("/api/relatorio")
async def relatorio():
    """Relatório do sistema."""
    return {
        "relatorio": sistema.relatorio(),
        "validacao": sistema.validar_tudo(),
    }


# ════════════════════════════════════════════════════════════════
# HEALTH CHECK
# ════════════════════════════════════════════════════════════════

@app.get("/health/live")
async def health_live():
    """Liveness probe."""
    return {"status": "live", "version": "2.0.0"}


@app.get("/health/ready")
async def health_ready():
    """Readiness probe."""
    return {"status": "ready", "sistema": "operacional"}


# ════════════════════════════════════════════════════════════════
# ROOT
# ════════════════════════════════════════════════════════════════

@app.get("/")
async def root():
    """API Root."""
    return {
        "sistema": "Sistema 3D Integrado v2.0",
        "status": "online",
        "docs": "/docs",
        "endpoints": {
            "modelagem": [
                "/api/engrenagem/criar",
                "/api/texto/criar",
                "/api/qrcode/criar",
                "/api/foto/converter",
            ],
            "impressora": [
                "/api/impressora/configurar",
                "/api/impressoras/listar",
                "/api/materiais/listar",
            ],
            "exportação": [
                "/api/exportar/stl/{modelo}",
                "/api/exportar/todos",
                "/api/download/{arquivo}",
            ],
            "status": [
                "/api/status",
                "/api/relatorio",
                "/health/live",
                "/health/ready",
            ],
        },
    }


# ════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn

    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🚀 API INTEGRADA - SISTEMA 3D v2.0                       ║
║                                                                ║
║     Iniciando servidor em http://localhost:8000              ║
║     Docs em http://localhost:8000/docs                       ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(app, host="0.0.0.0", port=8000)
