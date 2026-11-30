"""
Interface de linha de comando (CLI) para o sistema de impressão 3D.

Oferece comandos para gerar engrenagens, texto, relevos, e gerenciar arquivos.
"""

import click
import sys
from pathlib import Path
import json

# Adiciona diretório pai ao path para imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from geometria.engrenagens import Engrenagem, validar_engrenamento
from geometria.texto import Texto3D, criar_etiqueta_simples
from geometria.relevo import RelevodeFoto, gerar_relevo_rapido
from malha.manipulacao import ManipuladorMalha, reparar_malha_simples
from malha.exportar import ExportadorMalha, obter_tamanho_arquivo_estimado


@click.group()
def cli():
    """Sistema de Impressão 3D - Ferramenta CLI"""
    pass


@cli.group()
def engrenagem():
    """Comandos para gerar engrenagens"""
    pass


@engrenagem.command()
@click.option('--modulo', type=float, default=2.0, help='Módulo da engrenagem')
@click.option('--dentes', type=int, default=20, help='Número de dentes')
@click.option('--angulo', type=float, default=20.0, help='Ângulo de pressão em graus')
@click.option('--saida', type=click.Path(), default='engrenagem.stl', help='Arquivo de saída')
def gerar_engrenagem(modulo, dentes, angulo, saida):
    """Gera uma engrenagem com perfil de evolvente."""
    click.echo(f"Gerando engrenagem: módulo={modulo}, dentes={dentes}")

    try:
        eng = Engrenagem(modulo, dentes, angulo)

        click.echo("Parâmetros calculados:")
        for chave, valor in eng.exportar_parametros().items():
            if isinstance(valor, float):
                click.echo(f"  {chave}: {valor:.2f}")
            else:
                click.echo(f"  {chave}: {valor}")

        modelo = eng.gerar_modelo_3d()

        if modelo is not None:
            modelo.export(saida)
            click.echo(f"[OK] Salvo em: {saida}")
        else:
            click.echo("[ERRO] Falha ao gerar modelo", err=True)

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@engrenagem.command()
@click.option('--modulo', type=float, default=2.0, help='Módulo (igual para ambas)')
@click.option('--dentes1', type=int, default=20, help='Dentes da engrenagem 1')
@click.option('--dentes2', type=int, default=30, help='Dentes da engrenagem 2')
@click.option('--saida1', type=click.Path(), default='engrenagem1.stl')
@click.option('--saida2', type=click.Path(), default='engrenagem2.stl')
def gerar_par(modulo, dentes1, dentes2, saida1, saida2):
    """Gera um par de engrenagens que engrenam corretamente."""
    click.echo(f"Gerando par de engrenagens (m={modulo})")

    try:
        eng1 = Engrenagem(modulo, dentes1)
        eng2 = Engrenagem(modulo, dentes2)

        # Valida engrenamento
        é_válido, mensagem = validar_engrenamento(eng1, eng2)

        if é_válido:
            click.echo(f"[OK] Engrenamento validado: {mensagem}")
        else:
            click.echo(f"[ERRO] Erro de engrenamento: {mensagem}", err=True)
            return

        # Gera modelos
        modelo1 = eng1.gerar_modelo_3d()
        modelo2 = eng2.gerar_modelo_3d()

        if modelo1 and modelo2:
            modelo1.export(saida1)
            modelo2.export(saida2)
            click.echo(f"[OK] Engrenagem 1: {saida1}")
            click.echo(f"[OK] Engrenagem 2: {saida2}")

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@cli.group()
def texto():
    """Comandos para gerar texto 3D"""
    pass


@texto.command()
@click.option('--texto', type=str, default='TESTE', help='Texto a gerar')
@click.option('--tamanho', type=float, default=20.0, help='Tamanho da fonte em mm')
@click.option('--altura', type=float, default=5.0, help='Altura de extrusão em mm')
@click.option('--saida', type=click.Path(), default='texto.stl')
def gerar_texto(texto, tamanho, altura, saida):
    """Gera texto em 3D."""
    click.echo(f"Gerando texto 3D: '{texto}'")

    try:
        obj_texto = Texto3D(texto, tamanho=tamanho, altura=altura)
        modelo = obj_texto.gerar_texto_3d()

        if modelo:
            modelo.export(saida)
            click.echo(f"[OK] Salvo em: {saida}")
        else:
            click.echo("[ERRO] Erro ao gerar", err=True)

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@texto.command()
@click.option('--texto', type=str, default='ETIQUETA', help='Texto a gravar')
@click.option('--largura', type=float, default=80.0, help='Largura em mm')
@click.option('--altura', type=float, default=40.0, help='Altura em mm')
@click.option('--profundidade', type=float, default=3.0, help='Profundidade em mm')
@click.option('--saida', type=click.Path(), default='etiqueta.stl')
def gerar_etiqueta(texto, largura, altura, profundidade, saida):
    """Gera uma etiqueta com texto gravado."""
    click.echo(f"Gerando etiqueta: '{texto}'")

    try:
        modelo = criar_etiqueta_simples(texto, largura, altura, profundidade)

        if modelo:
            modelo.export(saida)
            click.echo(f"[OK] Salvo em: {saida}")
        else:
            click.echo("[ERRO] Erro ao gerar", err=True)

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)


@cli.group()
def relevo():
    """Comandos para gerar relevo de fotos"""
    pass


@relevo.command()
@click.argument('imagem', type=click.Path(exists=True))
@click.option('--tipo', type=click.Choice(['lithophane', 'heightmap']),
              default='lithophane', help='Tipo de relevo')
@click.option('--saida', type=click.Path(), default=None)
@click.option('--escala', type=float, default=10.0, help='Escala de altura em mm')
@click.option('--resolucao', type=int, default=150, help='Resolução da malha')
def gerar_relevo(imagem, tipo, saida, escala, resolucao):
    """Converte imagem em relevo 3D."""
    if saida is None:
        base = Path(imagem).stem
        saida = f"{base}_{tipo}.stl"

    click.echo(f"Convertendo {imagem} → {tipo}")

    try:
        relevo = RelevodeFoto(imagem, escala_altura=escala, resolucao=resolucao)

        if tipo == "lithophane":
            malha = relevo.gerar_lithophane()
        else:
            malha = relevo.gerar_malha_gridz()

        # Simplifica
        malha_simp = relevo.simplificar_malha(malha, fator_reducao=0.6)

        malha_simp.export(saida)

        tamanho_mb = obter_tamanho_arquivo_estimado(malha_simp)
        click.echo(f"[OK] Salvo em: {saida} ({tamanho_mb:.2f} MB)")

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@cli.group()
def malha():
    """Comandos para manipular malhas"""
    pass


@malha.command()
@click.argument('arquivo', type=click.Path(exists=True))
def validar(arquivo):
    """Valida um arquivo STL/OBJ/PLY."""
    click.echo(f"Validando: {arquivo}")

    try:
        manipulador = ManipuladorMalha(arquivo)
        validacao = manipulador.validar_malha()

        click.echo("\nValidação:")
        for chave, valor in validacao.items():
            if chave != "problemas":
                if isinstance(valor, float):
                    click.echo(f"  {chave}: {valor:.2f}")
                else:
                    click.echo(f"  {chave}: {valor}")

        if validacao["problemas"]:
            click.echo("\nProblemas detectados:")
            for problema in validacao["problemas"]:
                click.echo(f"  ⚠ {problema}")
        else:
            click.echo("\n[OK] Malha válida!")

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)


@malha.command()
@click.argument('arquivo_entrada', type=click.Path(exists=True))
@click.option('--saida', type=click.Path(), default=None)
def reparar(arquivo_entrada, saida):
    """Repara uma malha com problemas."""
    click.echo(f"Reparando: {arquivo_entrada}")

    try:
        reparar_malha_simples(arquivo_entrada, saida)
    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@malha.command()
@click.argument('arquivo', type=click.Path(exists=True))
@click.option('--fator', type=float, default=0.5,
              help='Fração de faces a manter (0-1)')
@click.option('--saida', type=click.Path(), default=None)
def simplificar(arquivo, fator, saida):
    """Simplifica uma malha reduzindo número de faces."""
    if saida is None:
        base = Path(arquivo).stem
        saida = f"{base}_simplificado.stl"

    click.echo(f"Simplificando: {arquivo}")

    try:
        manipulador = ManipuladorMalha(arquivo)
        info_antes = manipulador.obter_info()

        manipulador.simplificar_malha(fator)
        info_depois = manipulador.obter_info()

        manipulador.exportar(saida)

        redacao = 100 * (1 - info_depois['num_faces'] / info_antes['num_faces'])
        click.echo(f"Faces: {info_antes['num_faces']} → {info_depois['num_faces']} (-{redacao:.1f}%)")
        click.echo(f"[OK] Salvo em: {saida}")

    except Exception as e:
        click.echo(f"[ERRO] Erro: {e}", err=True)
        sys.exit(1)


@cli.command()
def info():
    """Mostra informações do projeto."""
    info_texto = """
╔════════════════════════════════════════════════════════════╗
║          Sistema de Impressão 3D - v1.0                   ║
║                                                            ║
║  Converte fotos, texto e parâmetros em modelos 3D         ║
║  prontos para impressão em impressora FDM.                ║
║                                                            ║
║  Componentes:                                              ║
║  • Engrenagens com perfil de evolvente                    ║
║  • Texto 3D e etiquetas                                   ║
║  • Conversão de fotos em relevo/lithophane               ║
║  • Manipulação e validação de malhas                      ║
║                                                            ║
║  Uso: impressao3d [comando] [opções]                      ║
╚════════════════════════════════════════════════════════════╝

Exemplos:

  Engrenagem simples:
    impressao3d engrenagem gerar-engrenagem --modulo 2 --dentes 20

  Etiqueta com texto:
    impressao3d texto gerar-etiqueta --texto "MINHA ETIQUETA"

  Foto → Lithophane:
    impressao3d relevo gerar-relevo foto.jpg --tipo lithophane

  Validar STL:
    impressao3d malha validar modelo.stl

  Simplificar malha:
    impressao3d malha simplificar modelo.stl --fator 0.5
"""
    click.echo(info_texto)


if __name__ == '__main__':
    cli()
