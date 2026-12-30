# El maestro: por qué falla cada alumno

Generado por `herramientas/maestro.py`. Mira las apuestas a dos horas de la liga en vivo, ya calificadas. No opera ni vota.

«Al azar» es el acierto que saldría repartiendo a ciegas los mismos «sube» y «baja». Se cuentan sesiones, porque las apuestas de un mismo día se mueven juntas.

| alumno | sesiones | apuestas | acierto % | al azar % | elegir el día | elegir el activo | error | errores / aciertos con el mercado % | dice baja: acierta / baja de verdad % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| autoaprendiz-v1 | 9 | 1000 | 53 | 51 | +3 | -2 | 5 | 70 / 79 | 46 / 44 |
| chartista-v1 | 9 | 818 | 50 | 50 | -0 | +1 | 2 | 70 / 75 | 48 / 48 |
| explorador-v1 | 8 | 808 | 54 | 50 | +8 | -4 | 6 | 69 / 79 | 54 / 49 |
| explorador-v2 | 8 | 872 | 54 | 50 | +5 | -2 | 4 | 65 / 81 | 52 / 47 |
| claude | 11 | 120 | 48 | 51 | -4 | +1 | 8 | 84 / 91 | 41 / 48 |

## Lecciones

- autoaprendiz-v1: acertó 53 % en 9 sesiones; al azar, con los mismos «sube», saldría 51 %. Faltan 11 sesiones para concluir.
- chartista-v1: acertó 50 % en 9 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 11 sesiones para concluir.
- explorador-v1: acertó 54 % en 8 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 12 sesiones para concluir.
- explorador-v2: acertó 54 % en 8 sesiones; al azar, con los mismos «sube», saldría 50 %. Faltan 12 sesiones para concluir.
- claude: acertó 48 % en 11 sesiones; al azar, con los mismos «sube», saldría 51 %. Faltan 9 sesiones para concluir.

## Examen del maestro (solo sesiones desde el 2026-12-28)

Llevan 3 de 20 sesiones. Protocolo: `investigacion/MAESTRO.md`.

- Más del 60 % de los errores y también más del 60 % de los aciertos van con el resto del mercado: **pendiente**.
- Ningún alumno supera al azar con sus mismos «sube» por más de dos errores: **pendiente**.
- Decir «baja» acierta como mucho 2 puntos más que la frecuencia con que de verdad baja: **pendiente**.
