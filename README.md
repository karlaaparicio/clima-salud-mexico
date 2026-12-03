# Clima y salud en México

Proyecto final de **Programación para la Extracción de Datos** (UABC, Licenciatura en Inteligencia de Negocios, Grupo 952).

**Equipo:** Karla Aparicio, Zoe Crespo e Ingrid Montesinos  
**Profesor:** Josue Manuel Flores Parra

## ¿De qué trata?

Un proceso ETL (extracción, transformación y carga) que junta datos de **clima** y de **dengue** en México, los guarda en una base de datos MySQL normalizada y en CSV, y los muestra en tres dashboards que leen los CSV. El objetivo es ver si los estados y los meses con más calor, humedad o lluvia son también los que concentran más casos de dengue.

### Preguntas que responde

1. ¿Qué estados y meses concentran más casos de dengue y cómo se relacionan con la temperatura, la humedad y la lluvia? → **Clima y dengue 2023**
2. ¿La lluvia de un mes anticipa más casos de dengue en los meses siguientes? → **Lluvia y dengue**
3. ¿Qué ciudades acumulan más días de calor extremo (40 °C o más) y cómo cambia la temperatura entre años? → **Calor extremo 2020-2024**

## Fuentes de datos

| Fuente | Datos | Acceso |
|---|---|---|
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Temperatura máxima y mínima, precipitación y humedad diarias de 12 ciudades, 2020-2024 | API (`requests`) |
| [Datos abiertos históricos de la Dirección General de Epidemiología](https://www.gob.mx/cms/uploads/attachment/file/891410/Datos_abiertos_historicos_etv_2023.pdf) (Secretaría de Salud) | Casos de dengue 2023 (archivo `datos_abiertos_dengue_271223.zip`) | Descarga HTTP del portal de datos abiertos (`requests`) |

Resultado:
- Clima: 21,924 registros diarios (12 ciudades × 1,827 días), resumidos en **720 registros** por ciudad y mes.
- Dengue: casos confirmados de 2023 resumidos en **384 registros** por estado y mes (32 estados × 12 meses).

## Estructura del repositorio

```
extraccion/       clima.py (API de Open-Meteo), salud.py (descarga de la DGE)
transformacion/   limpiar_clima.py, limpiar_salud.py, revisar_salud.py (exploración del archivo de la DGE)
data/raw/         datos originales (el ZIP de la DGE no se sube por su tamaño: lo descarga salud.py)
data/processed/   datos limpios (clima_ciudad_mes.csv, dengue_estado_mes_2023.csv)
base_datos/       esquema.sql, cargar_datos.py, clima_salud_mexico.sql (exportación con los INSERT)
dashboards/       aplicación de Streamlit (Inicio.py y carpeta pages/)
docs/capturas/    imágenes de los dashboards
```

## Base de datos

MySQL, base `clima_salud_mexico`, con las tablas `estado`, `ciudad`, `clima_mensual`, `enfermedad` y `casos_salud`, y la vista `vista_clima_salud` que cruza clima y dengue por estado y mes.

Hay dos formas de crearla:

- **Importar la exportación:** abrir `base_datos/clima_salud_mexico.sql` en MySQL Workbench y ejecutarlo. Crea la base, las tablas, la vista y todos los `INSERT`.
- **Desde Python:** `python base_datos/cargar_datos.py`. El script ejecuta `base_datos/esquema.sql` (crea la base y **borra y vuelve a crear** las tablas) y luego carga los CSV de `data/processed/`. Toma la contraseña de la variable `MYSQL_PASSWORD` o la pide al ejecutarse.

## Cómo correr el proyecto

Requisitos: Python 3.9 o superior (probado con 3.9.6). MySQL 8 solo hace falta para el paso 4 (opcional); los dashboards no lo usan. Todos los comandos se corren **desde la raíz del repositorio**.

**1. Entorno e instalación**

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS o Linux:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Con esto ya se pueden abrir los dashboards (paso 5): leen los CSV de `data/processed/` y no necesitan MySQL.

**2. Extracción** (opcional: los resultados ya están en `data/`)

```
python extraccion/clima.py
python extraccion/salud.py
```

**3. Transformación** (opcional: los resultados ya están en `data/processed/`)

```
python transformacion/limpiar_clima.py
python transformacion/limpiar_salud.py
```

**4. Carga en MySQL** (opcional: los dashboards no la usan)

Requiere MySQL 8. La contraseña se lee de la variable de entorno `MYSQL_PASSWORD` y no está escrita en el código: `$env:MYSQL_PASSWORD = "tu_contraseña"` en PowerShell o `export MYSQL_PASSWORD="tu_contraseña"` en macOS y Linux. Variables opcionales: `MYSQL_HOST` (localhost), `MYSQL_PORT` (3306), `MYSQL_USER` (root), `MYSQL_DATABASE` (clima_salud_mexico).

```
python base_datos/cargar_datos.py
```

**5. Dashboards**

```
streamlit run dashboards/Inicio.py
```

Se abre en el navegador en `http://localhost:8501`.

## Limitaciones

- Solo 11 estados tienen una ciudad con datos de clima. El cruce clima-dengue (dashboards 1 y 2) usa esos 11 estados, que concentran el 62 % de los casos; el panorama nacional del dashboard 1 muestra los 32.
- El archivo de la DGE tiene corte al 27 de diciembre de 2023 y los casos se registran con retraso, así que **diciembre está incompleto**.
- Los datos de dengue cubren solo 2023, así que las correlaciones son exploratorias. Una correlación no prueba que el clima cause los casos.
- El clima de Open-Meteo es un modelo de reanálisis para un punto de cada ciudad, no la medición de una estación.

## Tecnologías

Python, requests, pandas, MySQL, mysql-connector-python, SQLAlchemy, Streamlit y Plotly.

## Repositorio

https://github.com/karlaaparicio/clima-salud-mexico
