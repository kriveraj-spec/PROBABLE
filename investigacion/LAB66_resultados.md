# LAB-66 · seguidor de tendencia con salida móvil (resultados)

Datos: 79 activos, barras diarias SIP; elige en 2016–2021, juzga en 2022–2024 (2025+ sellado). Retornos diarios de la cartera con igual riesgo por posición, netos de costos. Placebo: 10 sorteos de entradas al azar con la misma tasa y la misma parte de largos por activo, y las mismas salidas.

## Veredicto: NO PASA

- Variante elegida en 2016–2021: **canal 55, stop 3 ATR, 3 escalas**.
- **H1** (2022–24, media diaria neta > 0): -0.07 pb/día, p 0.715 → no pasa.
- **H2** (gana al placebo): -0.08 pb/día, p 0.856 → no pasa.
- Sharpe 2022–24: seguidor -0.30, placebo 0.14, comprar y mantener 0.49.

## Las 8 variantes

| variante | Sharpe 16–21 | pb/día 16–21 | Sharpe 22–24 | pb/día 22–24 |
|---|---|---|---|---|
| canal 20, stop 2 ATR | 0.18 | +0.05 | -0.14 | -0.04 |
| canal 20, stop 2 ATR, 3 escalas | 0.42 | +0.11 | -0.16 | -0.04 |
| canal 20, stop 3 ATR | 0.31 | +0.10 | -0.05 | -0.02 |
| canal 20, stop 3 ATR, 3 escalas | 0.48 | +0.14 | -0.07 | -0.02 |
| canal 55, stop 2 ATR | 0.49 | +0.11 | -0.30 | -0.06 |
| canal 55, stop 2 ATR, 3 escalas | 0.54 | +0.12 | -0.33 | -0.06 |
| canal 55, stop 3 ATR | 0.56 | +0.15 | -0.29 | -0.07 |
| canal 55, stop 3 ATR, 3 escalas | 0.61 | +0.16 | -0.30 | -0.07 |

## Por año (elegida)

| año | seguidor pb/día | placebo pb/día | comprar y mantener pb/día | solo largos pb/día |
|---|---|---|---|---|
| 2016 | +0.02 | +0.04 | +0.91 | +0.19 |
| 2017 | +0.38 | +0.29 | +1.37 | +0.50 |
| 2018 | +0.06 | -0.03 | -0.07 | +0.08 |
| 2019 | +0.01 | +0.12 | +1.12 | +0.24 |
| 2020 | +0.48 | +0.23 | +0.44 | +0.33 |
| 2021 | +0.02 | +0.04 | +0.75 | +0.14 |
| 2022 | -0.28 | -0.10 | -0.54 | -0.21 |
| 2023 | -0.01 | +0.10 | +0.61 | +0.24 |
| 2024 | +0.08 | +0.05 | +0.70 | +0.19 |

## Operaciones (elegida)

| tramo | ops | % largos | % aciertos | neto medio pb | ganancia media pb | pérdida media pb | sesiones medias |
|---|---|---|---|---|---|---|---|
| 2016–21 | 1928 | 64 | 40 | +44.5 | +834.9 | -485.6 | 29 |
| 2022–24 | 1049 | 55 | 35 | -79.4 | +783.9 | -542.0 | 26 |

Correlación diaria con comprar y mantener (2022–24): +0.08.

Lectura: si H1 pasa y H2 no, lo que gana es la forma de salir o la deriva, no la lectura de la tendencia. Si ninguna pasa, la tendencia de gráficos diaria tampoco deja ventaja tras costos en estos activos.
