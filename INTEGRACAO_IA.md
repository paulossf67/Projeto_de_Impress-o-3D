# Integração com Assistentes IA

Este documento descreve como integrar o sistema de impressão 3D com assistentes IA usando MCP (Model Context Protocol).

## 🤖 O Que é MCP?

**Model Context Protocol** é um protocolo aberto que permite que LLMs (Large Language Models) chamem ferramentas externas de forma segura e estruturada.

Benefícios:
- ✅ LLM chamando suas ferramentas Python
- ✅ Descrição automática de parâmetros
- ✅ Validação de entrada integrada
- ✅ Resposta em JSON estruturado

## 🚀 Arquitetura

```
┌─────────────────┐
│  Usuário (chat) │
└────────┬────────┘
         │ "Faça uma engrenagem de 20 dentes"
         ↓
┌────────────────────────────────────┐
│  Assistente IA (Claude, etc)       │
│  - Interpreta solicitação           │
│  - Escolhe ferramenta apropriada   │
│  - Preenche parâmetros             │
└────────┬───────────────────────────┘
         │ chamada MCP
         ↓
┌────────────────────────────────────┐
│  Servidor MCP (mcp_server.py)      │
│  - Recebe requisição               │
│  - Executa ferramenta              │
│  - Retorna resultado JSON          │
└────────┬───────────────────────────┘
         │ resultado
         ↓
┌────────────────────────────────────┐
│  Assistente IA                     │
│  - Interpreta resultado            │
│  - Elabora resposta ao usuário     │
└────────┬────────────────────────────┘
         │ resposta
         ↓
┌─────────────────┐
│ Usuário recebe  │
│ arquivo STL     │
└─────────────────┘
```

## 🔧 Configuração

### 1. Instale Dependências

```bash
pip install -r requirements.txt
pip install anthropic  # Se usar Claude via API
```

### 2. Configure o Servidor MCP

O servidor está em `mcp_server.py` e expõe 7 ferramentas principais:

- `gerar_engrenagem` - Engrenagem parametrizada
- `gerar_par_engrenagens` - Par que encaixa
- `gerar_texto_3d` - Texto extruidado
- `gerar_etiqueta` - Placa com texto gravado
- `foto_para_relevo` - Lithophane/heightmap
- `validar_malha` - Validação de STL
- `simplificar_malha` - Redução de faces

### 3. Integração com Claude (via API)

#### Opção A: Usar Claude com tool_use

```python
from anthropic import Anthropic
from mcp_server import executar_ferramenta, listar_ferramentas

client = Anthropic()

# 1. Define as ferramentas
ferramentas = listar_ferramentas()

# 2. Faz requisição inicial
resposta = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=4096,
    tools=ferramentas,
    messages=[
        {
            "role": "user",
            "content": "Crie uma engrenagem de 25 dentes com módulo 2.5"
        }
    ]
)

# 3. Processa chamadas de ferramenta
for bloco in resposta.content:
    if bloco.type == "tool_use":
        resultado = executar_ferramenta(bloco.name, bloco.input)
        
        # Envia resultado de volta
        resposta = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=4096,
            tools=ferramentas,
            messages=[
                {"role": "user", "content": "Crie uma engrenagem de 25 dentes"},
                {"role": "assistant", "content": resposta.content},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": bloco.id,
                            "content": json.dumps(resultado)
                        }
                    ]
                }
            ]
        )
```

#### Opção B: Usar CLI do Claude Code

```bash
# Se usar Claude Code (VS Code extension)
# As ferramentas ficam disponíveis como @tool references

# No seu prompt, você pode fazer:
# "Use @impressao3d para gerar uma engrenagem..."
```

## 📝 Exemplos de Uso

### Exemplo 1: Conversa Simples

```
Usuário: "Preciso de uma etiqueta que diga 'PRODUTO A' em uma base 100x50mm"

Assistente: Vou criar essa etiqueta para você.

[Chama: gerar_etiqueta(texto="PRODUTO A", largura=100, altura=50)]

Assistente: Pronto! Criei a etiqueta 'PRODUTO A' com 100x50mm e 3mm de profundidade.
O arquivo está em: saidas/etiqueta.stl

Você pode agora enviar este arquivo para sua impressora 3D.
```

### Exemplo 2: Conversa com Validação

```
Usuário: "Gere um par de engrenagens que engrenem. Uma com 20 dentes, outra com 35."

Assistente: Vou criar um par que encaixa corretamente.

[Chama: gerar_par_engrenagens(modulo=2.0, num_dentes1=20, num_dentes2=35)]

Assistente: Engrenagens criadas com sucesso!
- Engrenagem 1: 20 dentes → eng1.stl
- Engrenagem 2: 35 dentes → eng2.stl
- Distância entre centros: 55mm

Para montar, afaste os eixos exatamente 55mm um do outro.
```

### Exemplo 3: Fluxo Multi-Etapa

```
Usuário: "Converta essa foto para lithophane e simplifique"

Assistente: Vou converter a foto e otimizar.

[Chama: foto_para_relevo(caminho_imagem="foto.jpg", tipo="lithophane")]

Resultado: Lithophane gerado com 50k faces

[Chama: simplificar_malha(caminho_entrada="relevo.stl", fator_reducao=0.4)]

Assistente: Pronto! 
- Original: 50.000 faces
- Simplificado: 20.000 faces (-60%)
- Arquivo: relevo_simplificado.stl

Economia de 10MB no arquivo final!
```

## 🔌 Integração com Diferentes Plataformas

### Claude (Anthropic)

```python
# via tool_use (veja Opção A acima)
from anthropic import Anthropic
```

### OpenAI (GPT)

```python
from openai import OpenAI

client = OpenAI()

# Converte ferramentas MCP para formato OpenAI
ferramentas_openai = [
    {
        "type": "function",
        "function": {
            "name": ferramenta["name"],
            "description": ferramenta["description"],
            "parameters": ferramenta["inputSchema"]
        }
    }
    for ferramenta in listar_ferramentas()
]

# ... resto similar ao Claude
```

### Mistral

```python
from mistralai.client import MistralClient

client = MistralClient()

# Similar a OpenAI, usa formato de function calling padrão
```

### Google Gemini

```python
import google.generativeai as genai

genai.configure(api_key="...")

# Converte ferramentas MCP para formato Google
```

## 📊 Exemplo Completo: Script de Integração

```python
#!/usr/bin/env python3
"""
Script de exemplo: Assistente 3D com Claude API
"""

import sys
from pathlib import Path
import json
sys.path.insert(0, str(Path(__file__).parent))

from anthropic import Anthropic
from mcp_server import executar_ferramenta, listar_ferramentas

def assistente_impressao_3d():
    """Assistente interativo para impressão 3D."""
    
    client = Anthropic()
    ferramentas = listar_ferramentas()
    conversacao = []
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║      Assistente de Impressão 3D (Claude)                 ║")
    print("║      Digite 'sair' para encerrar                         ║")
    print("╚════════════════════════════════════════════════════════════╝\n")
    
    while True:
        # Entrada do usuário
        pedido = input("\nVocê: ").strip()
        
        if pedido.lower() == 'sair':
            print("Até logo!")
            break
        
        if not pedido:
            continue
        
        # Adiciona à conversação
        conversacao.append({"role": "user", "content": pedido})
        
        # Chama Claude
        resposta = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=4096,
            tools=ferramentas,
            messages=conversacao,
            system="""Você é um assistente especialista em impressão 3D.

Ajude o usuário a:
1. Gerar engrenagens, texto, relevos
2. Validar e otimizar modelos
3. Responder perguntas técnicas

Sempre:
- Use as ferramentas disponíveis para gerar modelos
- Explique parâmetros técnicos (módulo, dentes, escala)
- Dê dicas de impressão em FDM
- Valide resultados antes de entregar

Seja conciso mas completo nas respostas."""
        )
        
        # Processa resposta
        texto_resposta = ""
        assistente_content = []
        
        for bloco in resposta.content:
            if hasattr(bloco, 'text'):
                texto_resposta = bloco.text
                assistente_content.append(bloco)
                
            elif bloco.type == "tool_use":
                # Executa ferramenta
                print(f"\n[Executando: {bloco.name}...]")
                resultado = executar_ferramenta(bloco.name, bloco.input)
                
                # Adiciona à conversação
                assistente_content.append(bloco)
                
                # Envia resultado de volta para Claude processar
                resposta_ferramenta = client.messages.create(
                    model="claude-opus-5-5",
                    max_tokens=4096,
                    tools=ferramentas,
                    messages=[
                        *conversacao,
                        {"role": "assistant", "content": assistente_content},
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "tool_use_id": bloco.id,
                                    "content": json.dumps(resultado, ensure_ascii=False)
                                }
                            ]
                        }
                    ],
                    system="Continue ajudando o usuário com base no resultado."
                )
                
                # Extrai texto da resposta
                for bloco2 in resposta_ferramenta.content:
                    if hasattr(bloco2, 'text'):
                        texto_resposta = bloco2.text
        
        # Exibe resposta
        print(f"\nAssistente: {texto_resposta}")
        
        # Adiciona resposta à conversação
        conversacao.append({"role": "assistant", "content": assistente_content})
        conversacao.append({"role": "user", "content": f"[Resultado recebido]"})


if __name__ == "__main__":
    assistente_impressao_3d()
```

## 🔐 Segurança

### Considerações

1. **Validação de Entrada**: Todas as ferramentas validam parâmetros
2. **Limites de Arquivo**: Especifique tamanho máximo de saída
3. **Permissões**: Restrinja acesso aos diretórios
4. **Requisições Autenticadas**: Use chaves de API seguras

### Implementação

```python
def validar_entrada(nome_ferramenta, parametros):
    """Valida entrada antes de executar."""
    
    limites = {
        "gerar_engrenagem": {"modulo_max": 10, "dentes_max": 100},
        "foto_para_relevo": {"resolucao_max": 300, "escala_max": 50},
    }
    
    limite = limites.get(nome_ferramenta, {})
    
    for chave, valor in parametros.items():
        max_val = limite.get(f"{chave}_max")
        if max_val and valor > max_val:
            raise ValueError(f"{chave} excede limite: {max_val}")
```

## 📈 Monitoramento

Adicione logging para rastrear uso:

```python
import logging

logging.basicConfig(
    filename="impressao_3d.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("impressao3d")

def executar_ferramenta(nome, parametros):
    logger.info(f"Executando: {nome} com {parametros}")
    # ... rest of function
```

## 🎓 Próximos Passos

1. Configure o servidor MCP em produção
2. Integre com seu LLM favorito
3. Adicione validação e segurança específicas
4. Monitore uso e performance
5. Expanda com mais ferramentas (fatiamento, envio à impressora)

---

**Pronto para usar!** Execute `python exemplo_mcp.py` para testar localmente.
