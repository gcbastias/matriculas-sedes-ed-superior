# Pipeline: capa de sedes de educación superior con matrícula (SIES)

Genera un punto por sede con matrícula presencial, para análisis de destinos de viaje.

**Fuente:** Elaboración propia a partir de base publicada en [www.mifuturo.cl](https://www.mifuturo.cl).

## Uso en EVA
La capa resultante es uno de los insumos del **EVA, Evaluador de ciclovías proyectadas** (https://ditdatos.gobiernosantiago.cl/evaluador/) con el fin de estimar potencial demanda de viajes de estudiantes de educación superior en bicicleta

## Limitaciones y sugerencias
El código y las capas resultantes no están exentos de errores: las posiciones, direcciones y matrículas por sede pueden contener imprecisiones (por ejemplo, sedes con varios edificios representadas con un solo punto). Si detectas un error o tienes una sugerencia de mejora, puedes reportarlo abriendo un *issue* en este repositorio.

## Estructura
- `sedes_ies.py`: etapas del pipeline.
- `config/<REGION>.json`: parámetros de la región (nombre en SIES, códigos, CRS, rutas, umbrales).
- `reglas/<REGION>/`: tablas editables (`carrera_campus.csv`, `correcciones_manuales.csv`, `exclusiones.csv`).
- `capa/`: capa resultante (GeoJSON y CSV) con su descripción.
- `datos/`: entradas (no se versionan; ver `datos/README.md`).
- `legado/RM/`: scripts históricos de la Región Metropolitana (rutas del entorno original; ver su `LEEME.md`).

## Uso
1. Copiar `config/RM.json` a `config/<REGION>.json` y ajustar región SIES, `cod_region_ide`, `cut_region_comunas`, `crs_ide`, rutas, `reglas` y `salidas`.
2. Crear `reglas/<REGION>/` con los tres CSV (solo encabezados, como en `reglas/RM/`).
3. `python sedes_ies.py config/<REGION>.json matricula candidatas`
4. Revisar `1_instituciones_con_riesgo_multicampus.csv` (una sola sede SIES y varios puntos IDE) y escribir reglas carrera→campus en `carrera_campus.csv` (`cod_inst, patron_carrera (regex), campus, ...`; la última regla que calza prevalece). Repetir el paso 3.
5. Revisión manual: abrir `2_sedes_candidatas.gpkg` en QGIS sobre OSM/Google Maps, corregir posiciones y registrar cada cambio en `correcciones_manuales.csv` (`sede_key, lon, lat, direccion, fuente, nota`).
6. Revisar `3_exclusiones_propuestas.csv` y anotar las exclusiones decididas, con su motivo, en `exclusiones.csv`.
7. `python sedes_ies.py config/<REGION>.json aplicar comunas controles exportar`

## Responsabilidades
- Código: filtros, agregación, punto propuesto desde IDE, comuna por polígono, controles.
- Persona: reglas carrera→campus, posición validada, exclusiones y fusiones. Nada se corrige ni excluye automáticamente.

## Controles (`5_controles.csv`)
Reconciliación base vs capa por institución, sedes sin coordenada o comuna, clave duplicada, misma institución con misma dirección en sedes distintas, puntos a menos de 100 m de otra institución, comuna SIES distinta del polígono, puntos cerca de un límite comunal, sedes sin verificación manual.

## Limitaciones del método
- El detector multicampus solo considera instituciones con una única sede SIES; las que tienen varias sedes SIES con varios campus cada una no se detectan.
- Las sedes sin punto IDE quedan sin coordenada hasta resolverlas manualmente.
- La capa IDE puede estar desactualizada; la revisión manual es obligatoria.

Las decisiones de cada región (criterios, excepciones, casos pendientes) se documentan en la minuta de esa región, no en este repositorio.
