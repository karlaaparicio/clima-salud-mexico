import streamlit as st

import db
import estilo as e
import graficas as g

st.set_page_config(page_title="Calor extremo 2020-2024", layout="wide")
st.title("Calor extremo por ciudad, 2020-2024")
st.caption("¿Qué ciudades acumulan más días de calor extremo y cómo cambia la "
           "temperatura de un año a otro?")

df = db.clima_ciudades()
anios_todos = sorted(df["anio"].dropna().astype(int).unique())
# El color de cada año es fijo, para que no cambie al filtrar
colores = {a: e.ORDINAL_ANIOS[i % len(e.ORDINAL_ANIOS)] for i, a in enumerate(anios_todos)}

c1, c2 = st.columns([3, 2])
ciudades_todas = sorted(df["ciudad"].unique())
ciudades = c1.multiselect("Ciudades", ciudades_todas, default=ciudades_todas)
if len(anios_todos) > 1:
    a_ini, a_fin = c2.slider("Años", anios_todos[0], anios_todos[-1],
                             (anios_todos[0], anios_todos[-1]))
else:
    a_ini = a_fin = anios_todos[0]
f = df[df["ciudad"].isin(ciudades) & df["anio"].between(a_ini, a_fin)]
if f.empty:
    st.warning("No hay datos con los filtros elegidos.")
    st.stop()

por_ciudad = f.groupby("ciudad", as_index=False).agg(
    dias_calor=("dias_calor_extremo", "sum"), temp_max=("temp_max_prom", "mean"))
por_anio = f.groupby("anio")["dias_calor_extremo"].sum()
k1, k2, k3 = st.columns(3)
k1.metric("Ciudad con más días de calor extremo",
          por_ciudad.sort_values("dias_calor", ascending=False).iloc[0]["ciudad"])
k2.metric("Año con más días de calor extremo", f"{int(por_anio.idxmax())}",
          help="Suma de los días de calor extremo de las ciudades seleccionadas.")
k3.metric("Temp. máx. promedio", f"{f['temp_max_prom'].mean():.1f} °C")

izq, der = st.columns(2)
with izq:
    st.subheader("Días de calor extremo por ciudad y año")
    orden = por_ciudad.sort_values("dias_calor", ascending=False)["ciudad"].tolist()
    st.plotly_chart(g.mapa_calor(f, "anio", "ciudad", "dias_calor_extremo", "Días",
                                 orden_y=orden, alto=max(300, 34 * len(orden) + 80)),
                    width="stretch")
with der:
    st.subheader("Días de calor extremo acumulados")
    st.plotly_chart(g.barras_horizontales(por_ciudad, "dias_calor", "ciudad",
                                          "Días de calor extremo"), width="stretch")

st.subheader("Temperatura máxima a lo largo del año")
ciudad = st.selectbox("Ciudad", sorted(f["ciudad"].unique()))
st.plotly_chart(g.ciclo_anual(f[f["ciudad"] == ciudad], colores), width="stretch")

with st.expander("Ver tabla de datos"):
    st.dataframe(f.sort_values(["ciudad", "anio", "mes"]), hide_index=True, width="stretch")
