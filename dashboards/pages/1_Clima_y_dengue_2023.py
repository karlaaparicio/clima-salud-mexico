import numpy as np
import streamlit as st

import db
import estilo as e
import graficas as g

st.set_page_config(page_title="Clima y dengue 2023", layout="wide")
st.title("Clima y dengue en 2023")
st.caption("¿Qué estados y meses concentran más casos de dengue y cómo se relacionan "
           "con la temperatura, la humedad y la lluvia?")

df = db.clima_dengue()

# Filtros en una sola fila, arriba de las gráficas
c1, c2 = st.columns([3, 2])
todos = sorted(df["estado"].unique())
estados = c1.multiselect("Estados", todos, default=todos)
mes_ini, mes_fin = c2.slider("Meses", 1, 12, (1, 12))
f = df[df["estado"].isin(estados) & df["mes"].between(mes_ini, mes_fin)]
if f.empty:
    st.warning("No hay datos con los filtros elegidos.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Casos confirmados", f"{f['casos_confirmados'].sum():,.0f}")
k2.metric("Defunciones", f"{f['defunciones'].sum():,.0f}")
k3.metric("Temp. máx. promedio", f"{f['temp_max_prom'].mean():.1f} °C")
k4.metric("Lluvia promedio mensual", f"{f['precipitacion_total'].mean():.0f} mm")

izq, der = st.columns(2)
with izq:
    st.subheader("Casos por estado")
    por_estado = f.groupby("estado", as_index=False)["casos_confirmados"].sum()
    st.plotly_chart(g.barras_horizontales(por_estado, "casos_confirmados", "estado",
                                          "Casos confirmados"), width="stretch")
with der:
    st.subheader("Casos por estado y mes")
    orden = por_estado.sort_values("casos_confirmados", ascending=False)["estado"].tolist()
    st.plotly_chart(g.mapa_calor(f, "mes", "estado", "casos_confirmados", "Casos",
                                 x_es_mes=True, orden_y=orden, alto=max(300, 34 * len(orden) + 80)),
                    width="stretch")

st.subheader("¿Más calor, humedad o lluvia, más casos?")
opciones = {"Temperatura máxima promedio (°C)": "temp_max_prom",
            "Humedad promedio (%)": "humedad_prom",
            "Precipitación total (mm)": "precipitacion_total"}
nombre = st.radio("Variable climática", list(opciones), horizontal=True)
var = opciones[nombre]
st.plotly_chart(g.dispersion(f, var, nombre), width="stretch")

d = f.dropna(subset=[var, "casos_confirmados"])
if len(d) >= 3 and d[var].nunique() > 1 and d["casos_confirmados"].nunique() > 1:
    r = float(np.corrcoef(d[var], d["casos_confirmados"])[0, 1])
    st.caption(f"Correlación de Pearson entre {nombre.lower()} y casos: **r = {r:.2f}** "
               f"({len(d)} combinaciones estado-mes). Una correlación no prueba que una "
               "variable cause la otra, y los datos de dengue cubren solo 2023.")

with st.expander("Ver tabla de datos"):
    st.dataframe(f.sort_values(["estado", "anio", "mes"]), hide_index=True, width="stretch")
