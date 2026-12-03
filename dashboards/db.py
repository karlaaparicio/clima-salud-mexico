"""Carga de datos para los dashboards desde los CSV de data/processed (sin MySQL)."""
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATOS = Path(__file__).resolve().parent.parent / "data" / "processed"
VARIABLES_CLIMA = ["temp_max_prom", "precipitacion_total", "humedad_prom", "dias_calor_extremo"]


def _clave(nombre) -> str:
    """Nombre de estado sin acentos ni mayúsculas, para cruzar clima y dengue."""
    texto = unicodedata.normalize("NFKD", str(nombre))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())


@st.cache_data(show_spinner=False)
def _dengue() -> pd.DataFrame:
    df = pd.read_csv(DATOS / "dengue_estado_mes_2023.csv")
    df["clave"] = df["estado"].map(_clave)
    return df


@st.cache_data(show_spinner=False)
def _clima() -> pd.DataFrame:
    df = pd.read_csv(DATOS / "clima_ciudad_mes.csv")
    df["clave"] = df["estado"].map(_clave)
    return df


def consultar(sql: str) -> pd.DataFrame:
    """Ya no se usa MySQL: los dashboards leen los CSV."""
    st.error("Este dashboard lee los CSV de data/processed y ya no consulta MySQL.")
    st.stop()


def _numericas(df: pd.DataFrame, columnas) -> pd.DataFrame:
    for col in columnas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def clima_dengue() -> pd.DataFrame:
    """Estado-mes con clima promedio (de sus ciudades) y casos de dengue."""
    d = _dengue()
    c = _clima()
    prom = c.groupby(["clave", "anio", "mes"], as_index=False)[VARIABLES_CLIMA].mean()
    df = d.merge(prom, on=["clave", "anio", "mes"], how="inner")
    df = df[["id_estado", "estado", "anio", "mes"] + VARIABLES_CLIMA
            + ["casos_confirmados", "defunciones"]]
    df = df.sort_values(["estado", "anio", "mes"]).reset_index(drop=True)
    return _numericas(df, df.columns.drop("estado"))


def casos_estado_mes() -> pd.DataFrame:
    """Casos de dengue por estado y mes de los 32 estados, sin cruzar con el clima.

    tiene_clima indica si el estado tiene al menos una ciudad con datos de clima.
    """
    d = _dengue().copy()
    d["tiene_clima"] = d["clave"].isin(set(_clima()["clave"]))
    d = d[["id_estado", "estado", "anio", "mes", "casos_confirmados",
           "defunciones", "tiene_clima"]]
    d = _numericas(d, d.columns.drop("estado"))
    d["tiene_clima"] = d["tiene_clima"].astype(bool)
    return d


def clima_ciudades() -> pd.DataFrame:
    """Clima mensual por ciudad (todos los años) con su estado."""
    df = _clima().copy()
    df["id_ciudad"] = pd.factorize(df["ciudad"] + "|" + df["estado"])[0] + 1
    columnas = ["id_ciudad", "ciudad", "estado", "anio", "mes"] + VARIABLES_CLIMA
    df = df[columnas]
    return _numericas(df, ["anio", "mes"] + VARIABLES_CLIMA)


def correlacion_con_rezago(df: pd.DataFrame, variable: str, rezagos=range(0, 4)) -> pd.DataFrame:
    """Correlación entre `variable` (con rezago de k meses) y los casos de dengue.

    Se resta el promedio de cada estado para comparar cómo cambian los casos y la
    variable dentro del mismo estado, y no las diferencias entre estados.
    """
    filas = []
    for k in rezagos:
        xs, ys = [], []
        for _, g in df.sort_values(["anio", "mes"]).groupby("estado"):
            x = g[variable].shift(k)
            y = g["casos_confirmados"]
            m = x.notna() & y.notna()
            if m.sum() < 3:
                continue
            xs.append(x[m] - x[m].mean())
            ys.append(y[m] - y[m].mean())
        if not xs:
            filas.append((k, np.nan, 0))
            continue
        x, y = pd.concat(xs), pd.concat(ys)
        den = np.sqrt((x ** 2).sum() * (y ** 2).sum())
        r = float((x * y).sum() / den) if den > 0 else np.nan
        filas.append((k, r, len(x)))
    return pd.DataFrame(filas, columns=["rezago", "r", "n"])
