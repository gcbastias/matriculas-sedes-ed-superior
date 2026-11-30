# Código con el que se construyó la capa de sedes (versión previa a tu edición manual)

Fuente: scripts recuperados de la bitácora de la sesión (8-9 de junio de 2026), en el orden en que se ejecutaron.
Solo se incluyen los que produjeron la capa; se omitieron exploraciones, el geocodificador Nominatim (bloqueado), los intentos de polígonos comunales y las versiones v3 a v6, reemplazadas por v7.

IMPORTANTE (evidencia sólida):
- No es un pipeline de un solo paso. Cada script lee y reescribe archivos intermedios (`sedes_v7.csv`, `sedes_final.csv`) que ya no existen en el entorno. Para reproducir hay que correrlos en orden, y el 01 parte desde la base de matrícula y la capa IDE.
- VERIFICADO (29-nov-2026): ejecutando los scripts 01 a 10 en orden con la base `matriculas_2025_RM.csv` se obtiene una capa intermedia de 163 sedes y 520.588 estudiantes. La capa final (`capa/`) tiene 152 sedes: 11 menos, por la fusión de dos registros de la PUCV (scripts 12 y 13) y la exclusión de 10 sedes sin ubicación verificable. El único cambio necesario fue un error de serialización JSON (int64) en el script 07, ya corregido. El script 08 toma ahora la matrícula de las sedes de la Universidad de Chile desde la salida del 07 (`uch_campus_8.json`), en lugar de valores escritos a mano.
- Las rutas son las del entorno de la sesión (`/mnt/user-data/uploads/...`, `/home/claude/...`); hay que ajustarlas.
- La capa que tú usas hoy (`educacion_superior_sedes.geojson`) además incluye tus ediciones manuales de posición en OSM y Google Maps, que no están en ningún script.

Orden:
1. `01_build_v7.py`: filtra, reasigna carrera a campus (UNAB, UDP, etc.), calcula centroides IDE y genera `sedes_v7.csv/.geojson`.
2. `02_parche_v7_fusion.py` y `03_parche_v7_remover.py`: fusiones y filas removidas sobre `sedes_v7.csv`.
3. `04_build_final.py`: consolida y genera `sedes_final.csv/.geojson`.
4. `05_fix_final.py`: correcciones sobre `sedes_final.csv`.
5. `06` a `10`: ajustes de la Universidad de Chile (Casa Central, Derecho, coordenadas de campus, 554 alumnos de Artes, Artes Letelier y Pedro de la Barra).
