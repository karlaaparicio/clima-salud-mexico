# Dashboards (Streamlit + Plotly)

Tres dashboards que consultan la base de datos MySQL `clima_salud_mexico`.

## Cómo correrlos

Desde la raíz del repositorio, en PowerShell:

```powershell
pip install -r dashboards/requirements.txt
$env:MYSQL_PASSWORD = "tu_password"      # la contraseña NO va en el código
streamlit run dashboards/app.py
```

Variables opcionales: `MYSQL_HOST` (localhost), `MYSQL_PORT` (3306),
`MYSQL_USER` (root), `MYSQL_DATABASE` (clima_salud_mexico).

## Dashboards

| Página | Pregunta que responde |
|---|---|
| Clima y dengue 2023 | ¿Qué estados y meses concentran más casos y cómo se relacionan con temperatura, humedad y lluvia? |
| Lluvia y dengue | ¿La lluvia de un mes anticipa más casos en los meses siguientes? |
| Calor extremo 2020-2024 | ¿Qué ciudades acumulan más días de calor extremo y cómo cambia la temperatura entre años? |

## Estructura

- `app.py`: página de inicio.
- `pages/`: un archivo por dashboard.
- `db.py`: conexión a MySQL y consultas (usa la vista `vista_clima_salud` y las tablas `clima_mensual`, `ciudad` y `estado`).
- `graficas.py`: construcción de las figuras de Plotly.
- `estilo.py`: colores y formato comunes.
