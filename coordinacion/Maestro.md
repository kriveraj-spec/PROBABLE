# El maestro: por qué falla cada alumno

Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.

«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.

| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autoaprendiz-v1 | 7 | 730 | 55 | 55 | -0 | +1 | 4 | 65 / 79 | 35 / 34 |
| chartista-v1 | 7 | 565 | 49 | 50 | -0 | -0 | 3 | 66 / 73 | 37 / 38 |
| explorador-v1 | 6 | 538 | 52 | 54 | +3 | -4 | 6 | 68 / 76 | 37 / 39 |
| explorador-v2 | 6 | 602 | 53 | 54 | +2 | -3 | 5 | 64 / 77 | 35 / 38 |
| claude | 9 | 115 | 46 | 51 | -7 | +1 | 8 | 84 / 91 | 34 / 46 |

## Lecciones

- autoaprendiz-v1: acertó 55 % en 7 sesiones; al azar, con los mismos «sube», saldría 55 %. Faltan 13 sesiones para concluir.
- chartista-v1: acertó 49 % en 7 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 13 sesiones para concluir.
- explorador-v1: acertó 52 % en 6 sesiones; al azar, con los mismos «sube», saldría 54 %. Faltan 14 sesiones para concluir.
- explorador-v2: acertó 53 % en 6 sesiones; al azar, con los mismos «sube», saldría 54 %. Faltan 14 sesiones para concluir.
- claude: acertó 46 % en 9 sesiones; al azar, con los mismos «sube», saldría 51 %. Faltan 11 sesiones para concluir.

## Examen del maestro (solo sesiones desde el 2026-12-28)

Llevan 1 de 20 sesiones. Protocolo: `investigacion/MAESTRO.md`.

- Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado: **pendiente**.
- Ningún alumno supera al azar con sus mismos «sube» por más de dos errores: **pendiente**.
- Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja: **pendiente**.
