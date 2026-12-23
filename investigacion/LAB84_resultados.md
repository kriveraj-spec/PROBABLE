# LAB-84 · las señales con fecha juntas en una cuenta simulada (descriptivo)

Retrospectivo: las señales se eligieron mirando 2022–24, así que ese tramo no es independiente. Cuenta de US$ 12,000; cada evento se anota completo el día en que sale; costos de `lab39.costo`.

| cuenta | tramo | final US$ | anual % | caída máx. % | Sharpe | meses que gana a SPY % |
|---|---|---:|---:|---:|---:|---:|
| SPY comprado | 2016–21 | 31,342 | 17.4 | 33.8 | 1.00 | — |
| SPY comprado | 2022–24 | 15,472 | 8.9 | 24.5 | 0.57 | — |

**Tamaños del libro paper** (rebalanceo 25 %, pares 12 %, fed 50 %, subastas 12 % por pata)

| cuenta | tramo | final US$ | anual % | caída máx. % | Sharpe | meses que gana a SPY % |
|---|---|---:|---:|---:|---:|---:|
| solo base | 2016–21 | 27,293 | 14.7 | 33.8 | 0.92 | 1 |
| solo base | 2022–24 | 16,024 | 10.2 | 16.6 | 0.79 | 14 |
| base + rebalanceo | 2016–21 | 30,268 | 16.7 | 30.9 | 1.01 | 58 |
| base + rebalanceo | 2022–24 | 17,253 | 12.9 | 15.0 | 0.96 | 58 |
| + pares | 2016–21 | 35,727 | 20.0 | 28.7 | 1.11 | 58 |
| + pares | 2022–24 | 19,414 | 17.5 | 12.3 | 1.17 | 67 |
| + Fed | 2016–21 | 36,633 | 20.5 | 28.6 | 1.13 | 58 |
| + Fed | 2022–24 | 20,371 | 19.4 | 11.3 | 1.27 | 72 |
| todo (+ subastas) | 2016–21 | 37,267 | 20.8 | 28.7 | 1.15 | 60 |
| todo (+ subastas) | 2022–24 | 21,301 | 21.2 | 11.2 | 1.37 | 72 |

**Igual riesgo por señal** (rebalanceo 25 %, pares 8 %, fed 100 %, subastas 34 % por pata)

| cuenta | tramo | final US$ | anual % | caída máx. % | Sharpe | meses que gana a SPY % |
|---|---|---:|---:|---:|---:|---:|
| solo base | 2016–21 | 27,293 | 14.7 | 33.8 | 0.92 | 1 |
| solo base | 2022–24 | 16,024 | 10.2 | 16.6 | 0.79 | 14 |
| base + rebalanceo | 2016–21 | 30,268 | 16.7 | 30.9 | 1.01 | 58 |
| base + rebalanceo | 2022–24 | 17,253 | 12.9 | 15.0 | 0.96 | 58 |
| + pares | 2016–21 | 33,692 | 18.8 | 29.3 | 1.09 | 60 |
| + pares | 2022–24 | 18,613 | 15.8 | 13.2 | 1.11 | 64 |
| + Fed | 2016–21 | 35,397 | 19.8 | 29.2 | 1.12 | 58 |
| + Fed | 2022–24 | 20,484 | 19.6 | 11.1 | 1.31 | 75 |
| todo (+ subastas) | 2016–21 | 37,047 | 20.7 | 29.4 | 1.15 | 54 |
| todo (+ subastas) | 2022–24 | 23,113 | 24.5 | 10.1 | 1.54 | 72 |

**Aporte por unidad de pata (pb por año, suma de días)**

| señal | 2016–21 | 2022–24 |
|---|---:|---:|
| base | +1504 | +1053 |
| rebalanceo | +707 | +994 |
| pares | +2381 | +3268 |
| fed | +85 | +325 |
| subastas | +236 | +1195 |

**Solapes en TLT (libro paper)**

- 2016–21: 355 días con rebalanceo y 732 con subasta; la subasta vende TLT mientras el rebalanceo lo compra 6 días y van en el mismo sentido 1; TLT neto máximo 75 % del capital.
- 2022–24: 180 días con rebalanceo y 399 con subasta; la subasta vende TLT mientras el rebalanceo lo compra 2 días y van en el mismo sentido 0; TLT neto máximo 62 % del capital.

**Correlación diaria entre señales (días con alguna señal activa)**

| | base | rebalanceo | pares | fed | subastas |
|---|---:|---:|---:|---:|---:|
| base | +1.00 | -0.00 | +0.00 | +0.13 | +0.00 |
| rebalanceo | -0.00 | +1.00 | +0.87 | -0.08 | -0.01 |
| pares | +0.00 | +0.87 | +1.00 | -0.08 | -0.01 |
| fed | +0.13 | -0.08 | -0.08 | +1.00 | -0.01 |
| subastas | +0.00 | -0.01 | -0.01 | -0.01 | +1.00 |
