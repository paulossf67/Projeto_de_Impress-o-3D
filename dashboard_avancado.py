"""
Dashboard Avançado com Streamlit

Histórico completo, estatísticas e visualizações de impressões.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from banco_dados import BancoDados
from gerenciador_presets import GerenciadorPresets


# Configuração
st.set_page_config(
    page_title="Dashboard 3D",
    page_icon="🖨️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main { padding: 0rem 1rem; }
    .metric-box { background-color: #f0f2f6; padding: 20px; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def obter_db():
    """Obtém instância do BD."""
    return BancoDados()


@st.cache_resource
def obter_presets():
    """Obtém gerenciador de presets."""
    db = obter_db()
    return GerenciadorPresets(db)


def pagina_inicio():
    """Página inicial com dashboard principal."""
    st.title("🖨️ Dashboard de Impressão 3D")

    db = obter_db()
    stats = db.obter_estatisticas()

    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total de Modelos", stats["total_modelos"], "STL/OBJ/PLY")

    with col2:
        st.metric("Total de Impressões", stats["total_impressoes"], "registradas")

    with col3:
        taxa_sucesso = (
            (stats["impressoes_concluidas"] / stats["total_impressoes"] * 100)
            if stats["total_impressoes"] > 0
            else 0
        )
        st.metric("Taxa de Sucesso", f"{taxa_sucesso:.1f}%", "concluídas")

    with col4:
        st.metric(
            "Tempo Total",
            f"{stats['tempo_impressao_total_horas']:.1f}h",
            "impressões"
        )

    # Gráficos
    col1, col2 = st.columns(2)

    with col1:
        # Modelos por tipo
        modelos = db.listar_modelos()
        df_modelos = pd.DataFrame(modelos)

        if not df_modelos.empty:
            tipo_counts = df_modelos["tipo"].value_counts()
            fig = px.pie(
                values=tipo_counts.values,
                names=tipo_counts.index,
                title="Modelos por Tipo",
                hole=0.3
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhum modelo gerado ainda")

    with col2:
        # Impressões por status
        impressoes = db.obter_historico_impressoes()
        df_impressoes = pd.DataFrame(impressoes)

        if not df_impressoes.empty:
            status_counts = df_impressoes["status"].value_counts()
            fig = px.bar(
                x=status_counts.index,
                y=status_counts.values,
                title="Impressões por Status",
                labels={"x": "Status", "y": "Quantidade"}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhuma impressão registrada")


def pagina_modelos():
    """Página com histórico de modelos."""
    st.title("📦 Histórico de Modelos")

    db = obter_db()
    modelos = db.listar_modelos()

    if not modelos:
        st.info("Nenhum modelo no histórico")
        return

    df = pd.DataFrame(modelos)

    # Filtros
    col1, col2, col3 = st.columns(3)

    with col1:
        tipos = ["Todos"] + df["tipo"].unique().tolist()
        tipo_selecionado = st.selectbox("Filtrar por tipo:", tipos)

    with col2:
        limite = st.slider("Mostrar últimos:", 5, 100, 20)

    with col3:
        if st.button("Atualizar"):
            st.rerun()

    # Aplicar filtro
    if tipo_selecionado != "Todos":
        df = df[df["tipo"] == tipo_selecionado]

    df = df.head(limite)

    # Tabela
    df_exibir = df[[
        "id", "tipo", "nome", "tamanho_mb", "data_criacao"
    ]].copy()

    df_exibir["tamanho_mb"] = df_exibir["tamanho_mb"].apply(lambda x: f"{x:.2f} MB")
    df_exibir = df_exibir.rename(columns={
        "id": "ID",
        "tipo": "Tipo",
        "nome": "Nome",
        "tamanho_mb": "Tamanho",
        "data_criacao": "Data"
    })

    st.dataframe(df_exibir, use_container_width=True)

    # Detalhes
    if st.checkbox("Mostrar detalhes"):
        modelo_id = st.selectbox("Selecionar modelo:", df["id"].tolist())
        modelo = db.obter_modelo(modelo_id)

        if modelo:
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Informações Básicas:**")
                st.write(f"ID: {modelo['id']}")
                st.write(f"Tipo: {modelo['tipo']}")
                st.write(f"Nome: {modelo['nome']}")
                st.write(f"Tamanho: {modelo['tamanho_mb']:.2f} MB")

            with col2:
                st.write("**Parâmetros:**")
                if modelo["parametros"]:
                    params = eval(modelo["parametros"])
                    for chave, valor in params.items():
                        st.write(f"{chave}: {valor}")


def pagina_impressoes():
    """Página com histórico de impressões."""
    st.title("🖨️ Histórico de Impressões")

    db = obter_db()
    impressoes = db.obter_historico_impressoes()

    if not impressoes:
        st.info("Nenhuma impressão no histórico")
        return

    df = pd.DataFrame(impressoes)

    # Filtros
    col1, col2 = st.columns(2)

    with col1:
        status_filter = st.multiselect(
            "Filtrar por status:",
            df["status"].unique().tolist(),
            default=df["status"].unique().tolist()
        )

    with col2:
        limite = st.slider("Mostrar últimas:", 5, 100, 20)

    # Aplicar filtro
    df = df[df["status"].isin(status_filter)].head(limite)

    # Tabela
    df_exibir = df[[
        "id", "modelo_id", "status", "material", "data_inicio", "tempo_horas"
    ]].copy()

    df_exibir = df_exibir.rename(columns={
        "id": "ID",
        "modelo_id": "Modelo ID",
        "status": "Status",
        "material": "Material",
        "data_inicio": "Início",
        "tempo_horas": "Tempo (h)"
    })

    st.dataframe(df_exibir, use_container_width=True)

    # Gráficos
    col1, col2 = st.columns(2)

    with col1:
        # Tempo por material
        if "material" in df.columns and "tempo_horas" in df.columns:
            df_material = df.dropna(subset=["material", "tempo_horas"])
            if not df_material.empty:
                tempo_material = df_material.groupby("material")["tempo_horas"].sum()
                fig = px.bar(
                    x=tempo_material.index,
                    y=tempo_material.values,
                    title="Tempo Total de Impressão por Material",
                    labels={"x": "Material", "y": "Tempo (horas)"}
                )
                st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Timeline de impressões
        if "data_inicio" in df.columns:
            df["data_inicio"] = pd.to_datetime(df["data_inicio"])
            timeline = df.groupby(df["data_inicio"].dt.date).size()
            fig = px.line(
                x=timeline.index,
                y=timeline.values,
                title="Impressões por Data",
                labels={"x": "Data", "y": "Quantidade"}
            )
            st.plotly_chart(fig, use_container_width=True)


def pagina_presets():
    """Página com gerenciador de presets."""
    st.title("⚙️ Gerenciador de Presets")

    presets = obter_presets()

    # Abas
    tab1, tab2, tab3 = st.tabs(["Ver Presets", "Criar Novo", "Importar/Exportar"])

    with tab1:
        st.subheader("Presets Disponíveis")

        tipo = st.selectbox("Tipo:", ["engrenagem", "texto", "etiqueta", "relevo"])
        lista_presets = presets.listar_presets_tipo(tipo)

        for nome, dados in lista_presets.items():
            with st.expander(f"🔧 {nome}"):
                st.write(f"**Descrição:** {dados['descricao']}")
                st.write("**Parâmetros:**")
                st.json(dados['parametros'])

    with tab2:
        st.subheader("Criar Novo Preset")

        nome = st.text_input("Nome do Preset:")
        tipo = st.selectbox("Tipo:", ["engrenagem", "texto", "etiqueta", "relevo"])
        descricao = st.text_area("Descrição:")

        col1, col2 = st.columns(2)

        if tipo == "engrenagem":
            with col1:
                modulo = st.number_input("Módulo:", value=2.0)
                dentes = st.number_input("Dentes:", value=20, step=1)

            with col2:
                angulo = st.number_input("Ângulo de Pressão:", value=20.0)
                profundidade = st.number_input("Profundidade:", value=5.0)

            parametros = {
                "modulo": modulo,
                "num_dentes": int(dentes),
                "angulo_pressao": angulo,
                "profundidade": profundidade
            }

        elif tipo == "texto":
            with col1:
                tamanho = st.number_input("Tamanho:", value=20.0)
                altura = st.number_input("Altura:", value=5.0)

            parametros = {"tamanho": tamanho, "altura": altura}

        elif tipo == "etiqueta":
            with col1:
                largura = st.number_input("Largura:", value=100.0)
                altura_label = st.number_input("Altura:", value=50.0)

            with col2:
                profundidade_label = st.number_input("Profundidade:", value=3.0)

            parametros = {
                "largura": largura,
                "altura": altura_label,
                "profundidade": profundidade_label
            }

        else:  # relevo
            with col1:
                tipo_relevo = st.selectbox("Tipo de Relevo:", ["lithophane", "heightmap"])
                escala = st.number_input("Escala de Altura:", value=10.0)

            with col2:
                resolucao = st.number_input("Resolução:", value=150, step=10)

            parametros = {
                "tipo": tipo_relevo,
                "escala_altura": escala,
                "resolucao": int(resolucao)
            }

        if st.button("Criar Preset"):
            if presets.criar_preset(nome, tipo, parametros, descricao):
                st.success(f"Preset '{nome}' criado com sucesso!")
                st.rerun()
            else:
                st.error("Erro ao criar preset")

    with tab3:
        st.subheader("Importar/Exportar")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Exportar Presets"):
                arquivo = "presets_backup.json"
                if presets.exportar_presets(arquivo):
                    with open(arquivo, "rb") as f:
                        st.download_button(
                            "Download Presets",
                            f.read(),
                            "presets_backup.json"
                        )

        with col2:
            arquivo_upload = st.file_uploader("Importar Presets:", type=["json"])
            if arquivo_upload:
                with open("presets_temp.json", "wb") as f:
                    f.write(arquivo_upload.getbuffer())

                if presets.importar_presets("presets_temp.json"):
                    st.success("Presets importados!")
                    st.rerun()


def pagina_relatorios():
    """Página com relatórios e análises."""
    st.title("📊 Relatórios e Análises")

    db = obter_db()
    stats = db.obter_estatisticas()

    # Resumo
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Modelos Únicos", stats["total_modelos"])

    with col2:
        st.metric("Tipos de Modelos", stats["tipos_modelos"])

    with col3:
        st.metric("Espaço Usado", f"{stats['tamanho_total_mb']:.2f} MB")

    # Análise de materiais
    st.subheader("Análise por Material")

    impressoes = db.obter_historico_impressoes()
    df = pd.DataFrame(impressoes)

    if not df.empty and "material" in df.columns:
        material_counts = df["material"].value_counts()
        fig = px.bar(
            x=material_counts.index,
            y=material_counts.values,
            title="Impressões por Material",
            labels={"x": "Material", "y": "Quantidade"}
        )
        st.plotly_chart(fig, use_container_width=True)

    # Eficiência
    st.subheader("Eficiência de Impressão")

    if not df.empty and "tempo_horas" in df.columns:
        tempo_medio = df[df["tempo_horas"] > 0]["tempo_horas"].mean()
        st.write(f"Tempo médio de impressão: {tempo_medio:.2f} horas")

        if "peso_gramas" in df.columns:
            peso_total = df[df["peso_gramas"] > 0]["peso_gramas"].sum()
            st.write(f"Peso total impresso: {peso_total:.2f} gramas")


# Menu lateral
st.sidebar.title("Menu")

pagina = st.sidebar.radio(
    "Navegação:",
    [
        "Início",
        "Modelos",
        "Impressões",
        "Presets",
        "Relatórios"
    ]
)

# Rodapé
st.sidebar.markdown("---")
st.sidebar.write("Sistema de Impressão 3D v2.0")
st.sidebar.write("Todas as funcionalidades integradas")

# Exibir página selecionada
if pagina == "Início":
    pagina_inicio()
elif pagina == "Modelos":
    pagina_modelos()
elif pagina == "Impressões":
    pagina_impressoes()
elif pagina == "Presets":
    pagina_presets()
elif pagina == "Relatórios":
    pagina_relatorios()
