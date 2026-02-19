import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import kagglehub
import os
import glob

# Configuración de la página
st.set_page_config(page_title="Simulador Hospitalario Pro", layout="wide")

st.title("🏥 Simulador de Saturación Hospitalaria")

@st.cache_data
def cargar_base_datos():
    path = kagglehub.dataset_download("jaderz/hospital-beds-management")
    archivos = glob.glob(os.path.join(path, '**', '*.csv'), recursive=True)
    df = pd.read_csv(max(archivos, key=os.path.getsize))
    return df.select_dtypes(include=[np.number]).copy()

df_base = cargar_base_datos()

# --- COLUMNAS Y LÍMITES PARA EL PLOT ---
col_pacientes = df_base.columns[0]
col_staff = df_base.columns[1]

# Calculamos límites fijos para que el gráfico no "salte"
max_pax_original = df_base[col_pacientes].max()
max_staff_original = df_base[col_staff].max()

# --- SIDEBAR ---
st.sidebar.header("⚙️ Parámetros de Simulación")
factor_fluencia = st.sidebar.slider("Aumentar Fluencia de Pacientes (%)", 0, 300, 100) / 100
personal_extra = st.sidebar.slider("Contratación de Personal Extra (Unidades)", -50, 200, 0)

# --- PROCESAMIENTO DINÁMICO ---
df_simulado = df_base.copy()
df_simulado[col_pacientes] = df_base[col_pacientes] * factor_fluencia
df_simulado[col_staff] = df_base[col_staff] + personal_extra

media_pax = df_simulado[col_pacientes].mean()
media_staff = df_simulado[col_staff].mean()
ratio = media_pax / (media_staff if media_staff > 0 else 1)

# --- DETERMINAR ESTADO ---
if ratio > 1.5:
    estado, color_hex, mensaje = "ALERTA ROJA: COLAPSO", "#FF4B4B", "Saturación crítica."
elif ratio > 1.0:
    estado, color_hex, mensaje = "AVISO AMARILLO: TENSIÓN", "#FFA500", "Personal al límite."
else:
    estado, color_hex, mensaje = "ESTADO VERDE: ESTABLE", "#28A745", "Operación optimizada."

# --- INTERFAZ ---
st.markdown(f"<h2 style='color:{color_hex};'>{estado}</h2>", unsafe_allow_html=True)
st.info(mensaje)

col1, col2 = st.columns(2)

# Gráfico 1: Pacientes
with col1:
    fig1, ax1 = plt.subplots()
    sns.histplot(df_simulado[col_pacientes], kde=True, color="firebrick", ax=ax1)
    ax1.set_title(f"Distribución de Pacientes")
    # FIJAMOS EL EJE X para ver el desplazamiento
    ax1.set_xlim(0, max_pax_original * 3.2) 
    # Línea de referencia de la media
    ax1.axvline(media_pax, color='black', linestyle='--', label=f'Media: {media_pax:.1f}')
    ax1.legend()
    st.pyplot(fig1)

# Gráfico 2: Staff
with col2:
    fig2, ax2 = plt.subplots()
    sns.histplot(df_simulado[col_staff], kde=True, color="royalblue", ax=ax2)
    ax2.set_title(f"Disponibilidad de Staff")
    # FIJAMOS EL EJE X
    ax2.set_xlim(df_base[col_staff].min() - 60, max_staff_original + 210)
    # Línea de referencia de la media
    ax2.axvline(media_staff, color='black', linestyle='--', label=f'Media: {media_staff:.1f}')
    ax2.legend()
    st.pyplot(fig2)

st.metric("Ratio de Carga (Pacientes/Staff)", f"{ratio:.2f}", 
          delta=f"{ratio-1:.2f}", delta_color="inverse")