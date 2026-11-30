# Sistema de Impressão 3D em Python

Um projeto completo em Python para converter fotos, texto e parâmetros técnicos em modelos 3D prontos para impressão em impressoras FDM.

## 🎯 Características

- **Engrenagens**: Gera engrenagens com perfil de evolvente parametrizado (módulo, número de dentes, ângulo de pressão)
- **Texto 3D**: Converte texto em sólidos 3D extruidados ou em relevo
- **Fotos → 3D**: Converte imagens em relevos (lithophane/heightmap)
- **Manipulação de Malhas**: Validação, reparo, simplificação e transformação de geometrias
- **CLI Intuitiva**: Ferramenta de linha de comando para operações rápidas
- **Exportação**: Suporte para STL, OBJ, PLY e outros formatos

## 📦 Dependências

```bash
numpy>=1.21.0
trimesh>=3.15.0
pillow>=9.0.0
cadquery>=2.3.0
scipy>=1.7.0
click>=8.0.0
matplotlib>=3.5.0
```

## 🚀 Instalação

### Via pip (desenvolvimento)

```bash
cd "Projeto de Impressão 3D"
pip install -e .
```

### Manual

```bash
pip install -r requirements.txt
```

## 💡 Uso

### Linha de Comando (CLI)

#### Engrenagens

```bash
# Gerar uma engrenagem simples
python -m interface.cli engrenagem gerar-engrenagem --modulo 2 --dentes 20 --saida engrenagem.stl

# Gerar um par de engrenagens que engrenam
python -m interface.cli engrenagem gerar-par --modulo 2 --dentes1 20 --dentes2 30 \
  --saida1 eng1.stl --saida2 eng2.stl
```

#### Texto 3D

```bash
# Gerar texto extruidado
python -m interface.cli texto gerar-texto --texto "HELLO" --tamanho 20 --altura 5 --saida texto.stl

# Gerar etiqueta com texto gravado
python -m interface.cli texto gerar-etiqueta --texto "ETIQUETA" --largura 100 --altura 50 --saida etiqueta.stl
```

#### Fotos → Relevo

```bash
# Converter foto em lithophane
python -m interface.cli relevo gerar-relevo foto.jpg --tipo lithophane --saida lithophane.stl

# Converter foto em heightmap (relevo de altura)
python -m interface.cli relevo gerar-relevo foto.jpg --tipo heightmap --saida heightmap.stl
```

#### Manipulação de Malhas

```bash
# Validar um arquivo STL
python -m interface.cli malha validar modelo.stl

# Reparar uma malha com problemas
python -m interface.cli malha reparar modelo.stl --saida modelo_reparado.stl

# Simplificar uma malha
python -m interface.cli malha simplificar modelo.stl --fator 0.5 --saida modelo_simples.stl
```

### Programaticamente (Python)

#### Engrenagens

```python
from geometria import Engrenagem, validar_engrenamento, calcular_distancia_centros

# Criar engrenagem
eng = Engrenagem(modulo=2.0, num_dentes=20)

# Exibir parâmetros
print(eng.exportar_parametros())

# Gerar modelo 3D
modelo = eng.gerar_modelo_3d()
modelo.save('engrenagem.stl')

# Validar engrenamento de um par
eng1 = Engrenagem(modulo=2.0, num_dentes=20)
eng2 = Engrenagem(modulo=2.0, num_dentes=30)
é_válido, msg = validar_engrenamento(eng1, eng2)

# Calcular distância entre centros
distancia = calcular_distancia_centros(eng1, eng2)
print(f"Distância entre centros: {distancia:.2f} mm")
```

#### Texto 3D

```python
from geometria import Texto3D, criar_etiqueta_simples

# Texto simples
obj_texto = Texto3D("HELLO", tamanho=20, altura=5)
modelo = obj_texto.gerar_texto_3d()
modelo.save('texto.stl')

# Etiqueta rápida
modelo = criar_etiqueta_simples("ETIQUETA", largura=100, altura=50, profundidade=3)
modelo.save('etiqueta.stl')

# Texto em relevo
obj_texto = Texto3D("GRAVADO", tamanho=15, altura=3)
modelo = obj_texto.gerar_em_relevo(profundidade_gravacao=2)
modelo.save('texto_gravado.stl')
```

#### Fotos → Relevo

```python
from geometria import RelevodeFoto, gerar_relevo_rapido

# Lithophane
relevo = RelevodeFoto('foto.jpg', escala_altura=10, resolucao=150)
malha = relevo.gerar_lithophane()
malha.export('lithophane.stl')

# Heightmap
malha = relevo.gerar_malha_gridz()
malha.export('heightmap.stl')

# Função rápida
gerar_relevo_rapido('foto.jpg', tipo='lithophane', saida_stl='saida.stl')
```

#### Manipulação de Malhas

```python
from malha import ManipuladorMalha, reparar_malha_simples

# Validar malha
manipulador = ManipuladorMalha('modelo.stl')
validacao = manipulador.validar_malha()
print(f"Válida: {validacao['é_válida']}")
print(f"Fechada: {validacao['é_fechada']}")

# Transformações
manipulador.rotacionar('z', 45)
manipulador.escalar(1.5)
manipulador.transladar(10, 20, 0)
manipulador.centralizar()
manipulador.alinhar_z()

# Simplificação
manipulador.simplificar_malha(fator_reducao=0.5)

# Suavização
manipulador.suavizar_malha(iteracoes=5)

# Exportar
manipulador.exportar('modelo_transformado.stl')

# Reparar malha automaticamente
reparar_malha_simples('modelo.stl', 'modelo_reparado.stl')
```

## 📂 Estrutura do Projeto

```
Projeto de Impressão 3D/
├── geometria/
│   ├── __init__.py
│   ├── engrenagens.py      # Geração de engrenagens com evolvente
│   ├── texto.py            # Texto 3D e etiquetas
│   └── relevo.py           # Conversão de fotos em 3D
├── malha/
│   ├── __init__.py
│   ├── manipulacao.py      # Operações em malhas
│   └── exportar.py         # Exportação em diversos formatos
├── interface/
│   ├── __init__.py
│   └── cli.py              # Interface CLI com Click
├── testes/
│   ├── __init__.py
│   └── test_engrenagens.py # Testes unitários
├── exemplos/
│   └── exemplo_completo.py # Exemplos de uso
├── saidas/                 # Diretório para arquivos gerados
├── requirements.txt        # Dependências
└── README.md              # Este arquivo
```

## 🧮 Conceitos Técnicos

### Engrenagens

- **Módulo (m)**: Tamanho do dente. Diâmetro primitivo = m × número de dentes
- **Perfil de Evolvente**: Curva que define o flanco do dente, garantindo transmissão suave
- **Ângulo de Pressão (α)**: Normalmente 20°. Define a inclinação do flanco
- **Adenda/Dedenda**: Altura acima e abaixo do círculo primitivo

#### Validação de Engrenamento
Duas engrenagens engrenam corretamente quando:
1. Têm o mesmo módulo
2. Estão afastadas pela distância: `d = (z₁ + z₂) × m / 2`

### Lithophane

Técnica de gravação onde a espessura da peça codifica a luminosidade:
- **Branco** (claro) → espesso → pouca luz passa
- **Preto** (escuro) → fino → muita luz passa

Resultado: quando seguro contra luz, a imagem é visível por transparência.

### Heightmap

Mapa de altura onde cada pixel codifica elevação:
- Tons claros → altura máxima
- Tons escuros → altura mínima

Cria um relevo em 3D que aproxima a textura da foto.

## ✅ Testes

```bash
# Executar testes
python -m pytest testes/test_engrenagens.py -v

# Executar exemplos
python exemplos/exemplo_completo.py
```

## 🔧 Configuração e Personalização

### Parâmetros de Engrenagens para FDM

Para impressão em FDM:
- **Módulo**: 1.5-3.0 mm (maior = peça mais robusta)
- **Número de dentes**: 15-50 (mais dentes = engrenamento mais suave)
- **Folga**: 0.1-0.3 mm entre dentes (considere expansão térmica do filamento)

### Resolução de Relevos

- **Resolução baixa** (50-100): Rápido, menos detalhes
- **Resolução média** (100-200): Balanço bom
- **Resolução alta** (200+): Muito detalhado, arquivos grandes

## 📝 Exemplos de Aplicação

1. **Mecanismos**: Engrenagens para sistemas mecânicos simples
2. **Etiquetas e Placas**: Texto gravado em bases
3. **Fotos em Relevo**: Lithophanes decorativas
4. **Prototipagem Rápida**: Testar designs antes de produção final
5. **Educação**: Demonstrar conceitos de engenharia

## ⚠️ Limitações e Considerações

- **FDM tem tolerâncias** (~±0.1-0.2 mm). Engrenagens de precisão podem exigir ajustes
- **Peças FDM são anisotrópicas**: mais fracas entre camadas. Oriente com cuidado
- **Paredes finas** podem precisar suporte. Mínimo recomendado: 1.2 mm
- **Lithophanes** precisam ser finas o suficiente para luz passar (1.5-3 mm)
- **Resolução alta** = arquivos grandes. Simplifique se necessário

## 🚀 Próximas Melhorias

- [ ] Integração com slicers (PrusaSlicer, OrcaSlicer)
- [ ] Suporte a envio direto para impressora (Moonraker/OctoPrint)
- [ ] Interface gráfica (PyQt/Tkinter)
- [ ] Assistente IA para descrição em linguagem natural
- [ ] Gerador de suportes automático
- [ ] Calculadora de peso/material
- [ ] Integração com servidor MCP

## 📄 Licença

Este projeto é fornecido como está, para fins educacionais e de prototipagem.

## 🤝 Contribuições

Contribuições são bem-vindas! Abra uma issue ou PR com sugestões.

## 📞 Contato

Para dúvidas, entre em contato ou abra uma issue no repositório.

---

**Última atualização**: 2026-11-30  
**Versão**: 1.0
