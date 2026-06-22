import streamlit as st
import pandas as pd

# CONFIGURACIÓN DE PÁGINA
st.set_page_config(
    page_title="Dashboard de Gestión de Centrales",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CARGA ULTRA RÁPIDA DE VERDAD (Usando Parquet y Cache)
@st.cache_data(ttl=3600)
def load_data_parquet(file_path):
    # Pandas lee Parquet a la velocidad del rayo
    df = pd.read_parquet(file_path)
    
    # Seleccionamos solo las columnas requeridas directamente en memoria
    columns_to_use = [
        'RIF', 'CLIENTE', 'CENTRAL', 'NOMBRE CENTRAL', 
        'ESTADO', 'REGION', 'TELEFONO', 'DIRECCION', 'PUERTO', 'SERVICIO_2', 'CENTRAL_2', 'DEUDA'
    ]
    df = df[columns_to_use]
    
    # Limpieza de deudas si vienen como texto en el origen
    if 'DEUDA' in df.columns:
        df['DEUDA'] = df['DEUDA'].astype(str).str.replace(',', '.')
        df['DEUDA'] = pd.to_numeric(df['DEUDA'], errors='coerce').fillna(0.0)
        
    return df

# Cargar los datos desde el archivo binario Parquet
try:
    df = load_data_parquet("modelo.parquet")
except FileNotFoundError:
    st.error("⚠️ No se encontró el archivo 'modelo.parquet'. Recuerda ejecutar primero el script de conversión.")
    st.stop()

# --- INTERFAZ DEL DASHBOARD ---
st.title("📊 Dashboard Ejecutivo ")
st.markdown("Análisis instantáneo de centrales y descarga personalizada.")
st.markdown("---")

# --- BARRA LATERAL (FILTROS) ---
st.sidebar.header("🎯 Filtros del Negocio")

rif_options = sorted(df['RIF'].dropna().unique())
selected_rif = st.sidebar.multiselect("Filtrar por RIF:", options=rif_options)

central_options = sorted(df['CENTRAL'].dropna().unique())
selected_central = st.sidebar.multiselect("Filtrar por Código de Central:", options=central_options)

nombre_options = sorted(df['NOMBRE CENTRAL'].dropna().unique())
selected_nombre_central = st.sidebar.multiselect("Filtrar por Nombre de Central:", options=nombre_options)

central2_options = sorted(df['CENTRAL_2'].dropna().unique())
selected_central2 = st.sidebar.multiselect("Filtrar por cable de Central:", options=central2_options)


# Aplicar segmentación
df_filtered = df
if selected_rif:
    df_filtered = df_filtered[df_filtered['RIF'].isin(selected_rif)]
if selected_central:
    df_filtered = df_filtered[df_filtered['CENTRAL'].isin(selected_central)]
if selected_nombre_central:
    df_filtered = df_filtered[df_filtered['NOMBRE CENTRAL'].isin(selected_nombre_central)]

if selected_central2:
    df_filtered = df_filtered[df_filtered['CENTRAL_2'].isin(selected_central2)]

# --- SECCIÓN 1: INDICADORES CLAVE (KPIs) ---
st.subheader("📌 Métricas Principales")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(label="👤 Clientes Únicos", value=f"{df_filtered['CLIENTE'].nunique():,}")
with kpi2:
    st.metric(label="🏢 Centrales Operativas", value=f"{df_filtered['CENTRAL'].nunique():,}")
with kpi3:
    st.metric(label="🔌 Servicios Totales", value=f"{len(df_filtered):,}")
with kpi4:
    st.metric(label="💰 Deuda Consolidada", value=f"${df_filtered['DEUDA'].sum():,.2f}")

st.markdown("---")

# --- SECCIÓN 2: VISTA DE TABLA Y EXPORTACIÓN ---
st.subheader("📋 Información Segmentada")
st.dataframe(df_filtered, use_container_width=True)

st.subheader("📥 Zona de Descarga")

@st.cache_data
def convert_df_to_csv(dataframe_input):
    return dataframe_input.to_csv(index=False, sep=';').encode('utf-8')

csv_bytes = convert_df_to_csv(df_filtered)

st.download_button(
    label="⚡ Descargar Información Seleccionada (CSV)",
    data=csv_bytes,
    file_name='reporte_centrales_filtrado.csv',
    mime='text/csv',
)