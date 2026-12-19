# LAB-73 · resultados

Generado por `herramientas/lab73.py` con el protocolo de `investigacion/LAB73.md` (fusionado antes de la corrida).
Cada figura marca entrada, objetivo («hasta dónde toca») y stop; se entra en la vela siguiente. Netos de costos. Placebo: entradas al azar en la misma serie con el mismo objetivo y stop en % (10 sorteos). Holm sobre 20 pruebas (plazo × figura) en 2022–2024; además 2016–2021 neto > 0.

| plazo | figura | ops 2016–21 | neto 2016–21 (pb) | ops 2022–24 | neto (pb) | bruto (pb) | placebo neto (pb) | llega al objetivo % | toca stop % | % necesario | p neto | p vs placebo | ¿pasa? |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| diario | linea_tendencia | 6972 | -2.56 | 3439 | +19.40 | +25.03 | -5.32 | 35.9 | 48.4 | 41.5 | 0.069 | 0.052 | no |
| diario | soporte_resistencia | 2780 | -7.36 | 1320 | +12.45 | +18.10 | -13.04 | 37.0 | 36.6 | 48.0 | 0.517 | 0.347 | no |
| diario | fibonacci | 1603 | -24.63 | 787 | +9.06 | +14.68 | -14.72 | 33.3 | 61.9 | 33.0 | 0.127 | 0.026 | no |
| diario | canal | 5141 | -12.64 | 2368 | +3.84 | +9.46 | +0.27 | 30.2 | 66.0 | 30.8 | 0.411 | 0.468 | no |
| 5 min | doble_suelo_techo | 5980 | -6.82 | 3211 | -1.88 | +1.08 | +4.86 | 48.6 | 29.1 | 60.0 | 0.840 | 1.000 | no |
| 5 min | bandera | 6838 | -7.99 | 3637 | -2.05 | +0.90 | +20.31 | 12.9 | 46.7 | 30.0 | 1.000 | 1.000 | no |
| 1 min | linea_tendencia | 248016 | -7.27 | 129425 | -2.73 | +0.20 | -3.08 | 39.4 | 58.4 | 40.6 | 1.000 | 0.000 | no |
| 1 min | fibonacci | 65954 | -7.03 | 32511 | -2.77 | +0.18 | -2.80 | 34.2 | 64.9 | 34.1 | 1.000 | 0.498 | no |
| 1 min | canal | 199314 | -7.09 | 108797 | -2.77 | +0.14 | -2.73 | 32.0 | 67.3 | 32.3 | 1.000 | 0.685 | no |
| 5 min | linea_tendencia | 40998 | -7.03 | 20325 | -3.04 | -0.08 | -3.53 | 30.9 | 50.6 | 39.9 | 1.000 | 0.010 | no |
| 1 min | bandera | 46501 | -9.12 | 21880 | -3.10 | -0.13 | +0.94 | 28.3 | 67.0 | 30.6 | 1.000 | 1.000 | no |
| 1 min | soporte_resistencia | 93709 | -7.17 | 51016 | -3.21 | -0.30 | -1.98 | 46.6 | 49.6 | 49.3 | 1.000 | 1.000 | no |
| 5 min | canal | 34284 | -7.54 | 17503 | -3.25 | -0.31 | -1.84 | 28.9 | 64.1 | 32.5 | 1.000 | 1.000 | no |
| 1 min | doble_suelo_techo | 39820 | -7.25 | 22504 | -3.27 | -0.37 | -2.09 | 58.0 | 39.2 | 60.8 | 1.000 | 1.000 | no |
| 1 min | vwap | 30187 | -7.38 | 14785 | -3.34 | -0.41 | -2.86 | 15.5 | 77.9 | 18.4 | 0.992 | 0.065 | no |
| 5 min | vwap | 6812 | -5.84 | 3285 | -3.43 | -0.49 | -7.84 | 18.1 | 58.1 | 28.0 | 0.856 | 0.000 | no |
| 5 min | soporte_resistencia | 11767 | -5.81 | 5975 | -3.46 | -0.53 | +8.31 | 34.6 | 37.1 | 49.0 | 0.978 | 1.000 | no |
| 5 min | fibonacci | 10500 | -8.37 | 5238 | -3.99 | -1.01 | -2.69 | 28.5 | 62.8 | 33.4 | 1.000 | 0.998 | no |
| diario | doble_suelo_techo | 1082 | -38.68 | 517 | -50.04 | -44.38 | -18.98 | 50.5 | 34.2 | 60.2 | 0.998 | 0.954 | no |
| diario | bandera | 1585 | +20.62 | 723 | -79.65 | -73.99 | +16.93 | 10.4 | 49.9 | 29.8 | 0.984 | 0.995 | no |

«% necesario»: con ese objetivo y ese stop, cuántas veces hay que llegar al objetivo para no perder (sin costos).

## Con volumen alto en la ruptura (1 min, descriptivo)

| figura | ops 2022–24 | neto (pb) | placebo (pb) |
|---|---:|---:|---:|
| bandera | 7544 | -1.99 | +4.26 |
| canal | 13644 | -2.56 | -2.33 |
| doble_suelo_techo | 4751 | -3.54 | -1.75 |
| fibonacci | 3907 | -1.56 | -2.28 |
| linea_tendencia | 19113 | -2.88 | -3.43 |
| soporte_resistencia | 12984 | -3.57 | -1.38 |
| vwap | 3061 | -3.00 | -1.09 |

## Veredicto

Pasan: ninguna.
