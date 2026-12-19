# LAB-69 · tendencia limpia y en calma (resultados)

Datos: 79 activos, barras diarias SIP; elige en 2016–2021, juzga en 2022–2024 (2025+ sellado). Retornos diarios de la cartera con igual riesgo por posición, netos de costos. Placebo: 10 sorteos de entradas al azar con la misma tasa y la misma parte de largos por activo, y las mismas salidas.

## Veredicto: NO PASA

- Variante elegida en 2016–2021: **canal 55, stop 3 ATR, filtro eficiencia**.
- **H1** (2022–24, media diaria neta > 0): +0.00 pb/día, p 0.461 → no pasa.
- **H2** (gana al placebo): -0.02 pb/día, p 0.655 → no pasa.
- Sharpe 2022–24: seguidor 0.04, placebo 0.34, comprar y mantener 0.49.

## Las 8 variantes

| variante | Sharpe 16–21 | pb/día 16–21 | Sharpe 22–24 | pb/día 22–24 |
|---|---|---|---|---|
| canal 20, stop 3 ATR, filtro eficiencia | 0.42 | +0.11 | -0.08 | -0.02 |
| canal 20, stop 3 ATR, filtro r2 | 0.47 | +0.08 | -0.39 | -0.06 |
| canal 20, stop 3 ATR, filtro calma | 0.33 | +0.07 | 0.00 | +0.00 |
| canal 20, stop 3 ATR, filtro eficiencia+calma | 0.51 | +0.09 | 0.00 | +0.00 |
| canal 55, stop 3 ATR, filtro eficiencia | 0.63 | +0.08 | 0.04 | +0.00 |
| canal 55, stop 3 ATR, filtro r2 | 0.46 | +0.08 | -0.40 | -0.05 |
| canal 55, stop 3 ATR, filtro calma | 0.43 | +0.08 | -0.01 | -0.00 |
| canal 55, stop 3 ATR, filtro eficiencia+calma | 0.63 | +0.06 | 0.37 | +0.02 |

## Por año (elegida)

| año | seguidor pb/día | placebo pb/día | comprar y mantener pb/día | solo largos pb/día |
|---|---|---|---|---|
| 2016 | +0.04 | +0.05 | +0.91 | +0.12 |
| 2017 | +0.22 | +0.18 | +1.37 | +0.50 |
| 2018 | +0.01 | +0.01 | -0.07 | +0.08 |
| 2019 | +0.07 | +0.12 | +1.12 | +0.25 |
| 2020 | +0.14 | +0.11 | +0.44 | +0.34 |
| 2021 | +0.00 | +0.05 | +0.75 | +0.15 |
| 2022 | -0.06 | -0.05 | -0.54 | -0.21 |
| 2023 | -0.02 | +0.04 | +0.61 | +0.24 |
| 2024 | +0.09 | +0.07 | +0.70 | +0.20 |

## Operaciones (elegida)

| tramo | ops | % largos | % aciertos | neto medio pb | ganancia media pb | pérdida media pb | sesiones medias |
|---|---|---|---|---|---|---|---|
| 2016–21 | 668 | 80 | 42 | +95.2 | +888.5 | -470.2 | 29 |
| 2022–24 | 279 | 66 | 38 | -9.8 | +821.8 | -519.3 | 28 |

Correlación diaria con comprar y mantener (2022–24): +0.21.

Lectura: si H1 pasa y H2 no, lo que gana es la forma de salir o la deriva, no la lectura de la tendencia. Si ninguna pasa, la tendencia de gráficos diaria tampoco deja ventaja tras costos en estos activos.
