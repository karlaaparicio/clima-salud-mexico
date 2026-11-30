# Clima y salud en México

Proyecto final de **Programación para la Extracción de Datos** (UABC, Licenciatura en Inteligencia de Negocios, Grupo 952).

**Equipo:** Karla Aparicio, Zoe Crespo e Ingrid Montesinos  
**Profesor:** Josue Manuel Flores Parra

## ¿De qué trata?

Un proceso ETL (extracción, transformación y carga) que junta datos de **clima** y de **dengue** en México, los guarda en una base de datos MySQL normalizada y los muestra en tres dashboards. El objetivo es ver si los estados y los meses con más calor, humedad o lluvia son también los que concentran más casos de dengue.

### Preguntas que responde

1. ¿Qué estados y meses concentran más casos de dengue y cómo se relacionan con la temperatura, la humedad y la lluvia? → **Clima y dengue 2023**
2. ¿La lluvia de un mes anticipa más casos de dengue en los meses siguientes? → **Lluvia y dengue**
3. ¿Qué ciudades acumulan más días de calor extremo (40 °C o más) y cómo cambia la temperatura entre años? → **Calor extremo 2020-2024**

## Fuentes de datos

| Fuente | Datos | Acceso |
|---|---|---|
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Temperatura, precipitación y humedad diarias de 12 ciudades, 2020-2024 | API |
| Dirección General de Epidemiología (Secretaría de Salud) | Casos de dengue 2023 (archivo `datos_abiertos_dengue_271223.zip`) | Descarga de datos abiertos |

Resultado: 720 registros de clima (ciudad y mes) y 384 de dengue (estado y mes).

## Estructura del repositorio

```
extraccion/       clima.py, salud.py: descarga de las dos fuentes
transformacion/   limpiar_clima.py, limpiar_salud.py, revisar_salud.py
data/raw/         datos originales
data/processed/   datos limpios (clima_ciudad_mes.csv, dengue_estado_mes_2023.csv)
base_datos/       esquema.sql, cargar_datos.py, clima_salud_mexico.sql
dashboards/       aplicación de Streamlit (Inicio.py y carpeta pages/)
docs/capturas/    imágenes de los dashboards
```

## Base de datos

MySQL, base `clima_salud_mexico`, con las tablas `estado`, `ciudad`, `clima_mensual`, `enfermedad` y `casos_salud`, y la vista `vista_clima_salud` que cruza clima y dengue por estado y mes.

Para crearla y cargarla:

```
python base_datos/cargar_datos.py
```

El script crea las tablas (`base_datos/esquema.sql`) y carga los CSV de `data/processed/`. **Atención:** borra y vuelve a crear las tablas cada vez que se corre. Pide la contraseña de MySQL al ejecutarse.

También se puede importar el archivo `base_datos/clima_salud_mexico.sql` desde MySQL Workbench.

## Cómo correr los dashboards

Requisitos: Python 3.12 (64 bits) y MySQL con la base ya cargada.

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r dashboards/requirements.txt
$env:MYSQL_PASSWORD = "tu_contraseña"
.venv\Scripts\streamlit.exe run dashboards/Inicio.py
```

Se abre en el navegador en `http://localhost:8501`. La contraseña se lee de la variable de entorno y no está escrita en el código.

## Tecnologías

Python, pandas, MySQL, SQLAlchemy, Streamlit y Plotly.

## Repositorio

https://github.com/karlaaparicio/clima-salud-mexico
