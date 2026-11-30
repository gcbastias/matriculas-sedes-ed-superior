# Datos de entrada (no se versionan)

**FUENTE:** Elaboración propia a partir de base publicada en [www.mifuturo.cl](https://www.mifuturo.cl).

## 1. Matrícula SIES 2025 (base principal)
- Fuente: Servicio de Información de Educación Superior (SIES), Mineduc, portal Mi Futuro, "Bases de datos de matriculados":
  https://www.mifuturo.cl/bases-de-datos-de-matriculados/
- Archivo usado en esta versión: `matriculas_2025_RM.csv` (520.664 filas, un registro por estudiante-programa, RM, año 2025; subido a la sesión el 4-jun-2026).
- Campos usados: cod_inst, cod_sede, nomb_sede, comuna_sede, nomb_carrera, nivel_global, jornada, modalidad, region_sede, mrun.

## 2. Capa IDE de establecimientos de educación superior (GeoJSON, UTM 19S / EPSG:32719)
- Archivo: `Establecimientos_educacion_superior_IDE.geojson` (526 puntos RM; son recintos/edificios, no sedes).
- Origen: IDE Chile / Mineduc. Completar aquí el enlace exacto de descarga: PENDIENTE (no quedó registrado).

## 3. Comunas SUBDERE
- Archivo: `COMUNAS_v1.shp`, filtrar CUT_REG == '13' (52 comunas). Fuente: SUBDERE. Enlace exacto: PENDIENTE.

Los nombres de archivo se configuran en config/<REGION>.json.
