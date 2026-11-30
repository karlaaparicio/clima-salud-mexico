"""Colores y formato comunes a las tres gráficas (paleta validada, modo claro)."""

AZUL = "#257de0"        # serie 1 (casos de dengue, magnitudes simples)
NARANJA = "#f47230"     # serie 2 (precipitación)
GRIS_CONTEXTO = "#b4b4b4"  # barras de contexto (lo que no se resalta)
TINTA = "#191919"
GRIS_TEXTO = "#666666"
REJILLA = "#efefef"

# Rampa secuencial de un solo tono (claro = poco, oscuro = mucho)
SECUENCIAL = [
    [0.00, "#cce3fd"], [0.20, "#9dc8f7"], [0.40, "#6aabf1"],
    [0.60, "#338ced"], [0.80, "#1b64be"], [1.00, "#0e3d7e"],
]
# Rampa ordinal para los años (claro = más antiguo, oscuro = más reciente)
ORDINAL_ANIOS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96"]

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def aplicar(fig, alto=380, leyenda=False):
    """Estilo recesivo: rejilla tenue, texto en tinta, sin adornos."""
    fig.update_layout(
        height=alto,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color=TINTA, size=13),
        margin=dict(l=10, r=10, t=30, b=10),
        showlegend=leyenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hoverlabel=dict(bgcolor="white", font_size=13),
    )
    # automargin: deja espacio para que no se corten los nombres de los ejes
    fig.update_xaxes(gridcolor=REJILLA, linecolor=REJILLA, zeroline=False, automargin=True,
                     tickfont=dict(color=GRIS_TEXTO), title_font=dict(color=GRIS_TEXTO))
    fig.update_yaxes(gridcolor=REJILLA, linecolor=REJILLA, zeroline=False, automargin=True,
                     tickfont=dict(color=GRIS_TEXTO), title_font=dict(color=GRIS_TEXTO))
    return fig
