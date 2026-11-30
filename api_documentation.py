"""
Documentação & API - OpenAPI/Swagger, Exemplos de Código, SDKs
Production-Ready Documentation v4.0

Componentes:
- OpenAPI/Swagger 3.0 completo
- Guias de integração
- Exemplos de código
- SDKs (Python, JavaScript)
- Troubleshooting guide
- Architecture docs
"""

import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


# ============================================================================
# OPENAPI/SWAGGER SCHEMA
# ============================================================================

class OpenAPISchema:
    """Gerador de schema OpenAPI 3.0."""

    def __init__(self, title: str, version: str, description: str = ""):
        """
        Inicializa schema.

        Args:
            title: Título da API
            version: Versão da API
            description: Descrição
        """
        self.title = title
        self.version = version
        self.description = description
        self.servers: List[Dict[str, str]] = []
        self.paths: Dict[str, Dict[str, Any]] = {}
        self.components: Dict[str, Any] = {
            "schemas": {},
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                },
                "apiKey": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "X-API-Key"
                }
            }
        }

    def add_server(self, url: str, description: str = ""):
        """Adiciona servidor."""
        self.servers.append({
            "url": url,
            "description": description
        })

    def add_schema(self, name: str, schema: Dict[str, Any]):
        """Adiciona schema de componente."""
        self.components["schemas"][name] = schema

    def add_path(self, path: str, method: str, operation: Dict[str, Any]):
        """Adiciona endpoint."""
        if path not in self.paths:
            self.paths[path] = {}

        self.paths[path][method.lower()] = operation

    def add_model_endpoints(self):
        """Adiciona endpoints de modelo."""
        # POST /models
        self.add_path("/models", "POST", {
            "summary": "Criar novo modelo",
            "operationId": "createModel",
            "tags": ["Models"],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/ModelCreate"}
                    }
                }
            },
            "responses": {
                "201": {
                    "description": "Modelo criado",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Model"}
                        }
                    }
                },
                "400": {"description": "Requisição inválida"},
                "401": {"description": "Não autorizado"}
            },
            "security": [{"bearerAuth": []}]
        })

        # GET /models
        self.add_path("/models", "GET", {
            "summary": "Listar modelos",
            "operationId": "listModels",
            "tags": ["Models"],
            "parameters": [
                {
                    "name": "skip",
                    "in": "query",
                    "schema": {"type": "integer", "default": 0}
                },
                {
                    "name": "limit",
                    "in": "query",
                    "schema": {"type": "integer", "default": 20}
                }
            ],
            "responses": {
                "200": {
                    "description": "Lista de modelos",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "array",
                                "items": {"$ref": "#/components/schemas/Model"}
                            }
                        }
                    }
                }
            },
            "security": [{"bearerAuth": []}]
        })

        # GET /models/{id}
        self.add_path("/models/{id}", "GET", {
            "summary": "Obter detalhes do modelo",
            "operationId": "getModel",
            "tags": ["Models"],
            "parameters": [
                {
                    "name": "id",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {
                "200": {
                    "description": "Detalhes do modelo",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Model"}
                        }
                    }
                },
                "404": {"description": "Modelo não encontrado"}
            },
            "security": [{"bearerAuth": []}]
        })

        # DELETE /models/{id}
        self.add_path("/models/{id}", "DELETE", {
            "summary": "Deletar modelo",
            "operationId": "deleteModel",
            "tags": ["Models"],
            "parameters": [
                {
                    "name": "id",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "integer"}
                }
            ],
            "responses": {
                "204": {"description": "Modelo deletado"},
                "404": {"description": "Modelo não encontrado"}
            },
            "security": [{"bearerAuth": []}]
        })

    def add_print_endpoints(self):
        """Adiciona endpoints de impressão."""
        # POST /prints
        self.add_path("/prints", "POST", {
            "summary": "Iniciar impressão",
            "operationId": "createPrint",
            "tags": ["Prints"],
            "requestBody": {
                "required": True,
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/PrintCreate"}
                    }
                }
            },
            "responses": {
                "201": {
                    "description": "Impressão iniciada",
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/Print"}
                        }
                    }
                }
            },
            "security": [{"bearerAuth": []}]
        })

        # GET /prints
        self.add_path("/prints", "GET", {
            "summary": "Listar impressões",
            "operationId": "listPrints",
            "tags": ["Prints"],
            "parameters": [
                {
                    "name": "status",
                    "in": "query",
                    "schema": {
                        "type": "string",
                        "enum": ["pending", "printing", "completed", "failed"]
                    }
                }
            ],
            "responses": {
                "200": {
                    "description": "Lista de impressões",
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "array",
                                "items": {"$ref": "#/components/schemas/Print"}
                            }
                        }
                    }
                }
            },
            "security": [{"bearerAuth": []}]
        })

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "openapi": "3.0.0",
            "info": {
                "title": self.title,
                "version": self.version,
                "description": self.description,
                "contact": {
                    "name": "Support",
                    "email": "support@exemplo.com"
                },
                "license": {
                    "name": "MIT"
                }
            },
            "servers": self.servers or [{"url": "http://localhost:8000", "description": "Development"}],
            "paths": self.paths,
            "components": self.components
        }

    def to_json(self) -> str:
        """Converte para JSON."""
        return json.dumps(self.to_dict(), indent=2)


# ============================================================================
# CODE EXAMPLES
# ============================================================================

class CodeExamples:
    """Exemplos de código para diferentes linguagens."""

    @staticmethod
    def python_example() -> str:
        """Exemplo em Python."""
        return '''
import requests
from typing import Optional

class PrinterAPI:
    """Cliente Python para API de Impressão 3D."""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

    def create_model(self, name: str, model_type: str,
                    parameters: Optional[dict] = None) -> dict:
        """Cria novo modelo."""
        data = {
            "name": name,
            "type": model_type,
            "parameters": parameters or {}
        }

        response = requests.post(
            f"{self.base_url}/models",
            json=data,
            headers=self.headers
        )

        return response.json()

    def list_models(self, skip: int = 0, limit: int = 20) -> list:
        """Lista modelos."""
        response = requests.get(
            f"{self.base_url}/models",
            params={"skip": skip, "limit": limit},
            headers=self.headers
        )

        return response.json()

    def start_print(self, model_id: int,
                   material: Optional[str] = None) -> dict:
        """Inicia impressão."""
        data = {
            "model_id": model_id,
            "material": material
        }

        response = requests.post(
            f"{self.base_url}/prints",
            json=data,
            headers=self.headers
        )

        return response.json()

# Uso
if __name__ == "__main__":
    api = PrinterAPI("http://localhost:8000/api", "seu_token_aqui")

    # Criar modelo
    model = api.create_model(
        "Engrenagem ABC",
        "gear",
        {"teeth": 20, "module": 2.0}
    )
    print(f"Modelo criado: {model['id']}")

    # Listar modelos
    models = api.list_models()
    print(f"Total de modelos: {len(models)}")

    # Iniciar impressão
    print_job = api.start_print(model['id'], material="PLA")
    print(f"Impressão iniciada: {print_job['id']}")
'''

    @staticmethod
    def javascript_example() -> str:
        """Exemplo em JavaScript."""
        return '''
// Cliente JavaScript para API de Impressão 3D

class PrinterAPI {
  constructor(baseUrl, apiKey) {
    this.baseUrl = baseUrl;
    this.headers = {
      "Authorization": `Bearer ${apiKey}`,
      "Content-Type": "application/json"
    };
  }

  async createModel(name, modelType, parameters = {}) {
    """Cria novo modelo."""
    const response = await fetch(`${this.baseUrl}/models`, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify({
        name,
        type: modelType,
        parameters
      })
    });

    return response.json();
  }

  async listModels(skip = 0, limit = 20) {
    """Lista modelos."""
    const response = await fetch(
      `${this.baseUrl}/models?skip=${skip}&limit=${limit}`,
      { headers: this.headers }
    );

    return response.json();
  }

  async startPrint(modelId, material = null) {
    """Inicia impressão."""
    const response = await fetch(`${this.baseUrl}/prints`, {
      method: "POST",
      headers: this.headers,
      body: JSON.stringify({
        model_id: modelId,
        material
      })
    });

    return response.json();
  }
}

// Uso
const api = new PrinterAPI("http://localhost:8000/api", "seu_token_aqui");

(async () => {
  try {
    // Criar modelo
    const model = await api.createModel(
      "Engrenagem ABC",
      "gear",
      { teeth: 20, module: 2.0 }
    );
    console.log(`Modelo criado: ${model.id}`);

    // Listar modelos
    const models = await api.listModels();
    console.log(`Total de modelos: ${models.length}`);

    // Iniciar impressão
    const print = await api.startPrint(model.id, "PLA");
    console.log(`Impressão iniciada: ${print.id}`);
  } catch (error) {
    console.error("Erro:", error);
  }
})();
'''

    @staticmethod
    def curl_example() -> str:
        """Exemplos com cURL."""
        return '''
# Autenticação
export API_KEY="seu_token_aqui"
export BASE_URL="http://localhost:8000/api"

# Criar modelo
curl -X POST "$BASE_URL/models" \\
  -H "Authorization: Bearer $API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Engrenagem ABC",
    "type": "gear",
    "parameters": {
      "teeth": 20,
      "module": 2.0
    }
  }'

# Listar modelos
curl -X GET "$BASE_URL/models?skip=0&limit=20" \\
  -H "Authorization: Bearer $API_KEY"

# Obter modelo específico
curl -X GET "$BASE_URL/models/1" \\
  -H "Authorization: Bearer $API_KEY"

# Iniciar impressão
curl -X POST "$BASE_URL/prints" \\
  -H "Authorization: Bearer $API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model_id": 1,
    "material": "PLA"
  }'

# Listar impressões
curl -X GET "$BASE_URL/prints?status=printing" \\
  -H "Authorization: Bearer $API_KEY"
'''


# ============================================================================
# TROUBLESHOOTING GUIDE
# ============================================================================

class TroubleshootingGuide:
    """Guia de resolução de problemas."""

    GUIDE = {
        "authentication_errors": {
            "title": "Erros de Autenticação",
            "problems": [
                {
                    "error": "401 Unauthorized",
                    "causes": [
                        "Token JWT expirado",
                        "API Key incorreta",
                        "Header Authorization malformado"
                    ],
                    "solutions": [
                        "Renove o token com POST /auth/refresh",
                        "Verifique sua API Key",
                        "Use formato: Authorization: Bearer <token>"
                    ]
                },
                {
                    "error": "403 Forbidden",
                    "causes": [
                        "Usuário não tem permissão",
                        "Role insuficiente"
                    ],
                    "solutions": [
                        "Verifique as permissões do usuário",
                        "Contate o administrador para elevar privilégios"
                    ]
                }
            ]
        },
        "model_errors": {
            "title": "Erros de Modelo",
            "problems": [
                {
                    "error": "400 Invalid model format",
                    "causes": [
                        "Arquivo STL corrompido",
                        "Parâmetros inválidos"
                    ],
                    "solutions": [
                        "Valide o arquivo STL com ferramenta de mesh",
                        "Verifique documentação de parâmetros"
                    ]
                }
            ]
        },
        "print_errors": {
            "title": "Erros de Impressão",
            "problems": [
                {
                    "error": "Print failed with error code 500",
                    "causes": [
                        "Impressora desconectada",
                        "Memória insuficiente",
                        "Erro de comunicação"
                    ],
                    "solutions": [
                        "Verifique conexão da impressora",
                        "Reinicie o servidor",
                        "Consulte logs de erro"
                    ]
                }
            ]
        }
    }

    @classmethod
    def get_guide(cls) -> Dict[str, Any]:
        """Obtém guia completo."""
        return cls.GUIDE

    @classmethod
    def search_error(cls, error_code: str) -> Optional[Dict[str, Any]]:
        """Busca solução para erro."""
        for category in cls.GUIDE.values():
            for problem in category.get("problems", []):
                if error_code.lower() in problem["error"].lower():
                    return problem

        return None


# ============================================================================
# DOCUMENTATION GENERATOR
# ============================================================================

class DocumentationGenerator:
    """Gerador de documentação."""

    def __init__(self, output_dir: str = "docs"):
        """
        Inicializa gerador.

        Args:
            output_dir: Diretório de saída
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"DocumentationGenerator inicializado em {output_dir}")

    def generate_all(self):
        """Gera toda a documentação."""
        self.generate_openapi()
        self.generate_code_examples()
        self.generate_troubleshooting()
        self.generate_readme()

    def generate_openapi(self):
        """Gera arquivo OpenAPI."""
        schema = OpenAPISchema(
            "Sistema Impressão 3D v4.0",
            "4.0.0",
            "API completa para gerenciamento de impressão 3D com IA"
        )

        schema.add_server("http://localhost:8000", "Development")
        schema.add_server("https://api.exemplo.com", "Production")

        # Adicionar schemas
        schema.add_schema("Model", {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "name": {"type": "string"},
                "type": {"type": "string"},
                "size_mb": {"type": "number"},
                "created_at": {"type": "string", "format": "date-time"}
            }
        })

        schema.add_model_endpoints()
        schema.add_print_endpoints()

        # Salvar
        output_file = self.output_dir / "openapi.json"
        with open(output_file, "w") as f:
            f.write(schema.to_json())

        logger.info(f"OpenAPI gerado: {output_file}")

    def generate_code_examples(self):
        """Gera exemplos de código."""
        examples = {
            "python_example.py": CodeExamples.python_example(),
            "javascript_example.js": CodeExamples.javascript_example(),
            "curl_examples.sh": CodeExamples.curl_example()
        }

        for filename, code in examples.items():
            output_file = self.output_dir / filename
            with open(output_file, "w") as f:
                f.write(code)

            logger.info(f"Exemplo gerado: {output_file}")

    def generate_troubleshooting(self):
        """Gera guia de troubleshooting."""
        guide = TroubleshootingGuide.get_guide()

        output_file = self.output_dir / "TROUBLESHOOTING.md"
        with open(output_file, "w") as f:
            f.write("# Guia de Resolução de Problemas\\n\\n")

            for category_key, category in guide.items():
                f.write(f"## {category['title']}\\n\\n")

                for problem in category.get("problems", []):
                    f.write(f"### {problem['error']}\\n\\n")

                    f.write("**Causas:**\\n")
                    for cause in problem["causes"]:
                        f.write(f"- {cause}\\n")

                    f.write("\\n**Soluções:**\\n")
                    for solution in problem["solutions"]:
                        f.write(f"- {solution}\\n")

                    f.write("\\n")

        logger.info(f"Troubleshooting gerado: {output_file}")

    def generate_readme(self):
        """Gera README."""
        readme = """# Sistema de Impressão 3D v4.0 - API Documentation

## Visão Geral

API REST completa para gerenciamento de impressão 3D com integração de IA.

## Começando

### Autenticação

Todas as requisições requerem um token JWT válido:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8000/api/models
```

### Ambientes

- **Development**: http://localhost:8000
- **Production**: https://api.exemplo.com

## Recursos

- **Models**: Gerenciar modelos 3D
- **Prints**: Controlar impressões
- **Users**: Gerenciar usuários
- **Admin**: Dashboard administrativo

## Documentação Completa

- [OpenAPI Specification](./openapi.json)
- [Exemplos de Código](./python_example.py)
- [Guia de Troubleshooting](./TROUBLESHOOTING.md)

## Suporte

Para suporte, contate support@exemplo.com
"""

        output_file = self.output_dir / "README.md"
        with open(output_file, "w") as f:
            f.write(readme)

        logger.info(f"README gerado: {output_file}")


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\\n" + "="*70)
    print("DOCUMENTAÇÃO & API - TESTE")
    print("="*70)

    # Teste OpenAPI
    print("\\n✓ Testando OpenAPISchema...")
    schema = OpenAPISchema(
        "API Impressão 3D",
        "4.0.0",
        "Documentação completa"
    )

    schema.add_server("http://localhost:8000", "Dev")
    schema.add_model_endpoints()

    openapi_dict = schema.to_dict()
    print(f"  Schema gerado com {len(openapi_dict['paths'])} paths")

    # Teste Exemplos
    print("\\n✓ Testando CodeExamples...")
    py_example = CodeExamples.python_example()
    js_example = CodeExamples.javascript_example()

    print(f"  Python example: {len(py_example)} caracteres")
    print(f"  JavaScript example: {len(js_example)} caracteres")

    # Teste Troubleshooting
    print("\\n✓ Testando TroubleshootingGuide...")
    guide = TroubleshootingGuide.get_guide()

    print(f"  Categorias: {len(guide)}")

    error_solution = TroubleshootingGuide.search_error("401 Unauthorized")
    if error_solution:
        print(f"  Encontrado: {error_solution['error']}")

    # Teste Generator
    print("\\n✓ Testando DocumentationGenerator...")
    gen = DocumentationGenerator()
    gen.generate_all()

    print(f"  Documentação gerada em {gen.output_dir}")

    print("\\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\\n")
