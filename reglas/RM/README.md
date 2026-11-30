# Tablas de reglas de la RM

- `correcciones_manuales.csv`: 55 puntos cuya posición se corrigió a mano en QGIS contra OSM y Google Maps (24 a más de 500 m del punto inicial). Columnas que lee el pipeline: `sede_key, lon, lat, direccion, fuente, nota`. Las demás (`id_capa_final`, `institucion`, `sede_capa_final`, `lon_inicial`, `lat_inicial`, `desplazamiento_m`) son de trazabilidad.
- Convención de `sede_key`: `cod_inst-cod_sede`. En instituciones cuya sede SIES agrupa varios campus se agrega el nombre del campus (por ejemplo `70-1-Campus_Beauchef`); ese nombre debe coincidir con el campus definido en `carrera_campus.csv`.
- `carrera_campus.csv` y `exclusiones.csv`: vacíos. Las reglas por campus y las exclusiones de la RM siguen en `legado/RM`.
- Hasta que se migren las reglas por campus, 16 de las 55 correcciones no se aplican (el pipeline lo avisa en `3_correcciones_sin_sede.csv`).
