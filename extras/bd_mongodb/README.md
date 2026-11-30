# Extras: base relacional con procedimientos y migración a MongoDB

> **Esta carpeta no forma parte del proceso ETL del proyecto final.** El ETL, la base `clima_salud_mexico` y los tres dashboards están en las carpetas `extraccion/`, `transformacion/`, `base_datos/` y `dashboards/` de la raíz.

Aquí está un ejercicio complementario de bases de datos que hizo Zoe Crespo:

| Archivo | Qué hace |
|---|---|
| `climasalud.sql` | Crea la base `clima_salud_mx` con procedimientos almacenados, funciones, triggers de auditoría y **datos sintéticos de 2025** (generados con `RAND()`, no extraídos de ninguna fuente). |
| `pruebas_clima_salud.sql` | Ejemplos para probar las funciones y procedimientos de `climasalud.sql`. |
| `Migracion_clima_salud.py` | Copia los casos y los registros de clima de `clima_salud_mx` (MySQL) a MongoDB y valida que los totales coincidan. |
| `probar_conexiones.py` | Revisa que las conexiones a MySQL y MongoDB funcionen. |
| `dashboard.py` | Panel de Streamlit que lee `clima_salud_mx` y MongoDB. |

Como los datos de `clima_salud_mx` son sintéticos, **no se usan** en los dashboards ni en las conclusiones del proyecto.

## Cómo correrlo

Necesita MySQL, MongoDB y un archivo `.env` **en esta misma carpeta** (no se sube a GitHub):

```
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=tu_contraseña
MYSQL_DATABASE=clima_salud_mx
MONGO_URI=mongodb://localhost:27017
MONGO_DATABASE=clima_salud_mx
```

La migración espera que en MongoDB ya existan las colecciones `municipios` y `enfermedades`.

Desde la raíz del repositorio:

```
pip install -r extras/bd_mongodb/requirements.txt
mysql -u root -p < extras/bd_mongodb/climasalud.sql
python extras/bd_mongodb/probar_conexiones.py
python extras/bd_mongodb/Migracion_clima_salud.py
streamlit run extras/bd_mongodb/dashboard.py
```
