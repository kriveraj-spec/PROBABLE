# LAB-FP1 · ¿leer el footprint anticipa algo? (resultados)

BTCUSDT y ETHUSDT, todas las operaciones de Binance en velas de 15 min. Aprende en 2019–2021, se juzga en 2022–2024 (210,204 velas, 1096 días). 2025 en adelante sigue sellado.

| hipótesis | qué compara | con footprint | sin footprint | mejora | p | Holm |
|---|---|---|---|---|---|---|
| H1 | dirección a 15 min: footprint frente a solo precio y volumen (error cuadrático) | 1.05099 | 1.05055 | -0.042 % | 0.9978 | no pasa |
| H2 | dirección a 1 hora: lo mismo | 1.11732 | 1.11678 | -0.049 % | 0.9998 | no pasa |
| H4 | cuánto se moverá en la próxima hora: lo mismo | 0.22948 | 0.23039 | +0.395 % | 0.0000 | pasa |
| H3 | ganar tras 20 pb de coste, 1 hora (138 operaciones, acierto 49.3 %) | +22.7 pb brutos | coste 20 | +0.04 pb/día | 0.4313 | no pasa |

## Cuánto se explica (R² fuera de muestra, frente a predecir siempre la media)

| objetivo | solo precio y volumen | con footprint |
|---|---|---|
| dirección 15 min | +0.019 % | -0.023 % |
| dirección 1 hora | -0.165 % | -0.214 % |
| rango de la próxima hora | +65.682 % | +65.818 % |

## Acierto de la dirección

| plazo | modelo | acierto en todas | acierto en el 10 % más seguro | movimiento a favor en ese 10 % (pb) |
|---|---|---|---|---|
| 15 min | solo precio | 52.27 % | 54.17 % | +1.42 |
| 15 min | con footprint | 52.14 % | 54.27 % | +1.32 |
| 1 hora | solo precio | 50.23 % | 49.89 % | +1.48 |
| 1 hora | con footprint | 50.28 % | 50.04 % | +1.19 |

## Operar una hora según el coste

| modelo | coste ida y vuelta | operaciones | acierto | bruto por operación | neto por día | p |
|---|---|---|---|---|---|---|
| solo precio | 2 pb | 87,386 | 50.4 % | +0.6 pb | -14.37 pb | 0.993 |
| solo precio | 5 pb | 20,236 | 50.9 % | +2.1 pb | -6.61 pb | 0.957 |
| solo precio | 10 pb | 2,364 | 52.2 % | +3.6 pb | -1.71 pb | 0.826 |
| solo precio | 20 pb | 102 | 50.0 % | +33.2 pb | +0.15 pb | 0.304 |
| solo precio | 50 pb | 0 | 0.0 % | +0.0 pb | +0.00 pb | 1.000 |
| con footprint | 2 pb | 93,487 | 50.4 % | +0.6 pb | -14.59 pb | 0.995 |
| con footprint | 5 pb | 23,720 | 51.2 % | +2.3 pb | -7.17 pb | 0.974 |
| con footprint | 10 pb | 3,104 | 50.2 % | -0.4 pb | -3.68 pb | 0.947 |
| con footprint | 20 pb | 138 | 49.3 % | +22.7 pb | +0.04 pb | 0.431 |
| con footprint | 50 pb | 1 | 0.0 % | -220.8 pb | -0.03 pb | 0.921 |

## Patrones clásicos, uno por uno (descriptivo)

Movimiento en el sentido que se les atribuye. «Exceso» descuenta lo que hicieron velas con el mismo movimiento de precio sin el patrón. Con 24 pruebas, |t| por debajo de 3 es ruido.

| patrón | plazo | años | veces | acierto | a favor (pb) | exceso (pb) | t |
|---|---|---|---|---|---|---|---|
| Absorción en el extremo | 15 min | 2019–21 | 5,014 | 47.7 % | +0.01 | +0.20 | +1.0 |
| Absorción en el extremo | 15 min | 2022–24 | 4,567 | 46.6 % | -1.60 | -1.66 | -3.4 |
| Absorción en el extremo | 1 h | 2019–21 | 5,014 | 47.8 % | -2.38 | -1.47 | -0.7 |
| Absorción en el extremo | 1 h | 2022–24 | 4,567 | 48.9 % | -0.79 | -0.69 | -1.3 |
| Desequilibrios apilados (3 o más) | 15 min | 2019–21 | 3,174 | 46.6 % | +1.40 | +0.87 | +1.5 |
| Desequilibrios apilados (3 o más) | 15 min | 2022–24 | 7,368 | 46.1 % | +0.59 | +0.11 | +1.8 |
| Desequilibrios apilados (3 o más) | 1 h | 2019–21 | 3,174 | 47.8 % | +3.85 | +4.20 | +2.0 |
| Desequilibrios apilados (3 o más) | 1 h | 2022–24 | 7,368 | 46.6 % | -0.12 | -0.38 | -0.1 |
| Divergencia entre precio nuevo y delta | 15 min | 2019–21 | 10,376 | 55.2 % | +2.34 | +2.40 | +4.6 |
| Divergencia entre precio nuevo y delta | 15 min | 2022–24 | 9,311 | 52.6 % | -0.02 | -0.02 | +1.1 |
| Divergencia entre precio nuevo y delta | 1 h | 2019–21 | 10,376 | 55.4 % | +2.71 | +2.84 | +2.9 |
| Divergencia entre precio nuevo y delta | 1 h | 2022–24 | 9,311 | 54.4 % | -0.10 | -0.06 | +2.1 |
| Delta muy fuerte (2 desviaciones) | 15 min | 2019–21 | 11,013 | 47.1 % | +1.21 | +1.30 | +2.6 |
| Delta muy fuerte (2 desviaciones) | 15 min | 2022–24 | 10,309 | 46.3 % | +0.04 | -0.16 | +0.6 |
| Delta muy fuerte (2 desviaciones) | 1 h | 2019–21 | 11,013 | 47.7 % | +1.34 | +2.10 | +1.8 |
| Delta muy fuerte (2 desviaciones) | 1 h | 2022–24 | 10,309 | 46.6 % | -0.68 | -0.69 | -0.1 |
| Delta fuerte contra el precio (absorbido) | 15 min | 2019–21 | 2,254 | 49.4 % | -1.07 | -0.90 | -0.0 |
| Delta fuerte contra el precio (absorbido) | 15 min | 2022–24 | 1,015 | 49.0 % | -1.39 | -1.41 | -1.5 |
| Delta fuerte contra el precio (absorbido) | 1 h | 2019–21 | 2,254 | 47.2 % | -3.93 | -2.83 | -0.9 |
| Delta fuerte contra el precio (absorbido) | 1 h | 2022–24 | 1,015 | 48.6 % | -0.98 | -0.58 | -0.3 |
| Operaciones grandes a un solo lado (más del 15 % del volumen) | 15 min | 2019–21 | 18,094 | 47.2 % | +0.45 | +0.44 | +0.4 |
| Operaciones grandes a un solo lado (más del 15 % del volumen) | 15 min | 2022–24 | 25,660 | 46.9 % | -0.06 | -0.24 | -0.6 |
| Operaciones grandes a un solo lado (más del 15 % del volumen) | 1 h | 2019–21 | 18,094 | 47.9 % | +1.07 | +1.62 | +0.7 |
| Operaciones grandes a un solo lado (más del 15 % del volumen) | 1 h | 2022–24 | 25,660 | 47.4 % | -0.06 | -0.07 | +1.7 |

## Por año (mejora del error al añadir el footprint)

| año | 15 min | 1 hora | rango |
|---|---|---|---|
| 2022 | -0.014 % | -0.025 % | +0.213 % |
| 2023 | -0.077 % | -0.048 % | +0.204 % |
| 2024 | -0.035 % | -0.073 % | +0.826 % |

## Qué pesa más (coeficientes por desviación, media de las monedas)

- 15 min: delta_raro -0.0120, divergencia +0.0097, delta_rel +0.0062, delta_vrel +0.0060, poc_pos +0.0047
- 1 hora: delta_raro -0.0155, delta_rel +0.0103, delta_vrel +0.0072, divergencia +0.0072, sin_terminar +0.0064
- rango: nrel +0.0527, a_vuelta -0.0119, parte_grandes +0.0086, a_larga +0.0085, a_delta -0.0069

Fuente: Binance Vision (CC BY-NC-SA 4.0). Solo se publican resultados agregados. Simulación, no es consejo de inversión.
