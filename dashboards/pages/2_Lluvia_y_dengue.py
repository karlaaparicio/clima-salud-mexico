import streamlit as st

import db
import graficas as g

st.set_page_config(page_title="Lluvia y dengue", layout="wide")
st.title("Lluvia y dengue con desfase")
st.caption("¿La lluvia de un mes anticipa más casos de dengue en los meses siguientes?")

df = db.clima_dengue()

c1, c2 = st.columns([2, 3])
variables = {"Precipitación total": "precipitacion_total",
             "Humedad promedio": "humedad_prom",
             "Temperatura máxima promedio": "temp_max_prom"}
nombre = c1.selectbox("Variable climática", list(variables))
var = variables[nombre]
estado = c2.selectbox("Estado para ver su detalle mensual", sorted(df["estado"].unique()))

st.subheader(f"Correlación entre {nombre.lower()} y casos, según el desfase")
corr = db.correlacion_con_rezago(df, var)
st.plotly_chart(g.correlaciones_rezago(corr, nombre.lower()), width="stretch")
mejor = corr.dropna(subset=["r"]).sort_values("r", ascending=False)
if not mejor.empty:
    fila = mejor.iloc[0]
    k = int(fila["rezago"])
    st.caption(
        f"El desfase con la correlación más alta es de **{k} {'mes' if k == 1 else 'meses'}** "
        f"(r = {fila['r']:.2f}). Se compara cada estado contra su propio promedio, así que "
        "el resultado refleja cómo cambian lluvia y casos a lo largo del año, no las "
        "diferencias entre estados. Con un solo año de dengue es una señal exploratoria."
    )

st.subheader(f"Detalle mensual: {estado}")
st.plotly_chart(g.casos_y_lluvia(df[df["estado"] == estado], estado), width="stretch")

with st.expander("Ver tabla de correlaciones"):
    t = corr.rename(columns={"rezago": "Desfase (meses)", "r": "Correlación (r)", "n": "Observaciones"})
    st.dataframe(t, hide_index=True, width="stretch")
