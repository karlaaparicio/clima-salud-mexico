# Dashboards (Streamlit + Plotly)

Tres dashboards que leen los CSV de `data/processed/`. No necesitan MySQL.

## Cómo correrlos

Desde la raíz del repositorio:

```
pip install -r requirements.txt
streamlit run dashboards/Inicio.py
```

No hace falta configurar nada más.

## Dashboards

| Página | Pregunta que responde |
|---|---|
| Clima y dengue 2023 | ¿Qué estados y meses concentran más casos (los 32 estados) y cómo se relacionan con temperatura, humedad y lluvia (los 11 estados con datos de clima)? |
| Lluvia y dengue | ¿La lluvia de un mes anticipa más casos en los meses siguientes? |
| Calor extremo 2020-2024 | ¿Qué ciudades acumulan más días de calor extremo y cómo cambia la temperatura entre años? |

## Estructura

- `Inicio.py`: página de inicio.
- `pages/`: un archivo por dashboard.
- `db.py`: carga y cruce de los CSV de `data/processed/` (`clima_ciudad_mes.csv` y `dengue_estado_mes_2023.csv`).
- `graficas.py`: construcción de las figuras de Plotly.
- `estilo.py`: colores y formato comunes.
