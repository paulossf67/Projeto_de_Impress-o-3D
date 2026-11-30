"""
Gerenciador de Presets - Salva e reutiliza configurações

Permite criar presets predefinidos para geração rápida.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from banco_dados import BancoDados


class GerenciadorPresets:
    """Gerencia presets de configuração."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.presets_padrao = {
            "engrenagem": self._criar_presets_engrenagem(),
            "texto": self._criar_presets_texto(),
            "etiqueta": self._criar_presets_etiqueta(),
            "relevo": self._criar_presets_relevo()
        }
        self.inicializar_presets_padrao()

    def _criar_presets_engrenagem(self) -> Dict[str, Dict[str, Any]]:
        """Cria presets padrão para engrenagens."""
        return {
            "rapida": {
                "descricao": "Engrenagem pequena e rapida de imprimir",
                "parametros": {
                    "modulo": 1.5,
                    "num_dentes": 15,
                    "angulo_pressao": 20,
                    "profundidade": 3,
                    "face_width": 8
                }
            },
            "media": {
                "descricao": "Engrenagem de tamanho medio",
                "parametros": {
                    "modulo": 2.0,
                    "num_dentes": 20,
                    "angulo_pressao": 20,
                    "profundidade": 5,
                    "face_width": 10
                }
            },
            "grande": {
                "descricao": "Engrenagem grande para robos/mecanismos",
                "parametros": {
                    "modulo": 3.0,
                    "num_dentes": 30,
                    "angulo_pressao": 20,
                    "profundidade": 8,
                    "face_width": 15
                }
            },
            "precisao": {
                "descricao": "Engrenagem de precisao para mecanismos finos",
                "parametros": {
                    "modulo": 0.8,
                    "num_dentes": 25,
                    "angulo_pressao": 20,
                    "profundidade": 2,
                    "face_width": 6
                }
            }
        }

    def _criar_presets_texto(self) -> Dict[str, Dict[str, Any]]:
        """Cria presets padrão para texto."""
        return {
            "pequeno": {
                "descricao": "Texto pequeno e detalhado",
                "parametros": {
                    "tamanho": 10,
                    "altura": 2,
                    "font": "Arial"
                }
            },
            "medio": {
                "descricao": "Texto de tamanho medio",
                "parametros": {
                    "tamanho": 20,
                    "altura": 5,
                    "font": "Arial"
                }
            },
            "grande": {
                "descricao": "Texto grande e legivel",
                "parametros": {
                    "tamanho": 30,
                    "altura": 8,
                    "font": "Arial"
                }
            },
            "decorativo": {
                "descricao": "Texto decorativo em 3D",
                "parametros": {
                    "tamanho": 25,
                    "altura": 10,
                    "font": "Arial"
                }
            }
        }

    def _criar_presets_etiqueta(self) -> Dict[str, Dict[str, Any]]:
        """Cria presets padrão para etiquetas."""
        return {
            "pequena": {
                "descricao": "Etiqueta pequena (20x10mm)",
                "parametros": {
                    "largura": 20,
                    "altura": 10,
                    "profundidade": 2,
                    "tamanho_texto": 8
                }
            },
            "media": {
                "descricao": "Etiqueta media (50x30mm)",
                "parametros": {
                    "largura": 50,
                    "altura": 30,
                    "profundidade": 2,
                    "tamanho_texto": 12
                }
            },
            "grande": {
                "descricao": "Etiqueta grande (100x60mm)",
                "parametros": {
                    "largura": 100,
                    "altura": 60,
                    "profundidade": 3,
                    "tamanho_texto": 16
                }
            },
            "pulseira": {
                "descricao": "Etiqueta para pulseira",
                "parametros": {
                    "largura": 80,
                    "altura": 15,
                    "profundidade": 2,
                    "tamanho_texto": 10
                }
            }
        }

    def _criar_presets_relevo(self) -> Dict[str, Dict[str, Any]]:
        """Cria presets padrão para relevos."""
        return {
            "lithophane_luz": {
                "descricao": "Lithophane com efeito de luz",
                "parametros": {
                    "tipo": "lithophane",
                    "escala_altura": 8,
                    "resolucao": 100
                }
            },
            "lithophane_detalhes": {
                "descricao": "Lithophane com muitos detalhes",
                "parametros": {
                    "tipo": "lithophane",
                    "escala_altura": 12,
                    "resolucao": 200
                }
            },
            "heightmap_mapa": {
                "descricao": "Heightmap para relevos topograficos",
                "parametros": {
                    "tipo": "heightmap",
                    "escala_altura": 15,
                    "resolucao": 150
                }
            },
            "heightmap_rapido": {
                "descricao": "Heightmap rapido de imprimir",
                "parametros": {
                    "tipo": "heightmap",
                    "escala_altura": 10,
                    "resolucao": 80
                }
            }
        }

    def inicializar_presets_padrao(self):
        """Inicializa presets padrão no banco de dados."""
        for tipo, presets in self.presets_padrao.items():
            for nome_preset, dados in presets.items():
                nome_completo = f"{tipo}_{nome_preset}"

                existente = self.db.obter_preset(nome_completo)

                if not existente:
                    self.db.salvar_preset(
                        nome_completo,
                        tipo,
                        dados["parametros"],
                        dados["descricao"]
                    )

    def criar_preset(self, nome: str, tipo: str, parametros: Dict[str, Any],
                    descricao: str = None) -> bool:
        """
        Cria um novo preset customizado.

        Args:
            nome: Nome do preset
            tipo: Tipo (engrenagem, texto, etiqueta, relevo)
            parametros: Dicionário com parâmetros
            descricao: Descrição do preset

        Returns:
            True se sucesso
        """
        return self.db.salvar_preset(nome, tipo, parametros, descricao)

    def obter_preset(self, nome: str) -> Optional[Dict]:
        """Obtém um preset específico."""
        return self.db.obter_preset(nome)

    def listar_presets(self, tipo: str = None) -> List[Dict]:
        """Lista todos os presets de um tipo."""
        return self.db.listar_presets(tipo)

    def listar_presets_tipo(self, tipo: str) -> Dict[str, Dict]:
        """
        Lista presets agrupados por tipo.

        Args:
            tipo: Tipo de preset (engrenagem, texto, etiqueta, relevo)

        Returns:
            Dicionário com presets do tipo
        """
        presets = self.db.listar_presets(tipo)
        resultado = {}

        for preset in presets:
            resultado[preset['nome']] = {
                "descricao": preset['descricao'],
                "parametros": preset['parametros']
            }

        return resultado

    def deletar_preset(self, nome: str) -> bool:
        """Deleta um preset customizado."""
        return self.db.deletar_preset(nome)

    def duplicar_preset(self, nome_original: str, nome_novo: str) -> bool:
        """Cria uma cópia de um preset."""
        preset = self.db.obter_preset(nome_original)

        if not preset:
            return False

        return self.db.salvar_preset(
            nome_novo,
            preset['tipo'],
            preset['parametros'],
            f"Copia de {nome_original}"
        )

    def obter_presets_recomendados(self, tipo: str = None) -> List[Dict]:
        """
        Obtém presets recomendados (mais usados).

        Args:
            tipo: Tipo de preset (opcional)

        Returns:
            Lista de presets ordenados por popularidade
        """
        presets = self.db.listar_presets(tipo) if tipo else self.db.listar_presets()

        return sorted(
            presets,
            key=lambda x: x.get('uso_count', 0),
            reverse=True
        )[:5]

    def aplicar_preset(self, nome_preset: str) -> Optional[Dict]:
        """
        Aplica um preset retornando seus parâmetros.

        Args:
            nome_preset: Nome do preset

        Returns:
            Dicionário de parâmetros do preset
        """
        preset = self.db.obter_preset(nome_preset)

        if preset:
            self.db.salvar_configuracao(f"ultimo_preset_{preset['tipo']}", nome_preset)
            return preset['parametros']

        return None

    def obter_ultimo_preset_tipo(self, tipo: str) -> Optional[str]:
        """Obtém o último preset usado de um tipo."""
        return self.db.obter_configuracao(f"ultimo_preset_{tipo}")

    def exportar_presets(self, caminho_arquivo: str, tipo: str = None) -> bool:
        """Exporta presets para arquivo JSON."""
        try:
            presets = self.db.listar_presets(tipo)

            dados = {
                "tipo": tipo or "todos",
                "data": str(Path(caminho_arquivo).stat().st_mtime),
                "presets": presets
            }

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)

            return True

        except Exception as e:
            print(f"Erro ao exportar presets: {e}")
            return False

    def importar_presets(self, caminho_arquivo: str) -> bool:
        """Importa presets de arquivo JSON."""
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                dados = json.load(f)

            for preset in dados.get('presets', []):
                self.db.salvar_preset(
                    preset['nome'],
                    preset['tipo'],
                    preset['parametros'],
                    preset.get('descricao')
                )

            return True

        except Exception as e:
            print(f"Erro ao importar presets: {e}")
            return False

    def obter_resumo_presets(self) -> Dict[str, Any]:
        """Retorna resumo de todos os presets."""
        tipos = ["engrenagem", "texto", "etiqueta", "relevo"]
        resumo = {}

        for tipo in tipos:
            presets = self.db.listar_presets(tipo)
            resumo[tipo] = {
                "total": len(presets),
                "nomes": [p['nome'] for p in presets]
            }

        return resumo
