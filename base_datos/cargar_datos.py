import getpass
from pathlib import Path

import mysql.connector
import pandas as pd

CSV_CLIMA = Path("data/processed/clima_ciudad_mes.csv")
CSV_SALUD = Path("data/processed/dengue_estado_mes_2023.csv")


def py(valor):
    """Convierte valores de pandas/numpy a tipos nativos de Python (o None)."""
    if pd.isna(valor):
        return None
    if hasattr(valor, "item"):
        return valor.item()
    return valor


class BaseDatos:
    """Maneja la conexión a MySQL. La contraseña se pide al ejecutar."""

    def __init__(self, host="127.0.0.1", puerto=3306, usuario="root",
                 base="clima_salud_mexico"):
        clave = getpass.getpass(f"Contraseña de MySQL para {usuario}: ")
        self.conn = mysql.connector.connect(
            host=host, port=puerto, user=usuario, password=clave,
            database=base, charset="utf8mb4",
        )

    def ejecutar(self, sql, params=None):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        cur.close()

    def insertar_varios(self, sql, filas):
        cur = self.conn.cursor()
        cur.executemany(sql, filas)
        cur.close()
        return len(filas)

    def consultar(self, sql, params=None):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        filas = cur.fetchall()
        cur.close()
        return filas

    def commit(self):
        self.conn.commit()

    def cerrar(self):
        self.conn.close()


class CargadorCiudades:
    def __init__(self, bd):
        self.bd = bd

    def cargar(self, df):
        ids_estado = dict(self.bd.consultar("SELECT nombre, id_estado FROM estado"))
        ciudades = df[["ciudad", "estado", "latitud", "longitud"]].drop_duplicates("ciudad")
        filas = []
        for r in ciudades.itertuples(index=False):
            if r.estado not in ids_estado:
                raise ValueError(f"Estado no encontrado en la tabla estado: {r.estado}")
            filas.append((r.ciudad, py(r.latitud), py(r.longitud), ids_estado[r.estado]))
        sql = ("INSERT INTO ciudad (nombre, latitud, longitud, id_estado) "
               "VALUES (%s, %s, %s, %s)")
        return self.bd.insertar_varios(sql, filas)


class CargadorClima:
    COLUMNAS = ["temp_max_prom", "temp_max_abs", "temp_min_prom",
                "precipitacion_total", "humedad_prom",
                "dias_calor_extremo", "dias_registrados"]

    def __init__(self, bd):
        self.bd = bd

    def cargar(self, df):
        ids_ciudad = dict(self.bd.consultar("SELECT nombre, id_ciudad FROM ciudad"))
        filas = []
        for _, r in df.iterrows():
            fila = [ids_ciudad[r["ciudad"]], py(r["anio"]), py(r["mes"])]
            fila += [py(r[c]) for c in self.COLUMNAS]
            filas.append(tuple(fila))
        sql = ("INSERT INTO clima_mensual (id_ciudad, anio, mes, temp_max_prom, "
               "temp_max_abs, temp_min_prom, precipitacion_total, humedad_prom, "
               "dias_calor_extremo, dias_registrados) "
               "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)")
        return self.bd.insertar_varios(sql, filas)


class CargadorSalud:
    def __init__(self, bd):
        self.bd = bd

    def cargar(self, df, enfermedad="Dengue"):
        res = self.bd.consultar(
            "SELECT id_enfermedad FROM enfermedad WHERE nombre = %s", (enfermedad,))
        if not res:
            raise ValueError(f"Enfermedad no encontrada: {enfermedad}")
        id_enf = res[0][0]
        filas = [
            (py(r.id_estado), id_enf, py(r.anio), py(r.mes),
             py(r.casos_confirmados), py(r.defunciones))
            for r in df.itertuples(index=False)
        ]
        sql = ("INSERT INTO casos_salud (id_estado, id_enfermedad, anio, mes, "
               "casos_confirmados, defunciones) VALUES (%s, %s, %s, %s, %s, %s)")
        return self.bd.insertar_varios(sql, filas)


def vaciar_tablas(bd):
    """Permite volver a ejecutar el script sin duplicar datos."""
    for tabla in ("casos_salud", "clima_mensual", "ciudad"):
        bd.ejecutar(f"DELETE FROM {tabla}")
        bd.ejecutar(f"ALTER TABLE {tabla} AUTO_INCREMENT = 1")
    bd.commit()


def main():
    clima = pd.read_csv(CSV_CLIMA, encoding="utf-8-sig")
    salud = pd.read_csv(CSV_SALUD, encoding="utf-8-sig")
    print("CSV de clima:", len(clima), "filas | CSV de dengue:", len(salud), "filas")

    try:
        bd = BaseDatos()
    except mysql.connector.Error as e:
        print("No se pudo conectar a MySQL:", e)
        return

    try:
        vaciar_tablas(bd)
        print("Ciudades cargadas:", CargadorCiudades(bd).cargar(clima))
        print("Registros de clima cargados:", CargadorClima(bd).cargar(clima))
        print("Registros de salud cargados:", CargadorSalud(bd).cargar(salud))
        bd.commit()
    except Exception as e:
        bd.conn.rollback()
        print("Error durante la carga (se deshicieron las inserciones):", e)
        bd.cerrar()
        return

    print("\nVerificación en la base de datos:")
    for tabla in ("estado", "ciudad", "clima_mensual", "enfermedad", "casos_salud"):
        total = bd.consultar(f"SELECT COUNT(*) FROM {tabla}")[0][0]
        print(f"  {tabla}: {total}")
    en_vista = bd.consultar("SELECT COUNT(*) FROM vista_clima_salud")[0][0]
    print(f"  vista_clima_salud: {en_vista}")
    bd.cerrar()


if __name__ == "__main__":
    main()