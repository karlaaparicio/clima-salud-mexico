import streamlit as st

st.set_page_config(page_title="Clima y salud en México", layout="wide")

st.title("Clima y salud en México")
st.write(
    "Proyecto ETL y dashboards sobre la relación entre el clima (temperatura, "
    "humedad y lluvia) y el dengue en México. Los datos vienen de Open-Meteo "
    "(clima) y de los datos abiertos de la Dirección General de Epidemiología "
    "(dengue), y se consultan desde la base de datos MySQL del proyecto."
)
st.subheader("Dashboards")
st.markdown(
    "1. **Clima y dengue 2023**: qué estados y meses concentran más casos (los 32 "
    "estados) y cómo se relacionan con temperatura, humedad y lluvia (los 11 estados "
    "con una ciudad con datos de clima).\n"
    "2. **Lluvia y dengue con desfase**: si la lluvia de un mes anticipa los casos de "
    "los meses siguientes.\n"
    "3. **Calor extremo 2020-2024**: qué ciudades acumulan más días de calor extremo y "
    "cómo cambia la temperatura de un año a otro."
)
st.info("Usa el menú de la izquierda para cambiar de dashboard.")
