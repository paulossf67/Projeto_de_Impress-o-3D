# Índice do Projeto - Sistema de Impressão 3D

## 🎯 Comece Aqui

1. **[README.md](README.md)** - Documentação principal (1000+ linhas)
   - Características, instalação, uso
   - Conceitos técnicos
   - Exemplos de aplicação

2. **[GUIA_RAPIDO.md](GUIA_RAPIDO.md)** - Quick start (150+ linhas)
   - Começar em 5 minutos
   - Casos de uso comuns
   - Troubleshooting

3. **[STATUS.md](STATUS.md)** - Status do projeto
   - O que foi implementado
   - Checklist de validação
   - Métricas

---

## 📚 Documentação por Tópico

### Essencial
| Arquivo | Descrição |
|---------|-----------|
| [README.md](README.md) | Documentação completa do projeto |
| [GUIA_RAPIDO.md](GUIA_RAPIDO.md) | Quick start - comece aqui! |
| [INTEGRACAO_IA.md](INTEGRACAO_IA.md) | Integração com assistentes IA |
| [STATUS.md](STATUS.md) | Progresso e status do projeto |

### Código Principal
| Arquivo | Descrição | Linhas |
|---------|-----------|--------|
| [geometria/engrenagens.py](geometria/engrenagens.py) | Geração de engrenagens | 450+ |
| [geometria/texto.py](geometria/texto.py) | Texto 3D e etiquetas | 150+ |
| [geometria/relevo.py](geometria/relevo.py) | Fotos → 3D | 200+ |
| [malha/manipulacao.py](malha/manipulacao.py) | Operações em malhas | 350+ |
| [malha/exportar.py](malha/exportar.py) | Exportação de formatos | 200+ |
| [interface/cli.py](interface/cli.py) | Interface de linha de comando | 400+ |
| [mcp_server.py](mcp_server.py) | Servidor MCP para IA | 300+ |

### Testes e Exemplos
| Arquivo | Descrição | Tipo |
|---------|-----------|------|
| [testes/test_engrenagens.py](testes/test_engrenagens.py) | Testes unitários | Pytest |
| [exemplos/exemplo_completo.py](exemplos/exemplo_completo.py) | 6 exemplos de uso | Python |
| [exemplo_mcp.py](exemplo_mcp.py) | Exemplos do servidor MCP | Python |
| [teste_completo.py](teste_completo.py) | Teste de sistema (15+ testes) | Pytest |

### Configuração
| Arquivo | Descrição |
|---------|-----------|
| [requirements.txt](requirements.txt) | Dependências do projeto |
| [setup.py](setup.py) | Instalação via pip |
| [pytest.ini](pytest.ini) | Configuração de testes |
| [.gitignore](.gitignore) | Controle de versão |

---

## 🚀 Guias de Uso

### Para Iniciantes
1. Leia [GUIA_RAPIDO.md](GUIA_RAPIDO.md)
2. Instale: `pip install -r requirements.txt`
3. Execute exemplo: `python exemplos/exemplo_completo.py`
4. Teste CLI: `python -m interface.cli engrenagem gerar-engrenagem --dentes 20`

### Para Usar CLI
```bash
# Ver todos os comandos
python -m interface.cli --help

# Engrenagens
python -m interface.cli engrenagem --help
python -m interface.cli engrenagem gerar-engrenagem --dentes 20

# Texto
python -m interface.cli texto --help
python -m interface.cli texto gerar-etiqueta --texto "HELLO"

# Relevo de fotos
python -m interface.cli relevo --help
python -m interface.cli relevo gerar-relevo foto.jpg

# Manipular malhas
python -m interface.cli malha --help
python -m interface.cli malha validar arquivo.stl
```

### Para Uso Programático
```python
from geometria import Engrenagem, Texto3D, RelevodeFoto
from malha import ManipuladorMalha, ExportadorMalha

# Engrenagem
eng = Engrenagem(modulo=2.0, num_dentes=20)
modelo = eng.gerar_modelo_3d()
modelo.save('eng.stl')

# Texto
txt = Texto3D("HELLO", tamanho=20, altura=5)
modelo = txt.gerar_texto_3d()
modelo.save('txt.stl')

# Foto
relevo = RelevodeFoto('foto.jpg', escala_altura=10)
malha = relevo.gerar_lithophane()
malha.export('relevo.stl')
```

### Para Integração com IA
1. Leia [INTEGRACAO_IA.md](INTEGRACAO_IA.md)
2. Execute: `python exemplo_mcp.py`
3. Configure servidor MCP em seu assistente
4. Use as ferramentas disponíveis

---

## 🧪 Testar o Sistema

### Teste Rápido
```bash
python teste_completo.py
```

### Executar Exemplos
```bash
python exemplos/exemplo_completo.py
python exemplo_mcp.py
```

### Testes Unitários
```bash
python -m pytest testes/ -v
```

---

## 📊 Funcionalidades

### Engrenagens
- ✅ Perfil de evolvente
- ✅ Cálculo de parâmetros
- ✅ Validação de engrenamento
- ✅ Pares que engrenam

**Docs:** [README.md#engrenagens](README.md)  
**Código:** [geometria/engrenagens.py](geometria/engrenagens.py)

### Texto 3D
- ✅ Texto extruidado
- ✅ Texto em relevo
- ✅ Etiquetas com base

**Docs:** [README.md#texto](README.md)  
**Código:** [geometria/texto.py](geometria/texto.py)

### Fotos → 3D
- ✅ Lithophane
- ✅ Heightmap
- ✅ Simplificação automática

**Docs:** [README.md#fotos](README.md)  
**Código:** [geometria/relevo.py](geometria/relevo.py)

### Manipulação de Malhas
- ✅ Validação
- ✅ Reparação
- ✅ Transformações
- ✅ Simplificação

**Docs:** [README.md#malhas](README.md)  
**Código:** [malha/manipulacao.py](malha/manipulacao.py)

---

## 🎓 Conceitos Técnicos

### Engrenagens
- Módulo (m) = diâmetro_primitivo / num_dentes
- Perfil de evolvente para transmissão suave
- Ângulo de pressão (padrão 20°)
- Validação: mesmo módulo necessário para engrenar

**Leia:** [README.md#engrenagens](README.md)

### Lithophane
- Técnica de gravação por espessura
- Branco → espesso → pouca luz
- Preto → fino → muita luz
- Visualização com luz de fundo

**Leia:** [README.md#lithophane](README.md)

### Heightmap
- Mapa de altura onde pixel = elevação
- Claro → altura máxima
- Escuro → altura mínima
- Relevo que aproxima a textura

**Leia:** [README.md#heightmap](README.md)

---

## 🔗 Referências Rápidas

### Instalar
```bash
pip install -r requirements.txt
```

### Começar
```bash
python exemplos/exemplo_completo.py
```

### Testar
```bash
python teste_completo.py
```

### Usar CLI
```bash
python -m interface.cli engrenagem gerar-engrenagem --dentes 20
```

### Ver Ajuda
```bash
python -m interface.cli --help
```

---

## 📁 Estrutura Resumida

```
Projeto de Impressão 3D/
├── geometria/           → Geração de formas
├── malha/              → Manipulação de malhas
├── interface/          → CLI
├── testes/             → Testes automatizados
├── exemplos/           → Exemplos de código
├── saidas/             → Arquivos gerados
├── README.md           → Documentação principal
├── GUIA_RAPIDO.md      → Quick start
├── INTEGRACAO_IA.md    → Integração IA
├── STATUS.md           → Progresso
├── INDICE.md           → Este arquivo
├── mcp_server.py       → Servidor MCP
├── teste_completo.py   → Teste de sistema
└── requirements.txt    → Dependências
```

---

## ✨ Destaques do Projeto

🎯 **Pronto para Usar:** Instale e comece imediatamente  
📚 **Bem Documentado:** 1000+ linhas de documentação  
🧪 **Testado:** 15+ testes automatizados  
🤖 **IA Ready:** Servidor MCP para integração com assistentes  
🔧 **Extensível:** Código modular e bem estruturado  
📦 **Múltiplos Formatos:** STL, OBJ, PLY, 3MF  

---

## 🆘 Precisa de Ajuda?

| Dúvida | Consulte |
|--------|----------|
| Instalação | [GUIA_RAPIDO.md](GUIA_RAPIDO.md) |
| Como usar CLI | [README.md](README.md) |
| Como usar em Python | [exemplos/](exemplos/) |
| Como integrar com IA | [INTEGRACAO_IA.md](INTEGRACAO_IA.md) |
| Conceitos técnicos | [README.md#conceitos](README.md) |
| O que foi implementado | [STATUS.md](STATUS.md) |

---

## 🚀 Próximos Passos

1. ✅ Leia [GUIA_RAPIDO.md](GUIA_RAPIDO.md)
2. ✅ Instale: `pip install -r requirements.txt`
3. ✅ Teste: `python teste_completo.py`
4. ✅ Explore exemplos: `python exemplos/exemplo_completo.py`
5. ✅ Use CLI: `python -m interface.cli engrenagem gerar-engrenagem`

**Bom uso! 🎉**
