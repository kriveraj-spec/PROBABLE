# LAB-FP2 · ¿el footprint de SPY, QQQ y NVDA anticipa algo? (resultados)

Operaciones SIP con el lado estimado por la regla del tick, velas de 15 min. Aprende en 300 sesiones de 2016–2021 y se juzga una vez en 300 sesiones de 2022–2024 (16,200 velas). 2025 en adelante sigue sellado.

| hipótesis | qué compara | con footprint | sin footprint | mejora | p | Holm |
|---|---|---|---|---|---|---|
| H1 | dirección a 15 min (error) | 0.76357 | 0.76408 | +0.066 % | 0.1222 | no pasa |
| H2 | dirección a 1 hora (error) | 0.74476 | 0.74502 | +0.034 % | 0.3740 | no pasa |
| H4 | cuánto se moverá en la próxima hora (error) | 0.13642 | 0.13697 | +0.399 % | 0.0055 | pasa |
| H3 | ganar entrando una vela tarde, 1 hora (3,878 operaciones, acierto 50.3 %) | -0.4 pb brutos | coste 3 | -3.70 pb/día | 0.9038 | no pasa |

## Operar una hora según el coste (descriptivo)

| entrada | modelo | coste | operaciones | acierto | bruto | neto por día | p |
|---|---|---|---|---|---|---|---|
| al cierre de la vela | solo precio | 1 pb | 9,539 | 50.4 % | -0.5 pb | -4.09 pb | 0.877 |
| al cierre de la vela | solo precio | 3 pb | 3,372 | 51.6 % | +0.9 pb | -2.01 pb | 0.779 |
| al cierre de la vela | solo precio | 5 pb | 1,466 | 51.4 % | -1.6 pb | -2.67 pb | 0.932 |
| al cierre de la vela | con footprint | 1 pb | 10,452 | 50.6 % | +0.0 pb | -2.87 pb | 0.791 |
| al cierre de la vela | con footprint | 3 pb | 4,284 | 50.2 % | -0.3 pb | -3.90 pb | 0.928 |
| al cierre de la vela | con footprint | 5 pb | 1,960 | 49.7 % | -2.7 pb | -4.21 pb | 0.992 |
| una vela tarde (la de H3) | solo precio | 1 pb | 9,708 | 51.0 % | -0.6 pb | -4.36 pb | 0.883 |
| una vela tarde (la de H3) | solo precio | 3 pb | 3,434 | 50.9 % | -0.8 pb | -3.64 pb | 0.907 |
| una vela tarde (la de H3) | solo precio | 5 pb | 1,503 | 50.3 % | -2.2 pb | -3.02 pb | 0.945 |
| una vela tarde (la de H3) | con footprint | 1 pb | 10,128 | 50.9 % | -0.2 pb | -3.47 pb | 0.825 |
| una vela tarde (la de H3) | con footprint | 3 pb | 3,878 | 50.3 % | -0.4 pb | -3.70 pb | 0.904 |
| una vela tarde (la de H3) | con footprint | 5 pb | 1,707 | 48.9 % | -2.8 pb | -3.70 pb | 0.970 |
| dos velas tarde (posible con dato gratis) | solo precio | 1 pb | 9,440 | 50.7 % | -0.5 pb | -3.95 pb | 0.878 |
| dos velas tarde (posible con dato gratis) | solo precio | 3 pb | 3,535 | 50.4 % | -0.9 pb | -3.83 pb | 0.944 |
| dos velas tarde (posible con dato gratis) | solo precio | 5 pb | 1,640 | 50.6 % | -1.5 pb | -2.95 pb | 0.967 |
| dos velas tarde (posible con dato gratis) | con footprint | 1 pb | 9,866 | 51.2 % | +0.2 pb | -2.23 pb | 0.743 |
| dos velas tarde (posible con dato gratis) | con footprint | 3 pb | 3,940 | 50.0 % | -0.5 pb | -3.87 pb | 0.934 |
| dos velas tarde (posible con dato gratis) | con footprint | 5 pb | 1,838 | 50.5 % | -0.3 pb | -2.72 pb | 0.932 |

Corrección del 26-dic, después de ver el resultado: H3 entra 15 minutos después de la vela, pero el dato gratuito llega a los 16. Ese minuto solo podía ayudar a la prueba, que no pasa. Las filas «dos velas tarde» entran cuando el dato ya se puede ver.

## Patrones clásicos (descriptivo)

Con 12 pruebas, |t| por debajo de 3 es ruido.

| patrón | plazo | años | veces | acierto | a favor (pb) | exceso (pb) | t |
|---|---|---|---|---|---|---|---|
| Absorción en el extremo | 15 min | 2016–21 | 376 | 49.2 % | +2.42 | +2.43 | +2.6 |
| Absorción en el extremo | 15 min | 2022–24 | 124 | 54.8 % | +1.97 | +1.77 | +1.0 |
| Absorción en el extremo | 1 h | 2016–21 | 376 | 48.7 % | +3.03 | +3.29 | +1.9 |
| Absorción en el extremo | 1 h | 2022–24 | 124 | 48.4 % | -6.80 | -6.46 | -1.2 |
| Desequilibrios apilados (3 o más) | 15 min | 2016–21 | 48 | 43.8 % | +0.38 | +0.58 | +0.2 |
| Desequilibrios apilados (3 o más) | 15 min | 2022–24 | 2 | 50.0 % | +7.38 | +5.78 | +0.0 |
| Desequilibrios apilados (3 o más) | 1 h | 2016–21 | 48 | 37.5 % | -1.10 | -0.48 | +0.1 |
| Desequilibrios apilados (3 o más) | 1 h | 2022–24 | 2 | 50.0 % | +14.27 | +11.99 | +0.0 |
| Divergencia entre precio nuevo y delta | 15 min | 2016–21 | 296 | 45.9 % | -1.60 | -1.54 | +0.7 |
| Divergencia entre precio nuevo y delta | 15 min | 2022–24 | 383 | 46.2 % | +1.58 | +1.88 | +1.4 |
| Divergencia entre precio nuevo y delta | 1 h | 2016–21 | 296 | 47.3 % | -4.24 | -3.88 | -0.4 |
| Divergencia entre precio nuevo y delta | 1 h | 2022–24 | 383 | 45.4 % | +1.66 | +2.11 | +0.2 |

## Por activo (mejora del error al añadir el footprint)

| activo | 15 min | 1 hora | rango |
|---|---|---|---|
| NVDA | +0.070 % | -0.035 % | +0.512 % |
| QQQ | +0.044 % | +0.062 % | +0.239 % |
| SPY | +0.084 % | +0.062 % | +0.453 % |

Fuente: operaciones SIP de Alpaca. Solo se publican resultados agregados. Simulación, no es consejo de inversión.
