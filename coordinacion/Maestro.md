# El maestro: por qué falla cada alumno

Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.

«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.

| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autoaprendiz-v1 | 10 | 1090 | 54 | 50 | +6 | -2 | 5 | 66 / 80 | 51 / 46 |
| chartista-v1 | 10 | 895 | 50 | 50 | +0 | +1 | 2 | 69 / 74 | 51 / 50 |
| explorador-v1 | 9 | 898 | 55 | 49 | +10 | -4 | 6 | 65 / 80 | 58 / 51 |
| explorador-v2 | 9 | 962 | 56 | 50 | +7 | -1 | 4 | 63 / 81 | 57 / 49 |
| claude | 12 | 122 | 48 | 50 | -3 | +1 | 8 | 84 / 92 | 44 / 48 |

## Lecciones

- autoaprendiz-v1: acertó 54 % en 10 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 10 sesiones para concluir.
- chartista-v1: acertó 50 % en 10 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 10 sesiones para concluir.
- explorador-v1: acertó 55 % en 9 sesiones; al azar, con los mismos «sube», saldría 49 %. Faltan 11 sesiones para concluir.
- explorador-v2: acertó 56 % en 9 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 11 sesiones para concluir.
- claude: acertó 48 % en 12 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 8 sesiones para concluir.

## Examen del maestro (solo sesiones desde el 2026-12-28)

Llevan 4 de 20 sesiones. Protocolo: `investigacion/MAESTRO.md`.

- Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado: **pendiente**.
- Ningún alumno supera al azar con sus mismos «sube» por más de dos errores: **pendiente**.
- Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja: **pendiente**.
