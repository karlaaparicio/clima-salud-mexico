"""Conexión a MySQL y carga de datos para los dashboards.

La conexión se configura con variables de entorno (nunca en el código):
    MYSQL_HOST (localhost)  MYSQL_PORT (3306)  MYSQL_USER (root)
    MYSQL_PASSWORD          MYSQL_DATABASE (clima_salud_mexico)
"""
import os

import numpy as np
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


@st.cache_resource
def _motor():
    url = os.getenv("DB_URL")  # opcional: URL completa (útil para pruebas)
    if not url:
        url = URL.create(
            "mysql+mysqlconnector",
            username=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            database=os.getenv("MYSQL_DATABASE", "clima_salud_mexico"),
        )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=600, show_spinner="Consultando la base de datos...")
def consultar(sql: str) -> pd.DataFrame:
    try:
        with _motor().connect() as conexion:
            return pd.read_sql(text(sql), conexion)
    except Exception as error:  # mensaje claro en vez de un traceback largo
        st.error(
            "No se pudo consultar la base de datos. Revisa que MySQL esté "
            "encendido y que MYSQL_USER, MYSQL_PASSWORD y MYSQL_DATABASE estén "
            f"definidos.\n\nDetalle: {type(error).__name__}"
        )
        st.stop()


def _numericas(df: pd.DataFrame, columnas) -> pd.DataFrame:
    for col in columnas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def clima_dengue() -> pd.DataFrame:
    """Vista estado-mes con clima promedio y casos de dengue."""
    df = consultar(
        "SELECT id_estado, estado, anio, mes, temp_max_prom, precipitacion_total, "
        "humedad_prom, dias_calor_extremo, casos_confirmados, defunciones "
        "FROM vista_clima_salud"
    )
    return _numericas(df, df.columns.drop("estado"))


def casos_estado_mes() -> pd.DataFrame:
    """Casos de dengue por estado y mes de los 32 estados, sin cruzar con el clima.

    tiene_clima indica si el estado tiene al menos una ciudad con datos de clima.
    """
    df = consultar(
        "SELECT e.id_estado, e.nombre AS estado, cs.anio, cs.mes, "
        "cs.casos_confirmados, cs.defunciones, "
        "EXISTS (SELECT 1 FROM ciudad c WHERE c.id_estado = e.id_estado) AS tiene_clima "
        "FROM casos_salud cs JOIN estado e ON e.id_estado = cs.id_estado"
    )
    df = _numericas(df, df.columns.drop("estado"))
    df["tiene_clima"] = df["tiene_clima"].astype(bool)
    return df


def clima_ciudades() -> pd.DataFrame:
    """Clima mensual por ciudad (todos los años) con su estado."""
    clima = consultar("SELECT * FROM clima_mensual")
    ciudad = consultar("SELECT * FROM ciudad")
    estado = consultar("SELECT * FROM estado")

    # El nombre de la ciudad puede llamarse distinto según el esquema
    candidatos = ["nombre", "ciudad", "nombre_ciudad", "name"]
    col_ciudad = next((c for c in candidatos if c in ciudad.columns), None)
    if col_ciudad is None:
        texto = [c for c in ciudad.columns if ciudad[c].dtype == object]
        col_ciudad = texto[0]
    ciudad = ciudad.rename(columns={col_ciudad: "ciudad"})[["id_ciudad", "ciudad", "id_estado"]]
    estado = estado.rename(columns={"nombre": "estado"})[["id_estado", "estado"]]

    df = clima.merge(ciudad, on="id_ciudad").merge(estado, on="id_estado")
    return _numericas(df, ["anio", "mes", "temp_max_prom", "precipitacion_total",
                           "humedad_prom", "dias_calor_extremo"])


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
