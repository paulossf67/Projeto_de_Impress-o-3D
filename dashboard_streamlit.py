"""
Dashboard Visual com Streamlit.

Interface web interativa para o sistema de impressão 3D.

Uso:
    streamlit run dashboard_streamlit.py

Requer:
    pip install streamlit plotly pillow
"""

import sys
from pathlib import Path
import json
import tempfile
import io

sys.path.insert(0, str(Path(__file__).parent))

try:
    import streamlit as st
    import plotly.graph_objects as go
    from PIL import Image
except ImportError:
    print("❌ Dependências Streamlit não instaladas")
    print("   Execute: pip install streamlit plotly pillow")
    sys.exit(1)

from geometria.engrenagens import Engrenagem, validar_engrenamento, calcular_distancia_centros
from geometria.texto import Texto3D, criar_etiqueta_simples
from geometria.relevo import RelevodeFoto
from malha.manipulacao import ManipuladorMalha
from malha.exportar import ExportadorMalha
import trimesh


# Configuração da página
st.set_page_config(
    page_title="Impressão 3D Dashboard",
    page_icon="🖨️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos customizados
st.markdown("""
    <style>
    .titulo { font-size: 2.5em; color: #FF6B6B; }
    .subtitulo { font-size: 1.5em; color: #4ECDC4; }
    .caixa-info { background-color: #f0f0f0; padding: 1em; border-radius: 0.5em; }
    </style>
""", unsafe_allow_html=True)


def pagina_inicial():
    """Página inicial do dashboard."""

    st.markdown("# 🖨️ Sistema de Impressão 3D", unsafe_allow_html=True)
    st.markdown("Dashboard interativo para gerar modelos 3D")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Funcionalidades", "7+", "+3 novas")
    with col2:
        st.metric("Formatos", "4", "STL, OBJ, PLY, 3MF")
    with col3:
        st.metric("Status", "✅ Online", "Pronto")

    st.divider()

    st.write("""
    ### 🎯 O que você pode fazer aqui:

    1. **⚙️ Engrenagens** - Crie engrenagens com perfil de evolvente
    2. **✍️ Texto 3D** - Converta texto em sólidos 3D
    3. **🖼️ Fotos** - Transforme fotos em lithophane/relevo
    4. **🛠️ Malhas** - Valide e otimize modelos
    5. **📊 Visualização** - Veja previews em tempo real

    ### 🚀 Comece Agora

    Use o menu lateral para escolher a operação!
    """)


def pagina_engrenagens():
    """Página de geração de engrenagens."""

    st.markdown("## ⚙️ Engrenagens")

    modo = st.radio("Escolha o modo:", ["Engrenagem Simples", "Par de Engrenagens"])

    if modo == "Engrenagem Simples":
        col1, col2 = st.columns(2)

        with col1:
            modulo = st.slider("Módulo (m)", 0.5, 5.0, 2.0, 0.5)
            num_dentes = st.slider("Número de Dentes", 10, 100, 20)
            angulo = st.slider("Ângulo de Pressão (°)", 15, 25, 20)

        with col2:
            profundidade = st.slider("Profundidade (mm)", 1, 20, 5)
            face_width = st.slider("Face Width (mm)", 5, 30, 10)
            st.info(f"Diâmetro Primitivo: {modulo * num_dentes:.2f}mm")

        if st.button("Gerar Engrenagem", key="btn_eng"):
            with st.spinner("Gerando engrenagem..."):
                try:
                    eng = Engrenagem(modulo, num_dentes, angulo, profundidade, face_width)

                    # Exibe parâmetros
                    params = eng.exportar_parametros()
                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Diam. Primitivo", f"{params['diametro_primitivo']:.2f}mm")
                    with col2:
                        st.metric("Diam. Externo", f"{params['diametro_externo']:.2f}mm")
                    with col3:
                        st.metric("Diam. Interno", f"{params['diametro_interno']:.2f}mm")
                    with col4:
                        st.metric("Face Width", f"{params['face_width']}mm")

                    # Gera modelo
                    modelo = eng.gerar_modelo_3d()

                    if modelo:
                        # Salva temporariamente
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
                            modelo.save(tmp.name)

                            st.success("✅ Engrenagem gerada com sucesso!")

                            with open(tmp.name, 'rb') as f:
                                st.download_button(
                                    "⬇️ Baixar STL",
                                    f.read(),
                                    "engrenagem.stl",
                                    "application/octet-stream"
                                )

                except Exception as e:
                    st.error(f"❌ Erro: {e}")

    elif modo == "Par de Engrenagens":
        col1, col2, col3 = st.columns(3)

        with col1:
            modulo = st.slider("Módulo (m)", 0.5, 5.0, 2.0, 0.5, key="par_modulo")
        with col2:
            dentes1 = st.slider("Dentes Eng. 1", 10, 100, 20, key="par_dentes1")
        with col3:
            dentes2 = st.slider("Dentes Eng. 2", 10, 100, 30, key="par_dentes2")

        if st.button("Gerar Par", key="btn_par"):
            with st.spinner("Gerando par de engrenagens..."):
                try:
                    eng1 = Engrenagem(modulo, dentes1)
                    eng2 = Engrenagem(modulo, dentes2)

                    # Valida
                    é_válido, msg = validar_engrenamento(eng1, eng2)

                    if é_válido:
                        dist = calcular_distancia_centros(eng1, eng2)
                        st.info(f"✅ Válido! Distância entre centros: {dist:.2f}mm")

                        col1, col2 = st.columns(2)

                        with col1:
                            modelo1 = eng1.gerar_modelo_3d()
                            if modelo1:
                                with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
                                    modelo1.save(tmp.name)
                                    with open(tmp.name, 'rb') as f:
                                        st.download_button(
                                            f"⬇️ Engrenagem 1 ({dentes1}T)",
                                            f.read(),
                                            "eng1.stl"
                                        )

                        with col2:
                            modelo2 = eng2.gerar_modelo_3d()
                            if modelo2:
                                with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
                                    modelo2.save(tmp.name)
                                    with open(tmp.name, 'rb') as f:
                                        st.download_button(
                                            f"⬇️ Engrenagem 2 ({dentes2}T)",
                                            f.read(),
                                            "eng2.stl"
                                        )

                        st.success("✅ Par gerado com sucesso!")
                    else:
                        st.error(f"❌ {msg}")

                except Exception as e:
                    st.error(f"❌ Erro: {e}")


def pagina_texto():
    """Página de texto 3D."""

    st.markdown("## ✍️ Texto 3D")

    modo = st.radio("Escolha:", ["Texto Simples", "Etiqueta"], key="texto_modo")

    if modo == "Texto Simples":
        col1, col2 = st.columns(2)

        with col1:
            texto = st.text_input("Texto", "HELLO", max_chars=50)
            tamanho = st.slider("Tamanho (mm)", 10, 50, 20)

        with col2:
            altura = st.slider("Altura Extrude (mm)", 1, 20, 5)

        if st.button("Gerar Texto", key="btn_texto"):
            with st.spinner("Gerando texto 3D..."):
                try:
                    obj_texto = Texto3D(texto, tamanho=tamanho, altura=altura)
                    modelo = obj_texto.gerar_texto_3d()

                    if modelo:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
                            modelo.save(tmp.name)
                            with open(tmp.name, 'rb') as f:
                                st.success("✅ Texto gerado!")
                                st.download_button("⬇️ Baixar STL", f.read(), "texto.stl")

                except Exception as e:
                    st.error(f"❌ Erro: {e}")

    else:  # Etiqueta
        col1, col2 = st.columns(2)

        with col1:
            texto = st.text_input("Texto para Etiqueta", "ETIQUETA", max_chars=30, key="etiq_texto")
            largura = st.slider("Largura (mm)", 50, 200, 100, key="etiq_larg")

        with col2:
            altura = st.slider("Altura (mm)", 30, 100, 50, key="etiq_alt")
            profundidade = st.slider("Profundidade (mm)", 1, 10, 3, key="etiq_prof")

        if st.button("Gerar Etiqueta", key="btn_etiq"):
            with st.spinner("Gerando etiqueta..."):
                try:
                    modelo = criar_etiqueta_simples(texto, largura, altura, profundidade)

                    if modelo:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
                            modelo.save(tmp.name)
                            with open(tmp.name, 'rb') as f:
                                st.success("✅ Etiqueta gerada!")
                                st.download_button("⬇️ Baixar STL", f.read(), "etiqueta.stl")

                except Exception as e:
                    st.error(f"❌ Erro: {e}")


def pagina_fotos():
    """Página de conversão de fotos."""

    st.markdown("## 🖼️ Fotos → Relevo")

    # Upload de arquivo
    arquivo = st.file_uploader("Selecione uma imagem", type=["jpg", "jpeg", "png"])

    if arquivo:
        # Exibe preview
        img = Image.open(arquivo)
        col1, col2 = st.columns(2)

        with col1:
            st.image(img, caption="Preview da Imagem", use_column_width=True)

        with col2:
            tipo = st.radio("Tipo de Relevo:", ["Lithophane", "Heightmap"])
            escala = st.slider("Escala de Altura (mm)", 1, 30, 10)
            resolucao = st.slider("Resolução", 50, 200, 100)

        if st.button("Converter", key="btn_relevo"):
            with st.spinner("Convertendo imagem..."):
                try:
                    # Salva temporariamente
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                        arquivo.save(tmp.name)

                        # Gera relevo
                        relevo = RelevodeFoto(tmp.name, escala_altura=escala, resolucao=resolucao)

                        if tipo == "Lithophane":
                            malha = relevo.gerar_lithophane()
                            tipo_nome = "lithophane"
                        else:
                            malha = relevo.gerar_malha_gridz()
                            tipo_nome = "heightmap"

                        # Simplifica
                        malha_simp = relevo.simplificar_malha(malha, fator_reducao=0.6)

                        # Salva
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp_stl:
                            malha_simp.export(tmp_stl.name)

                            st.success(f"✅ {tipo} gerado!")
                            st.metric("Faces", len(malha_simp.faces))

                            with open(tmp_stl.name, 'rb') as f:
                                st.download_button(
                                    "⬇️ Baixar STL",
                                    f.read(),
                                    f"relevo_{tipo_nome}.stl"
                                )

                except Exception as e:
                    st.error(f"❌ Erro: {e}")


def pagina_malhas():
    """Página de manipulação de malhas."""

    st.markdown("## 🛠️ Manipulação de Malhas")

    operacao = st.radio(
        "Escolha a operação:",
        ["Validar", "Simplificar", "Visualizar"]
    )

    # Upload
    arquivo = st.file_uploader("Selecione um STL/OBJ/PLY", type=["stl", "obj", "ply"])

    if arquivo:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp:
            tmp.write(arquivo.getbuffer())
            tmp_path = tmp.name

            if operacao == "Validar":
                try:
                    manipulador = ManipuladorMalha(tmp_path)
                    validacao = manipulador.validar_malha()

                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Vértices", validacao['vertices'])
                    with col2:
                        st.metric("Faces", validacao['faces'])
                    with col3:
                        st.metric("Válida", "✅ Sim" if validacao['é_válida'] else "❌ Não")
                    with col4:
                        st.metric("Fechada", "✅ Sim" if validacao['é_fechada'] else "❌ Não")

                    if validacao['problemas']:
                        with st.expander("⚠️ Problemas Detectados"):
                            for problema in validacao['problemas']:
                                st.warning(problema)

                except Exception as e:
                    st.error(f"❌ Erro: {e}")

            elif operacao == "Simplificar":
                fator = st.slider("Fator de Redução", 0.1, 1.0, 0.5)

                if st.button("Simplificar"):
                    try:
                        manipulador = ManipuladorMalha(tmp_path)
                        faces_antes = len(manipulador.malha.faces)

                        manipulador.simplificar_malha(fator)
                        faces_depois = len(manipulador.malha.faces)

                        reducao = 100 * (1 - faces_depois / faces_antes)

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Faces Antes", faces_antes)
                        with col2:
                            st.metric("Faces Depois", faces_depois)
                        with col3:
                            st.metric("Redução", f"{reducao:.1f}%")

                        with tempfile.NamedTemporaryFile(delete=False, suffix=".stl") as tmp_out:
                            manipulador.exportar(tmp_out.name)

                            with open(tmp_out.name, 'rb') as f:
                                st.success("✅ Simplificado!")
                                st.download_button("⬇️ Baixar STL", f.read(), "simplificado.stl")

                    except Exception as e:
                        st.error(f"❌ Erro: {e}")

            elif operacao == "Visualizar":
                try:
                    malha = trimesh.load(tmp_path)

                    st.metric("Faces", len(malha.faces))
                    st.metric("Volume", f"{malha.volume:.2f} mm³" if malha.is_watertight else "N/A")

                    # Visualização básica
                    fig = go.Figure()

                    # Adiciona triângulos como scatter
                    vertices = malha.vertices
                    fig.add_trace(go.Scatter3d(
                        x=vertices[:, 0],
                        y=vertices[:, 1],
                        z=vertices[:, 2],
                        mode='markers',
                        marker=dict(size=2, color='blue', opacity=0.8)
                    ))

                    fig.update_layout(
                        scene=dict(aspectmode='data'),
                        title="Visualização da Malha",
                        height=600
                    )

                    st.plotly_chart(fig, use_container_width=True)

                except Exception as e:
                    st.error(f"❌ Erro ao visualizar: {e}")


def main():
    """Função principal."""

    # Sidebar
    with st.sidebar:
        st.markdown("## 📋 Menu")

        pagina = st.radio(
            "Escolha a página:",
            [
                "🏠 Início",
                "⚙️ Engrenagens",
                "✍️ Texto 3D",
                "🖼️ Fotos",
                "🛠️ Malhas"
            ]
        )

        st.divider()

        st.markdown("### 📚 Informações")
        st.info("""
            **Sistema de Impressão 3D**

            • Versão: 1.0.0
            • Status: ✅ Online
            • Formatos: STL, OBJ, PLY, 3MF
        """)

    # Páginas
    if pagina == "🏠 Início":
        pagina_inicial()
    elif pagina == "⚙️ Engrenagens":
        pagina_engrenagens()
    elif pagina == "✍️ Texto 3D":
        pagina_texto()
    elif pagina == "🖼️ Fotos":
        pagina_fotos()
    elif pagina == "🛠️ Malhas":
        pagina_malhas()


if __name__ == "__main__":
    main()
