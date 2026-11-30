# Capa de sedes de educación superior, Región Metropolitana (versión preliminar)

Un punto por sede, con la matrícula presencial 2025. Es uno de los insumos del EVA, Evaluador de ciclovías proyectadas (https://ditdatos.gobiernosantiago.cl/evaluador/).

**Fuente:** Elaboración propia a partir de base publicada en [www.mifuturo.cl](https://www.mifuturo.cl).

- Archivos: `educacion_superior_sedes_RM_2025_preliminar.geojson` (WGS84, EPSG:4326) y `.csv` con los mismos campos más `lon` y `lat`.
- Base de matrícula: `matriculas_2025_RM.csv`.
- Campos: `id`, `inst` (institución), `sede`, `tipo`, `comuna`, `matricula`, `direccion`.
- Fecha de generación: 29-nov-2026.

Esta capa no está exenta de errores. Si detectas uno o tienes una sugerencia de mejora, abre un *issue* en este repositorio.

## Limitaciones conocidas
- Cada sede se representa con un punto. Las sedes con varios edificios o recintos (por ejemplo, la Universidad Autónoma en Providencia y en San Miguel) quedan con un solo punto y toda su matrícula, por lo que la posición puede diferir algunos cientos de metros del edificio principal.
- Se excluyeron sedes con menos de 250 estudiantes cuya ubicación no pudo verificarse, y algunos casos puntuales por decisión de la autora.
- Direcciones y posiciones se revisaron manualmente contra OpenStreetMap, Google Maps y sitios web de las instituciones, y pueden tener errores.
