# Dashboards (Streamlit + Plotly)

Tres dashboards que consultan la base de datos MySQL `clima_salud_mexico`.

## Cómo correrlos

Desde la raíz del repositorio, con la base ya cargada (`python base_datos/cargar_datos.py`):

```
pip install -r requirements.txt
streamlit run dashboards/Inicio.py
```

Antes hay que definir la contraseña de MySQL (no va en el código): `$env:MYSQL_PASSWORD = "tu_contraseña"` en PowerShell o `export MYSQL_PASSWORD="tu_contraseña"` en macOS y Linux.

Variables opcionales: `MYSQL_HOST` (localhost), `MYSQL_PORT` (3306),
`MYSQL_USER` (root), `MYSQL_DATABASE` (clima_salud_mexico).

## Dashboards

| Página | Pregunta que responde |
|---|---|
| Clima y dengue 2023 | ¿Qué estados y meses concentran más casos (los 32 estados) y cómo se relacionan con temperatura, humedad y lluvia (los 11 estados con datos de clima)? |
| Lluvia y dengue | ¿La lluvia de un mes anticipa más casos en los meses siguientes? |
| Calor extremo 2020-2024 | ¿Qué ciudades acumulan más días de calor extremo y cómo cambia la temperatura entre años? |

## Estructura

- `Inicio.py`: página de inicio.
- `pages/`: un archivo por dashboard.
- `db.py`: conexión a MySQL y consultas (usa la vista `vista_clima_salud` y las tablas `casos_salud`, `clima_mensual`, `ciudad` y `estado`).
- `graficas.py`: construcción de las figuras de Plotly.
- `estilo.py`: colores y formato comunes.
