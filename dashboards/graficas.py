"""Funciones que construyen las figuras de Plotly (sin lógica de Streamlit)."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import estilo as e


def barras_horizontales(df, valor, categoria, titulo_x, formato=",.0f"):
    """Barras horizontales ordenadas de mayor a menor (una sola serie)."""
    d = df.sort_values(valor, ascending=True)
    fig = go.Figure(go.Bar(
        x=d[valor], y=d[categoria], orientation="h", marker_color=e.AZUL,
        text=d[valor], texttemplate="%{x:" + formato + "}", textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>" + titulo_x + ": %{x:" + formato + "}<extra></extra>",
    ))
    fig.update_xaxes(title=titulo_x, range=_rango_con_espacio(d[valor]))
    fig.update_yaxes(title=None)
    return e.aplicar(fig, alto=max(300, 34 * len(d) + 80))


def _rango_con_espacio(valores):
    """Eje desde 0 con 18 % extra a la derecha para que no se corten las etiquetas."""
    maximo = float(valores.max()) if len(valores) else 0
    return [0, maximo * 1.18 if maximo > 0 else 1]


def barras_resaltadas(df, valor, categoria, resaltar, nombre_si, nombre_no, titulo_x):
    """Barras horizontales: en azul las filas con resaltar=True, en gris el resto."""
    d = df.sort_values(valor, ascending=True)
    fig = go.Figure()
    for es_resaltado, nombre, color in ((True, nombre_si, e.AZUL), (False, nombre_no, e.GRIS_CONTEXTO)):
        parte = d[d[resaltar] == es_resaltado]
        fig.add_trace(go.Bar(
            x=parte[valor], y=parte[categoria], orientation="h", name=nombre,
            marker_color=color, text=parte[valor], texttemplate="%{x:,.0f}",
            textposition="outside", cliponaxis=False, textfont=dict(color=e.TINTA),
            hovertemplate="%{y}<br>" + titulo_x + ": %{x:,.0f}<extra>" + nombre + "</extra>",
        ))
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title=titulo_x, range=_rango_con_espacio(d[valor]))
    fig.update_yaxes(title=None, categoryorder="array", categoryarray=d[categoria].tolist())
    return e.aplicar(fig, alto=max(300, 24 * len(d) + 110), leyenda=True)


def mapa_calor(df, x, y, z, titulo_z, x_es_mes=False, orden_y=None, alto=380):
    """Mapa de calor con una rampa secuencial de un solo tono."""
    tabla = df.pivot_table(index=y, columns=x, values=z, aggfunc="sum")
    if orden_y is not None:
        tabla = tabla.reindex(orden_y)
    xs = [e.MESES[int(m) - 1] for m in tabla.columns] if x_es_mes else list(tabla.columns)
    fig = go.Figure(go.Heatmap(
        z=tabla.values, x=xs, y=tabla.index, colorscale=e.SECUENCIAL,
        xgap=2, ygap=2, colorbar=dict(title=titulo_z, thickness=12),
        hovertemplate="%{y} · %{x}<br>" + titulo_z + ": %{z:,.0f}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", title=None)
    fig.update_xaxes(title=None, type="category")
    return e.aplicar(fig, alto=alto)


def dispersion(df, x, titulo_x):
    """Casos contra una variable climática, con recta de tendencia."""
    d = df.dropna(subset=[x, "casos_confirmados"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=d[x], y=d["casos_confirmados"], mode="markers", name="Estado-mes",
        marker=dict(color=e.AZUL, size=9, line=dict(color="white", width=1.5), opacity=0.85),
        customdata=np.c_[d["estado"], d["mes"]],
        hovertemplate="%{customdata[0]} (mes %{customdata[1]})<br>" + titulo_x +
                      ": %{x:.1f}<br>Casos: %{y:,.0f}<extra></extra>",
    ))
    if len(d) >= 3 and d[x].nunique() > 1:
        m, b = np.polyfit(d[x], d["casos_confirmados"], 1)
        xs = np.array([d[x].min(), d[x].max()])
        fig.add_trace(go.Scatter(x=xs, y=m * xs + b, mode="lines", name="Tendencia lineal",
                                 line=dict(color=e.TINTA, width=2, dash="dash"),
                                 hoverinfo="skip"))
    fig.update_xaxes(title=titulo_x)
    fig.update_yaxes(title="Casos confirmados")
    return e.aplicar(fig, leyenda=True)


def correlaciones_rezago(corr, titulo_variable):
    """Una barra por rezago (0, 1, 2, 3 meses) con el valor de r."""
    etiquetas = [f"{k} mes" + ("" if k == 1 else "es") for k in corr["rezago"]]
    fig = go.Figure(go.Bar(
        x=etiquetas, y=corr["r"], marker_color=e.AZUL, width=0.45,
        text=corr["r"], texttemplate="%{y:.2f}", textposition="outside", cliponaxis=False,
        hovertemplate="Rezago: %{x}<br>Correlación: %{y:.2f}<extra></extra>",
    ))
    fig.add_hline(y=0, line_color=e.GRIS_TEXTO, line_width=1)
    fig.update_xaxes(title=f"Meses de desfase de {titulo_variable} respecto a los casos")
    fig.update_yaxes(title="Correlación (r)", range=[-1, 1])
    return e.aplicar(fig, alto=340)


def casos_y_lluvia(d, estado):
    """Dos paneles con el mismo eje de meses (nunca dos ejes Y en un panel)."""
    d = d.sort_values(["anio", "mes"])
    etiqueta = [f"{e.MESES[int(m) - 1]} {int(a)}" for a, m in zip(d["anio"], d["mes"])]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                        row_heights=[0.5, 0.5])
    fig.add_trace(go.Bar(x=etiqueta, y=d["casos_confirmados"], name="Casos confirmados",
                         marker_color=e.AZUL,
                         hovertemplate="%{x}<br>Casos: %{y:,.0f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Scatter(x=etiqueta, y=d["precipitacion_total"], name="Precipitación (mm)",
                             mode="lines+markers", line=dict(color=e.NARANJA, width=2),
                             marker=dict(size=8, line=dict(color="white", width=1.5)),
                             hovertemplate="%{x}<br>Precipitación: %{y:.1f} mm<extra></extra>"),
                  row=2, col=1)
    fig.update_yaxes(title="Casos", row=1, col=1)
    fig.update_yaxes(title="Lluvia (mm)", row=2, col=1)
    return e.aplicar(fig, alto=460, leyenda=True)


def ciclo_anual(d, colores_por_anio):
    """Temperatura máxima promedio por mes, una línea por año (rampa ordinal)."""
    fig = go.Figure()
    for anio, g in d.groupby("anio"):
        g = g.sort_values("mes")
        fig.add_trace(go.Scatter(
            x=[e.MESES[int(m) - 1] for m in g["mes"]], y=g["temp_max_prom"], mode="lines+markers",
            name=str(int(anio)), line=dict(color=colores_por_anio[anio], width=2),
            marker=dict(size=8, line=dict(color="white", width=1.5)),
            hovertemplate="%{x} " + str(int(anio)) + "<br>Temp. máx.: %{y:.1f} °C<extra></extra>",
        ))
    fig.update_yaxes(title="Temperatura máxima promedio (°C)")
    fig.update_xaxes(title=None)
    return e.aplicar(fig, leyenda=True)
