import numpy as np
import streamlit as st

import db
import graficas as g

st.set_page_config(page_title="Clima y dengue 2023", layout="wide")
st.title("Clima y dengue en 2023")
st.caption("¿Qué estados y meses concentran más casos de dengue y cómo se relacionan "
           "con la temperatura, la humedad y la lluvia?")

nacional = db.casos_estado_mes()
df = db.clima_dengue()

mes_ini, mes_fin = st.slider("Meses", 1, 12, (1, 12))
nac = nacional[nacional["mes"].between(mes_ini, mes_fin)]

# ---------- 1. Todo el país (32 estados) ----------
st.subheader("Todo el país: 32 estados")
total = nac["casos_confirmados"].sum()
con_clima = nac.loc[nac["tiene_clima"], "casos_confirmados"].sum()
k1, k2, k3 = st.columns(3)
k1.metric("Casos confirmados", f"{total:,.0f}")
k2.metric("Defunciones", f"{nac['defunciones'].sum():,.0f}",
          help="Casos confirmados registrados como fallecidos en el archivo de la DGE. "
               "No es lo mismo que las muertes por dengue confirmadas por dictamen.")
k3.metric("Casos en estados con datos de clima",
          f"{con_clima / total:.0%}" if total else "—",
          help="Estados con al menos una ciudad en los datos de Open-Meteo.")

izq, der = st.columns(2)
por_estado = nac.groupby(["estado", "tiene_clima"], as_index=False)["casos_confirmados"].sum()
orden = por_estado.sort_values("casos_confirmados", ascending=False)["estado"].tolist()
alto = max(300, 24 * len(orden) + 110)
with izq:
    st.markdown("**Casos por estado**")
    st.plotly_chart(g.barras_resaltadas(por_estado, "casos_confirmados", "estado", "tiene_clima",
                                        "Con datos de clima", "Sin datos de clima",
                                        "Casos confirmados"), width="stretch")
with der:
    st.markdown("**Casos por estado y mes**")
    st.plotly_chart(g.mapa_calor(nac, "mes", "estado", "casos_confirmados", "Casos",
                                 x_es_mes=True, orden_y=orden, alto=alto), width="stretch")
st.caption("Diciembre está incompleto: el archivo de la DGE tiene corte al 27 de diciembre "
           "de 2023 y los casos se registran con retraso.")

# ---------- 2. Cruce con el clima (estados con ciudad medida) ----------
st.divider()
st.subheader(f"Cruce con el clima: {df['estado'].nunique()} estados con datos de clima")
todos = sorted(df["estado"].unique())
estados = st.multiselect("Estados", todos, default=todos)
f = df[df["estado"].isin(estados) & df["mes"].between(mes_ini, mes_fin)]
if f.empty:
    st.warning("No hay datos con los filtros elegidos.")
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("Casos confirmados", f"{f['casos_confirmados'].sum():,.0f}")
k2.metric("Temp. máx. promedio", f"{f['temp_max_prom'].mean():.1f} °C")
k3.metric("Lluvia promedio mensual", f"{f['precipitacion_total'].mean():.0f} mm")

st.markdown("**¿Más calor, humedad o lluvia, más casos?**")
opciones = {"Temperatura máxima promedio (°C)": "temp_max_prom",
            "Humedad promedio (%)": "humedad_prom",
            "Precipitación total (mm)": "precipitacion_total"}
nombre = st.radio("Variable climática", list(opciones), horizontal=True)
var = opciones[nombre]
st.plotly_chart(g.dispersion(f, var, nombre), width="stretch")

d = f.dropna(subset=[var, "casos_confirmados"])
if len(d) >= 3 and d[var].nunique() > 1 and d["casos_confirmados"].nunique() > 1:
    r = float(np.corrcoef(d[var], d["casos_confirmados"])[0, 1])
    en_texto = nombre[0].lower() + nombre[1:]
    st.caption(f"Correlación de Pearson entre {en_texto} y casos: **r = {r:.2f}** "
               f"({len(d)} combinaciones estado-mes). Una correlación no prueba que una "
               "variable cause la otra, y los datos de dengue cubren solo 2023.")

with st.expander("Ver tabla de datos"):
    st.dataframe(f.sort_values(["estado", "anio", "mes"]), hide_index=True, width="stretch")
