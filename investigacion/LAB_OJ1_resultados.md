# LAB-OJ1 · ¿ya se hizo el máximo o el mínimo del día? (resultados)

79 activos, velas SIP de 15 min. Aprende en 2016–2021 (5,607,504 miradas), se juzga en 2022–2024 (2,810,352 miradas en 747 sesiones). 2025 en adelante sigue sellado.

| hipótesis | qué compara | error con ojos | error de la base | mejora | p | Holm |
|---|---|---|---|---|---|---|
| H1 | «ya se hizo»: ojos frente a mirar solo la hora (Brier) | 0.1299 | 0.2055 | +36.8 % | 0.0000 | pasa |
| H2 | «ya se hizo»: ojos frente a hora + distancia al extremo (Brier) | 0.1299 | 0.1315 | +1.2 % | 0.0000 | pasa |
| H3 | hasta dónde llega: banda por volatilidad frente a extensión típica del activo a esa hora (pinball, pb) | 5.37 | 6.43 | +16.4 % | 0.0000 | pasa |

## Cuándo se puede confiar (2022–2024)

«Seguro» = la vista da 80 % o más a una de las dos respuestas (ya se hizo / falta romperlo).

| vista | % de miradas en que está seguro | acierto cuando está seguro | acierto en todas |
|---|---|---|---|
| hora | 21 % | 84.0 % | 68.1 % |
| distancia | 56 % | 92.7 % | 80.8 % |
| ojos | 57 % | 92.8 % | 81.0 % |

## Por hora de Nueva York (2022–2024, los dos lados)

| hora | extremo ya hecho | acierto hora | acierto distancia | acierto ojos | Brier hora | Brier distancia | Brier ojos |
|---|---|---|---|---|---|---|---|
| 10:00 | 39 % | 61 % | 72 % | 72 % | 0.238 | 0.185 | 0.184 |
| 10:30 | 48 % | 52 % | 73 % | 74 % | 0.250 | 0.178 | 0.176 |
| 11:00 | 54 % | 54 % | 74 % | 75 % | 0.249 | 0.171 | 0.170 |
| 11:30 | 58 % | 58 % | 76 % | 77 % | 0.243 | 0.160 | 0.159 |
| 12:00 | 62 % | 62 % | 78 % | 78 % | 0.236 | 0.153 | 0.151 |
| 12:30 | 65 % | 65 % | 79 % | 79 % | 0.228 | 0.146 | 0.144 |
| 13:00 | 68 % | 68 % | 80 % | 80 % | 0.218 | 0.137 | 0.136 |
| 13:30 | 71 % | 71 % | 82 % | 82 % | 0.205 | 0.126 | 0.124 |
| 14:00 | 74 % | 74 % | 84 % | 84 % | 0.192 | 0.115 | 0.113 |
| 14:30 | 78 % | 78 % | 86 % | 86 % | 0.174 | 0.099 | 0.097 |
| 15:00 | 81 % | 81 % | 88 % | 89 % | 0.151 | 0.083 | 0.081 |
| 15:30 | 86 % | 86 % | 91 % | 91 % | 0.120 | 0.066 | 0.064 |

## Calibración de «ojos»: lo que dice frente a lo que pasa

| dice | miradas | pasó |
|---|---|---|
| 0–10 % | 121,630 | 5.6 % |
| 10–20 % | 174,961 | 13.7 % |
| 20–30 % | 166,413 | 23.6 % |
| 30–40 % | 171,774 | 33.0 % |
| 40–50 % | 182,384 | 42.9 % |
| 50–60 % | 195,329 | 52.7 % |
| 60–70 % | 218,117 | 63.1 % |
| 70–80 % | 262,600 | 73.4 % |
| 80–90 % | 347,858 | 84.4 % |
| 90–100 % | 969,286 | 96.7 % |

## Por año y lado

| año | lado | Brier hora | Brier distancia | Brier ojos | pinball base | pinball banda | bajo el 90 % (nominal 90) |
|---|---|---|---|---|---|---|---|
| 2022 | max | 0.2133 | 0.1374 | 0.1354 | 7.91 | 6.57 | 90.9 % |
| 2022 | min | 0.2160 | 0.1390 | 0.1369 | 9.17 | 7.53 | 90.0 % |
| 2023 | max | 0.2073 | 0.1286 | 0.1271 | 5.50 | 4.58 | 92.8 % |
| 2023 | min | 0.1977 | 0.1291 | 0.1277 | 5.54 | 4.71 | 93.0 % |
| 2024 | max | 0.2056 | 0.1303 | 0.1287 | 4.98 | 4.19 | 92.4 % |
| 2024 | min | 0.1933 | 0.1245 | 0.1234 | 5.45 | 4.63 | 93.5 % |

Activos en que «ojos» mejora a «distancia»: 78 de 79. Activos en que la banda mejora a su base: 79 de 79.

Lectura: saber que el extremo ya se hizo es información de riesgo (hasta dónde puede ir en contra). No dice si conviene comprar o vender, y aquí no se probó ninguna operación.
