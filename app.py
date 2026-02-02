import streamlit as st
import pandas as pd
import plotly.express as px
import os

# --- Configuração da Página ---
st.set_page_config(
    page_title="Gestão de Projeto - Mapa Síntese",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Carregamento de Dados ---
DATA_FILE = "project_data.json"
EXCEL_FILE = "26082025_Mapa Sintese - Projecto (Alterações).xlsx"

@st.cache_data
def load_data():
    if os.path.exists(DATA_FILE):
        df = pd.read_json(DATA_FILE, orient='records')
    elif os.path.exists(EXCEL_FILE):
        # Fallback se o JSON não existir (lê do Excel original, header na linha 7)
        df = pd.read_excel(EXCEL_FILE, header=7, engine='openpyxl')
        df = df.dropna(how='all', axis=1).dropna(how='all', axis=0)
    else:
        st.error("Ficheiro de dados não encontrado!")
        return pd.DataFrame()
    return df

df = load_data()

# --- Sidebar e Filtros ---
st.sidebar.header("🔍 Filtros")

# Filtro: Edifício
edificios = ["Todos"] + sorted(df['Edificio'].dropna().unique().tolist())
filtro_edificio = st.sidebar.selectbox("Edifício", edificios)

# Filtro: Especialidade
especialidades = ["Todas"] + sorted(df['Especialidade'].dropna().unique().tolist())
filtro_especialidade = st.sidebar.selectbox("Especialidade", especialidades)

# Filtro: Status
status_list = ["Todos"] + sorted(df['Status'].astype(str).dropna().unique().tolist())
filtro_status = st.sidebar.selectbox("Status", status_list)

# --- Aplicação de Filtros ---
df_filtered = df.copy()

if filtro_edificio != "Todos":
    df_filtered = df_filtered[df_filtered['Edificio'] == filtro_edificio]

if filtro_especialidade != "Todas":
    df_filtered = df_filtered[df_filtered['Especialidade'] == filtro_especialidade]

if filtro_status != "Todos":
    df_filtered = df_filtered[df_filtered['Status'].astype(str) == filtro_status]

# --- Dashboard Principal ---
st.title("🏗️ Dashboard de Síntese de Projeto")
st.markdown("---")

# Métricas (KPIs)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Itens", len(df_filtered))
col2.metric("Prioridade Alta (1)", len(df_filtered[df_filtered['Prioridade \n(1, 2, 3)'] == 1]))
col3.metric("Pendentes", len(df_filtered[df_filtered['Status'] == 'pendente']))
# Verificando se existe coluna de resolvido ou similar para métrica de sucesso (assumindo 'Concluído' ou not pendente)
resolvidos = len(df_filtered) - len(df_filtered[df_filtered['Status'] == 'pendente'])
col4.metric("Outros/Resolvidos", resolvidos)

# --- Gráficos ---
col_chart_1, col_chart_2 = st.columns(2)

with col_chart_1:
    st.subheader("Itens por Edifício")
    if 'Edificio' in df_filtered.columns:
        fig_edificio = px.bar(df_filtered['Edificio'].value_counts().reset_index(), x='Edificio', y='count', labels={'count': 'Quantidade', 'Edificio': 'Edifício'})
        st.plotly_chart(fig_edificio, use_container_width=True)

with col_chart_2:
    st.subheader("Distribuição por Especialidade")
    if 'Especialidade' in df_filtered.columns:
        fig_esp = px.pie(df_filtered, names='Especialidade', hole=0.4)
        st.plotly_chart(fig_esp, use_container_width=True)

# --- Tabela de Dados ---
st.markdown("---")
st.subheader("📝 Detalhe e Edição")
st.info("Pode editar as células abaixo. As alterações são temporárias nesta sessão.")

# Editor de dados
edited_df = st.data_editor(df_filtered, use_container_width=True, num_rows="dynamic")

# Botão Salvar
if st.button("💾 Salvar Alterações"):
    try:
        # Atualiza o dataframe original com as linhas editadas (usando o índice para corresponder)
        df.update(edited_df)
        
        # Guarda o dataframe completo (todas as linhas, não só as filtradas)
        df.to_json(DATA_FILE, orient='records', force_ascii=False, indent=2)
        
        # Limpa a cache para recarregar os dados atualizados
        st.cache_data.clear()
        
        st.toast("Alterações guardadas com sucesso!", icon="✅")
        # Pequeno delay para exibir o toast antes de recarregar
        import time
        time.sleep(1)
        st.rerun()
    except Exception as e:
        st.error(f"Erro ao salvar: {e}")
