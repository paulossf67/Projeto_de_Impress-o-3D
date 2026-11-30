# Guia Rápido - Sistema de Impressão 3D

## ⚡ Começar em 5 minutos

### 1. Instalação

```bash
# Instale as dependências
pip install -r requirements.txt

# Ou instale o pacote em modo desenvolvimento
pip install -e .
```

### 2. Seus Primeiros Modelos

#### Engrenagem

```bash
python -m interface.cli engrenagem gerar-engrenagem --dentes 20 --saida engrenagem.stl
```

#### Texto 3D

```bash
python -m interface.cli texto gerar-etiqueta --texto "OLA MUNDO" --saida ola.stl
```

#### Foto → Lithophane

```bash
python -m interface.cli relevo gerar-relevo sua_foto.jpg --tipo lithophane --saida relevo.stl
```

## 🎯 Casos de Uso Comuns

### Preciso de uma engrenagem que encaixe com outra

```bash
# Engrenagem 1: 20 dentes
python -m interface.cli engrenagem gerar-engrenagem --modulo 2 --dentes 20 --saida eng1.stl

# Engrenagem 2: 30 dentes (mesmo módulo!)
python -m interface.cli engrenagem gerar-engrenagem --modulo 2 --dentes 30 --saida eng2.stl
```

**Dica**: O módulo DEVE ser igual para ambas. Distância entre centros = (20+30) × 2 / 2 = 50mm

### Preciso gravar um nome em uma placa

```bash
python -m interface.cli texto gerar-etiqueta \
  --texto "MEU NOME" \
  --largura 100 \
  --altura 50 \
  --profundidade 3 \
  --saida placa.stl
```

### Minha foto ficou muito pesada (arquivo grande)

```bash
# Reduza a resolução
python -m interface.cli relevo gerar-relevo foto.jpg \
  --tipo lithophane \
  --resolucao 100 \
  --saida relevo.stl
```

### Preciso testar um arquivo STL

```bash
python -m interface.cli malha validar seu_arquivo.stl
```

## 📖 Uso Programático

Se prefere código Python:

```python
from geometria import Engrenagem

# Cria engrenagem
eng = Engrenagem(modulo=2.0, num_dentes=20)

# Gera modelo
modelo = eng.gerar_modelo_3d()

# Salva
modelo.save('minha_engrenagem.stl')
```

## 🔍 Troubleshooting

### "AttributeError: module 'cadquery' has no attribute..."

Instale a versão correta:
```bash
pip install cadquery==2.3.0 --force-reinstall
```

### "No module named 'trimesh'"

Reinstale as dependências:
```bash
pip install -r requirements.txt --upgrade
```

### Arquivo STL muito grande

Simplifique a malha:
```bash
python -m interface.cli malha simplificar arquivo.stl --fator 0.5 --saida saida.stl
```

### Foto resultando em arquivo grande

Reduza a resolução:
```bash
# De 150 para 100 pixels
--resolucao 100
```

## 💡 Dicas de Impressão

### Para Engrenagens FDM

1. Use **módulo 2-3** para robustez
2. Deixe **folga de 0.2mm** entre dentes (considere a expansão do filamento)
3. Oriente com dentes paralelos à mesa para melhor qualidade
4. Para engrenagens pequenas (<20 dentes), aumente o módulo

### Para Texto

1. Altura mínima: **1.5mm** para ser legível
2. Texto muito fina (<1mm) pode não imprimir bem
3. Suporte em texto é difícil - prefira relevo

### Para Lithophanes

1. Espessura: **1.5-3mm** para permitir passagem de luz
2. Resolução **100-150** é geralmente suficiente
3. Use foto com **alto contraste** para melhor efeito
4. Fotos com muitos tons cinza ficam pior

## 📚 Próximos Passos

1. Explore os exemplos em `exemplos/exemplo_completo.py`
2. Leia a documentação completa em `README.md`
3. Execute os testes: `python -m pytest testes/`
4. Experimente combinar componentes

## 🆘 Precisa de Ajuda?

```bash
# Ver todos os comandos disponíveis
python -m interface.cli --help

# Ver ajuda de um subcomando
python -m interface.cli engrenagem --help
python -m interface.cli texto --help
python -m interface.cli relevo --help
python -m interface.cli malha --help
```

---

**Dúvidas ou sugestões?** Consulte o `README.md` completo ou execute os exemplos!
