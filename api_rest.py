"""
API REST Completa - FastAPI com endpoints para todo o sistema

Endpoints para:
- Modelos
- Impressões
- Presets
- Alertas
- Backup
- Monitoramento
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import uvicorn
import sys

sys.path.insert(0, str(Path(__file__).parent))

from banco_dados import BancoDados
from gerenciador_presets import GerenciadorPresets
from sistema_alertas import SistemaAlertas
from gerenciador_backup import GerenciadorBackup
from gerador_relatorios_pdf import GeradorRelatoriosPDF
from fatiador_integrado import FatiadorIntegrado
from visualizador_3d import Visualizador3D
from geometria import Engrenagem, Texto3D


# ============================================================================
# MODELOS PYDANTIC
# ============================================================================

class ModeloCreate(BaseModel):
    tipo: str
    nome: str
    descricao: Optional[str] = None
    parametros: Dict[str, Any] = {}
    metadados: Dict[str, Any] = {}


class ModeloResponse(BaseModel):
    id: int
    tipo: str
    nome: str
    tamanho_mb: float
    data_criacao: str


class ImpressaoCreate(BaseModel):
    modelo_id: int
    material: Optional[str] = None
    impressora: Optional[str] = None
    notas: Optional[str] = None


class ImpressaoUpdate(BaseModel):
    status: Optional[str] = None
    tempo_horas: Optional[float] = None
    peso_gramas: Optional[float] = None


class PresetCreate(BaseModel):
    nome: str
    tipo: str
    parametros: Dict[str, Any]
    descricao: Optional[str] = None


class AlertaResponse(BaseModel):
    tipo: str
    severidade: str
    mensagem: str
    timestamp: str


class EngrenademCreate(BaseModel):
    modulo: float
    num_dentes: int
    angulo_pressao: float = 20
    profundidade: float = 5
    face_width: float = 10


class Texto3DCreate(BaseModel):
    texto: str
    tamanho: float = 20
    altura: float = 5


# ============================================================================
# INICIALIZAÇÃO
# ============================================================================

app = FastAPI(
    title="Sistema de Impressão 3D - API REST",
    description="API completa para gerenciamento de impressão 3D",
    version="2.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instâncias globais
db = BancoDados()
presets = GerenciadorPresets(db)
alertas = SistemaAlertas(db)
backup = GerenciadorBackup()
relatorios = GeradorRelatoriosPDF(db)
fatiador = FatiadorIntegrado()


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """Verifica saúde da API."""
    return {
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "versao": "2.0"
    }


# ============================================================================
# MODELOS - ENDPOINTS
# ============================================================================

@app.get("/api/modelos")
async def listar_modelos(tipo: Optional[str] = None, limite: int = 50):
    """Lista modelos gerados."""
    try:
        if tipo:
            modelos = db.listar_modelos(tipo=tipo, limite=limite)
        else:
            modelos = db.listar_modelos(limite=limite)

        return {
            "total": len(modelos),
            "modelos": modelos
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/modelos/{modelo_id}")
async def obter_modelo(modelo_id: int):
    """Obtém detalhes de um modelo."""
    try:
        modelo = db.obter_modelo(modelo_id)

        if not modelo:
            raise HTTPException(status_code=404, detail="Modelo não encontrado")

        return modelo
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/modelos")
async def criar_modelo(modelo: ModeloCreate):
    """Cria novo modelo."""
    try:
        modelo_id = db.salvar_modelo(
            tipo=modelo.tipo,
            nome=modelo.nome,
            caminho_arquivo=f"saidas/{modelo.nome}.stl",
            parametros=modelo.parametros,
            metadados=modelo.metadados,
            descricao=modelo.descricao
        )

        return {
            "id": modelo_id,
            "mensagem": "Modelo criado com sucesso"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/modelos/{modelo_id}")
async def deletar_modelo(modelo_id: int):
    """Deleta um modelo."""
    try:
        if db.deletar_modelo(modelo_id):
            return {"mensagem": "Modelo deletado com sucesso"}

        raise HTTPException(status_code=404, detail="Modelo não encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# IMPRESSÕES - ENDPOINTS
# ============================================================================

@app.get("/api/impressoes")
async def listar_impressoes(limite: int = 50):
    """Lista impressões."""
    try:
        impressoes = db.obter_historico_impressoes(limite=limite)

        return {
            "total": len(impressoes),
            "impressoes": impressoes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/impressoes")
async def criar_impressao(impressao: ImpressaoCreate):
    """Registra nova impressão."""
    try:
        impressao_id = db.registrar_impressao(
            modelo_id=impressao.modelo_id,
            status="iniciada",
            material=impressao.material,
            impressora=impressao.impressora,
            notas=impressao.notas
        )

        return {
            "id": impressao_id,
            "mensagem": "Impressão registrada com sucesso"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/api/impressoes/{impressao_id}")
async def atualizar_impressao(impressao_id: int, dados: ImpressaoUpdate):
    """Atualiza status de impressão."""
    try:
        if db.atualizar_impressao(
            impressao_id,
            status=dados.status,
            tempo_horas=dados.tempo_horas,
            peso_gramas=dados.peso_gramas
        ):
            return {"mensagem": "Impressão atualizada com sucesso"}

        raise HTTPException(status_code=404, detail="Impressão não encontrada")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PRESETS - ENDPOINTS
# ============================================================================

@app.get("/api/presets")
async def listar_presets(tipo: Optional[str] = None):
    """Lista presets disponíveis."""
    try:
        lista = presets.listar_presets(tipo=tipo)

        return {
            "total": len(lista),
            "presets": lista
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/presets/{nome}")
async def obter_preset(nome: str):
    """Obtém um preset específico."""
    try:
        preset = presets.obter_preset(nome)

        if not preset:
            raise HTTPException(status_code=404, detail="Preset não encontrado")

        return preset
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/presets")
async def criar_preset(preset: PresetCreate):
    """Cria novo preset."""
    try:
        if presets.criar_preset(
            nome=preset.nome,
            tipo=preset.tipo,
            parametros=preset.parametros,
            descricao=preset.descricao
        ):
            return {"mensagem": "Preset criado com sucesso"}

        raise HTTPException(status_code=400, detail="Erro ao criar preset")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/presets/{nome}")
async def deletar_preset(nome: str):
    """Deleta um preset."""
    try:
        if presets.deletar_preset(nome):
            return {"mensagem": "Preset deletado com sucesso"}

        raise HTTPException(status_code=404, detail="Preset não encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# GERADORES - ENDPOINTS
# ============================================================================

@app.post("/api/gerar/engrenagem")
async def gerar_engrenagem(eng: EngrenademCreate, background_tasks: BackgroundTasks):
    """Gera engrenagem."""
    try:
        engrenagem = Engrenagem(
            modulo=eng.modulo,
            num_dentes=eng.num_dentes,
            angulo_pressao=eng.angulo_pressao,
            profundidade=eng.profundidade,
            face_width=eng.face_width
        )

        modelo = engrenagem.gerar_modelo_3d()

        if modelo:
            arquivo = f"saidas/engrenagem_api_{eng.num_dentes}.stl"
            modelo.export(arquivo)

            # Salvar no BD
            modelo_id = db.salvar_modelo(
                tipo="engrenagem",
                nome=f"Engrenagem {eng.num_dentes}T M{eng.modulo}",
                caminho_arquivo=arquivo,
                parametros={
                    "modulo": eng.modulo,
                    "num_dentes": eng.num_dentes
                }
            )

            return {
                "sucesso": True,
                "modelo_id": modelo_id,
                "arquivo": arquivo,
                "parametros": {
                    "modulo": eng.modulo,
                    "num_dentes": eng.num_dentes,
                    "diametro_primitivo": engrenagem.diametro_primitivo
                }
            }

        raise HTTPException(status_code=400, detail="Erro ao gerar engrenagem")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/gerar/texto")
async def gerar_texto(txt: Texto3DCreate):
    """Gera texto 3D."""
    try:
        texto_obj = Texto3D(
            texto=txt.texto,
            tamanho=txt.tamanho,
            altura=txt.altura
        )

        modelo = texto_obj.gerar_texto_3d()

        if modelo:
            arquivo = "saidas/texto_api.stl"
            modelo.export(arquivo)

            modelo_id = db.salvar_modelo(
                tipo="texto",
                nome=f"Texto: {txt.texto}",
                caminho_arquivo=arquivo,
                parametros={
                    "texto": txt.texto,
                    "tamanho": txt.tamanho,
                    "altura": txt.altura
                }
            )

            return {
                "sucesso": True,
                "modelo_id": modelo_id,
                "arquivo": arquivo
            }

        raise HTTPException(status_code=400, detail="Erro ao gerar texto")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# FATIAMENTO - ENDPOINTS
# ============================================================================

@app.post("/api/fatiar")
async def fatiar_modelo(arquivo: UploadFile = File(...)):
    """Fatia arquivo STL em G-code."""
    try:
        if not fatiador.fatiadora_disponivel():
            raise HTTPException(status_code=400, detail="Nenhuma fatiadora instalada")

        # Salvar arquivo
        caminho_entrada = f"saidas/{arquivo.filename}"

        with open(caminho_entrada, "wb") as f:
            f.write(await arquivo.read())

        # Fatiar
        resultado = fatiador.fatiar_automatico(caminho_entrada)

        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ALERTAS - ENDPOINTS
# ============================================================================

@app.get("/api/alertas")
async def listar_alertas(nao_lidos: bool = False):
    """Lista alertas."""
    try:
        lista = alertas.obter_alertas(nao_lidos_apenas=nao_lidos)

        return {
            "total": len(lista),
            "alertas": lista
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/alertas/status")
async def status_alertas():
    """Obtém resumo de alertas."""
    try:
        return alertas.obter_resumo_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/alertas/octoprint")
async def adicionar_impressora(nome: str, url: str, api_key: str):
    """Adiciona impressora OctoPrint para monitoramento."""
    try:
        alertas.adicionar_impressora_octoprint(nome, url, api_key)
        alertas.iniciar_monitoramento()

        return {"mensagem": "Impressora adicionada e monitoramento iniciado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# BACKUP - ENDPOINTS
# ============================================================================

@app.post("/api/backup")
async def criar_backup_manual():
    """Cria backup manual."""
    try:
        caminho = backup.criar_backup_manual()

        if caminho:
            return {
                "sucesso": True,
                "arquivo": Path(caminho).name,
                "caminho": caminho
            }

        raise HTTPException(status_code=400, detail="Erro ao criar backup")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/backup/listar")
async def listar_backups():
    """Lista backups disponíveis."""
    try:
        backups = backup.listar_backups()
        info = backup.obter_info_backups()

        return {
            "total": len(backups),
            "backups": backups,
            "info": info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/backup/restaurar")
async def restaurar_backup(nome_arquivo: str):
    """Restaura um backup."""
    try:
        caminho_backup = Path("dados/backups") / nome_arquivo

        if backup.restaurar_backup(str(caminho_backup)):
            return {"mensagem": "Backup restaurado com sucesso"}

        raise HTTPException(status_code=400, detail="Erro ao restaurar backup")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# RELATÓRIOS - ENDPOINTS
# ============================================================================

@app.get("/api/relatorios/modelos")
async def relatorio_modelos():
    """Gera relatório de modelos."""
    try:
        caminho = relatorios.gerar_relatorio_modelos()

        return FileResponse(
            caminho,
            media_type="text/plain",
            filename=Path(caminho).name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/relatorios/impressoes")
async def relatorio_impressoes():
    """Gera relatório de impressões."""
    try:
        caminho = relatorios.gerar_relatorio_impressoes()

        return FileResponse(
            caminho,
            media_type="text/plain",
            filename=Path(caminho).name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/relatorios/completo")
async def relatorio_completo():
    """Gera relatório completo."""
    try:
        caminho = relatorios.gerar_relatorio_completo()

        return FileResponse(
            caminho,
            media_type="text/plain",
            filename=Path(caminho).name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/relatorios/csv/modelos")
async def csv_modelos():
    """Exporta modelos em CSV."""
    try:
        caminho = relatorios.gerar_csv_modelos()

        return FileResponse(
            caminho,
            media_type="text/csv",
            filename=Path(caminho).name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ESTATÍSTICAS - ENDPOINTS
# ============================================================================

@app.get("/api/stats")
async def obter_estatisticas():
    """Obtém estatísticas gerais."""
    try:
        return db.obter_estatisticas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# INICIAR SERVIDOR
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 API REST - Sistema de Impressão 3D")
    print("="*70)
    print("\nIniciando servidor...")
    print("📍 http://localhost:8000")
    print("📚 Documentação: http://localhost:8000/docs")
    print("="*70 + "\n")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True
    )
