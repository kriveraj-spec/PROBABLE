# LAB-40 · resultados

Generado por `herramientas/lab40.py` con el protocolo de la etiqueta `LAB-40`.

Prueba 2022–2024: 4064 rupturas en 707 fechas, 15 activos. «Firmado» > 0 significa que el precio revirtió en las 2 horas siguientes.

- **H1 (revertir, neto):** -1.98 pb por fecha, IC 90 % -5.04 a +1.05, p 0.8580 → **no pasa**.
- **H2 (bruto distinto de 0, bilateral):** +1.97 pb por fecha, IC 90 % -1.10 a +5.01, p 0.2905 → **no pasa**.

## Por periodo y año

| Grupo | Eventos | Firmado bruto (pb) | Neto (pb) | Revierte |
|---|---|---|---|---|
| 2016–2021 (descriptivo) | 7544 | +0.28 | -3.74 | 48.4 % |
| 2022–2024 (prueba) | 4064 | -1.73 | -5.68 | 48.3 % |
| 2016 | 1089 | -4.59 | -8.50 | 44.9 % |
| 2017 | 1312 | +0.36 | -3.69 | 48.4 % |
| 2018 | 1602 | -7.40 | -11.39 | 45.5 % |
| 2019 | 1077 | +2.86 | -1.17 | 51.0 % |
| 2020 | 1125 | +11.87 | +7.82 | 50.8 % |
| 2021 | 1339 | +1.54 | -2.56 | 50.9 % |
| 2022 | 1414 | -4.15 | -8.19 | 46.3 % |
| 2023 | 1393 | +1.38 | -2.51 | 50.8 % |
| 2024 | 1257 | -2.47 | -6.37 | 47.7 % |

## Prueba 2022–2024 por dirección y tramo

| Grupo | Eventos | Firmado bruto (pb) | Neto (pb) | Revierte |
|---|---|---|---|---|
| Ruptura al alza | 2108 | -1.76 | -5.67 | 46.7 % |
| Ruptura a la baja | 1956 | -1.71 | -5.69 | 50.1 % |
| confirmada antes de 12:00 | 1592 | -0.25 | -4.10 | 47.8 % |
| confirmada desde 12:00 | 2472 | -2.69 | -6.70 | 48.6 % |

## Prueba 2022–2024 por activo

| Grupo | Eventos | Firmado bruto (pb) | Neto (pb) | Revierte |
|---|---|---|---|---|
| AAPL | 302 | -4.42 | -10.42 | 45.0 % |
| DIA | 319 | -1.35 | -3.95 | 47.3 % |
| FCX | 212 | -4.22 | -10.22 | 50.0 % |
| GLD | 281 | +0.08 | -2.58 | 50.2 % |
| IWM | 216 | -2.46 | -5.10 | 46.8 % |
| MSFT | 248 | -3.64 | -9.64 | 50.0 % |
| NVDA | 283 | +0.98 | -5.02 | 53.4 % |
| QQQ | 299 | -2.73 | -5.29 | 45.2 % |
| SCCO | 199 | -0.42 | -6.42 | 49.2 % |
| SPY | 290 | -3.36 | -5.72 | 45.5 % |
| TLT | 287 | +2.95 | +0.13 | 53.0 % |
| XLE | 263 | -0.76 | -4.22 | 48.7 % |
| XLF | 301 | -3.10 | -8.24 | 45.5 % |
| XLK | 282 | -3.50 | -6.60 | 44.7 % |
| XLV | 282 | -0.36 | -3.32 | 51.4 % |
## Lectura

- **Veredicto: no pasa (ni H1 ni H2).** Tras romper el rango de 2 horas, el precio no revierte ni sigue de forma fiable: revierte el 48 % de las veces en 2016–2021 y en 2022–2024. Después de costos, apostar a la reversión pierde unos 2 pb por fecha.
- **Promedio por fecha frente a promedio por evento:** por fecha el bruto es +2,0 pb y por evento es −1,7 pb. El signo cambia según cómo se pondere, que es lo que se espera cuando no hay efecto.
- **Lo que sí se ve (descriptivo, no decide nada):** en los ETF de índice las rupturas siguieron un poco más de lo que revirtieron (SPY, QQQ, XLK, XLF revierten 45 %). Ese 55/45 no cubre los costos y no es significativo con la agregación pre-registrada. No se prueba otra vez con estos años.
- **Qué se adopta:** nada. El rango de 2 horas sigue sirviendo para riesgo (cuánto se puede mover), no para dirección (hacia dónde).
