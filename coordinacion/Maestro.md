# El maestro: por qué falla cada alumno

Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.

«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.

| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autoaprendiz-v1 | 8 | 850 | 52 | 54 | -2 | +0 | 5 | 68 / 77 | 35 / 38 |
| chartista-v1 | 8 | 679 | 51 | 50 | +1 | +0 | 2 | 67 / 73 | 43 / 42 |
| explorador-v1 | 7 | 658 | 50 | 52 | +2 | -4 | 5 | 68 / 76 | 40 / 43 |
| explorador-v2 | 7 | 722 | 52 | 53 | +3 | -3 | 5 | 64 / 78 | 41 / 42 |
| claude | 10 | 118 | 47 | 51 | -6 | +1 | 8 | 84 / 91 | 37 / 47 |

## Lecciones

- autoaprendiz-v1: acertó 52 % en 8 sesiones; al azar, con los mismos «sube», saldría 54 %. Faltan 12 sesiones para concluir.
- chartista-v1: acertó 51 % en 8 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 12 sesiones para concluir.
- explorador-v1: acertó 50 % en 7 sesiones; al azar, con los mismos «sube», saldría 52 %. Faltan 13 sesiones para concluir.
- explorador-v2: acertó 52 % en 7 sesiones; al azar, con los mismos «sube», saldría 53 %. Faltan 13 sesiones para concluir.
- claude: acertó 47 % en 10 sesiones; al azar, con los mismos «sube», saldría 51 %. Faltan 10 sesiones para concluir.

## Examen del maestro (solo sesiones desde el 2026-12-28)

Llevan 2 de 20 sesiones. Protocolo: `investigacion/MAESTRO.md`.

- Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado: **pendiente**.
- Ningún alumno supera al azar con sus mismos «sube» por más de dos errores: **pendiente**.
- Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja: **pendiente**.
