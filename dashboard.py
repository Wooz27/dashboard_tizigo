import os
from dotenv import load_dotenv
import streamlit as st
from notion_client import Client
import pandas as pd
import plotly.express as px

#cargar datos del env
load_dotenv()

st.set_page_config(page_title="Dashboard", layout="wide",)
st.title("Manejo de negocios - Datos estratégicos")



NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("DATABASE_ID")

# --- Inicializar cliente Notion ---
notion = Client(auth=NOTION_TOKEN)

# funcion interna de streamlit para cachear datos
@st.cache_data(show_spinner="Cargando datos desde Notion...")
def load_data(database_id):
    db = notion.databases.retrieve(database_id)
    data_source_id = db["data_sources"][0]["id"]
    resp = notion.data_sources.query(data_source_id=data_source_id)
    results = resp["results"]

    filas = []
    for page in results:
        props = page["properties"]

        nombre = (
            props["Nombre"]["title"][0]["text"]["content"]
            if props["Nombre"]["title"] else None
        )

        categoria = (
            props["categoria"]["select"]["name"]
            if props["categoria"]["select"] else None
        )

        hora = (
            props["hora"]["select"]["name"]
            if props["hora"]["select"] else None
        )

        disponible = (
            props["disponible"]["checkbox"]
            if "disponible" in props else None
        )

        filas.append({
            "Nombre": nombre,
            "Categoría": categoria,
            "Hora": hora,
            "Disponible": disponible
        })

    return pd.DataFrame(filas)



# --- Llamar función cacheada ---
df = load_data(DATABASE_ID)



#columnas principales 
col1, col2, col3, col4 = st.columns(4)

with col1:
    disponibles_count = df[df["Disponible"] == True].shape[0]
    st.metric("Negocios disponibles", f"{disponibles_count:,}")

with col2:
    inactivos_count = df[df["Disponible"] == False].shape[0]
    st.metric("Negocios no disponibles", f"{inactivos_count:,}")

with col3:
    total_count = len(df)
    st.metric("Total de negocios", f"{total_count:,}")

with col4:
    negocios_por_categoria = df["Categoría"].nunique()
    st.metric("Categorías únicas", f"{negocios_por_categoria:,}")



#filtros
st.subheader("Filtros")

col_filtro1, col_filtro2, col_filtro3 = st.columns(3)



with col_filtro1:
    disponibles = st.checkbox("Mostrar solo negocios disponibles")
    if disponibles:
        df = df[df["Disponible"] == True]

with col_filtro2:
    horario = st.selectbox(
        "Filtrar por horario de atención",
        options=["Todos"] + sorted(df["Hora"].dropna().unique().tolist())
    )
    if horario != "Todos":
        df = df[df["Hora"] == horario]

with col_filtro3:
    negocios_por_categoria = st.selectbox(
        "Filtrar por Categoria de negocio",
        options= ["Todos"] + sorted(df["Categoría"].dropna().unique().tolist())
    )
    if negocios_por_categoria != "Todos":
        df = df[df["Categoría"] == negocios_por_categoria]

#Grafico de barras 
negocios = df ['Categoría'].value_counts().reset_index()
negocios.columns = ['Categoría', 'Cantidad']

fig = px.bar(negocios, x='Categoría', y='Cantidad', title="Negocios")
fig.update_yaxes(dtick=1) 

st.plotly_chart(fig)



# --- Mostrar resultados ---
st.dataframe(df)
st.write("Total de registros:", len(df))
