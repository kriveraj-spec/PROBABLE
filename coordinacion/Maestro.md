# El maestro: por qué falla cada alumno

Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.

«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.

| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autoaprendiz-v1 | 7 | 775 | 55 | 55 | -0 | +0 | 3 | 63 / 79 | 35 / 34 |
| chartista-v1 | 7 | 606 | 50 | 50 | -0 | +0 | 3 | 66 / 72 | 37 / 38 |
| explorador-v1 | 6 | 583 | 53 | 54 | +3 | -4 | 5 | 64 / 77 | 36 / 39 |
| explorador-v2 | 6 | 647 | 53 | 54 | +2 | -4 | 5 | 61 / 79 | 35 / 37 |
| claude | 9 | 116 | 47 | 52 | -6 | +1 | 8 | 84 / 91 | 34 / 46 |

## Lecciones

- autoaprendiz-v1: acertó 55 % en 7 sesiones; al azar, con los mismos «sube», saldría 55 %. Faltan 13 sesiones para concluir.
- chartista-v1: acertó 50 % en 7 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 13 sesiones para concluir.
- explorador-v1: acertó 53 % en 6 sesiones; al azar, con los mismos «sube», saldría 54 %. Faltan 14 sesiones para concluir.
- explorador-v2: acertó 53 % en 6 sesiones; al azar, con los mismos «sube», saldría 54 %. Faltan 14 sesiones para concluir.
- claude: acertó 47 % en 9 sesiones; al azar, con los mismos «sube», saldría 52 %. Faltan 11 sesiones para concluir.

## Examen del maestro (solo sesiones desde el 2026-12-28)

Llevan 1 de 20 sesiones. Protocolo: `investigacion/MAESTRO.md`.

- Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado: **pendiente**.
- Ningún alumno supera al azar con sus mismos «sube» por más de dos errores: **pendiente**.
- Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja: **pendiente**.
