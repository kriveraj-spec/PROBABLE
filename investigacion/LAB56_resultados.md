# LAB-56 · resultados (análisis técnico de gráficos)

Generado por `herramientas/lab56.py` con el protocolo `investigacion/LAB56.md`.

282107 decisiones de 16 activos, 2016–2024. Se juzga 2022–2024; 2016–2021 es descriptivo.

## Parte A: cada figura vota la dirección del manual

«Sobre la deriva» = mejor que comprar siempre en las mismas ventanas. Pasa si sobre la deriva y neto > 0 en 2022–2024 con p < 0,05 tras Holm (13 pruebas).

| Regla | Votos | Acierto | Dice sube | Sobre deriva 2016–21 (pb) | Sobre deriva 2022–24 (pb) | Neto 2022–24 (pb) | p | ¿Pasa? |
|---|---|---|---|---|---|---|---|---|
| hombro-cabeza-hombro | 13209 | 49.2 % | 55 % | +1.66 | -5.56 | -7.67 | 1.000 | no |
| doble techo / doble suelo | 40669 | 49.5 % | 54 % | +1.00 | -4.50 | -6.39 | 1.000 | no |
| ruptura de 3 sesiones (sigue) | 15268 | 50.2 % | 60 % | -4.19 | -3.18 | -5.24 | 1.000 | no |
| bandera (sigue el impulso) | 11270 | 50.1 % | 53 % | -1.37 | -0.68 | -2.28 | 0.953 | no |
| triángulo + ruptura | 1970 | 47.1 % | 58 % | -13.10 | -8.29 | -9.49 | 1.000 | no |
| zona dorada de Fibonacci (rebota) | 24103 | 49.2 % | 46 % | +0.36 | -1.69 | -4.73 | 1.000 | no |
| rebote en soporte fuerte | 42150 | 50.9 % | 100 % | +0.00 | +0.00 | -4.32 | 1.000 | no |
| rechazo en resistencia fuerte | 46459 | 47.0 % | 0 % | +0.50 | -1.55 | -4.87 | 0.940 | no |
| RSI extremo (revierte) | 93164 | 47.2 % | 43 % | -2.99 | -1.98 | -4.78 | 0.997 | no |
| Bollinger fuera de banda (revierte) | 29402 | 48.8 % | 48 % | -3.76 | +0.38 | -3.55 | 0.958 | no |
| cruce de nivel de Gann (sigue) | 18569 | 48.5 % | 50 % | -1.44 | +0.92 | -2.08 | 0.955 | no |
| rebote en línea de tendencia | 38153 | 48.4 % | 52 % | -0.11 | -1.98 | -4.60 | 1.000 | no |
| chartista-v1 (todas, por prioridad) | 217282 | 48.8 % | 51 % | -0.35 | -2.04 | -4.98 | 1.000 | no |

## Parte B: el autoaprendiz con los rasgos de gráficos (v3) frente al mismo sin ellos (v2)

- AUC 2022–2024: v3 0.5091, v2 0.5102 (moneda 0,5).
- Brier: v3 0.25071, tasa base 0.24959.
- **Los gráficos suman (pérdida log de v3 < v2):** mejora -0.001324 por sesión, p 1.0000. **no pasa.**
- Votando siempre: sobre la deriva -0.74 pb por sesión (p 0.862); neto -3.87 pb (p 1.000).
- AUC de cada rasgo solo (2022–2024, 0,5 = nada): res 0.496; sop 0.505; res_fuerza 0.495; sop_fuerza 0.500; ruptura 0.501; pendiente 0.520; ajuste 0.511; linea_sop 0.497; linea_res 0.501; triangulo 0.499; compresion 0.492; doble 0.500; hch 0.499; bandera 0.504; fib_ret 0.497; fib_dorada 0.498; gann_dist 0.498; gann_cruce 0.501; rsi 0.516; macd 0.503; bollinger 0.508; media50 0.520; pivote_dia 0.518; r1s1 0.515

### Lo que aprendió v3 de los gráficos (pesos al cierre de 2024)

- posición en las bandas de Bollinger (`bollinger`): -0.0373
- hombro-cabeza-hombro (−) o invertido (+) (`hch`): -0.0310
- RSI de 14 velas (`rsi`): +0.0293
- bandera tras un impulso (sentido del impulso) (`bandera`): +0.0278
- distancia al soporte de abajo (`sop`): +0.0201
- histograma del MACD (`macd`): -0.0187
- qué tan recta es la tendencia (R²) (`ajuste`): +0.0167
- distancia a la línea de tendencia de máximos (`linea_res`): +0.0163
- triángulo (máximos bajan y mínimos suben) (`triangulo`): -0.0155
- el rango se está cerrando (`compresion`): -0.0148
- distancia al pivote del día anterior (`pivote_dia`): +0.0103
- distancia a la media de 50 velas (`media50`): +0.0095
- por encima de R1 (+) o por debajo de S1 (−) (`r1s1`): +0.0089
- distancia al nivel de Gann (cuadrado de 9) más cercano (`gann_dist`): -0.0080
- distancia a la línea de tendencia de mínimos (`linea_sop`): -0.0078
- inclinación de la tendencia (1 sesión) (`pendiente`): +0.0068
- veces que tocó ese soporte (`sop_fuerza`): +0.0051
- en la zona dorada de Fibonacci (50–61,8 %) (`fib_dorada`): -0.0050
- cruzó un nivel de Gann (`gann_cruce`): +0.0047
- doble suelo (+) o doble techo (−) confirmado (`doble`): +0.0044
- veces que tocó esa resistencia (`res_fuerza`): -0.0036
- rompió el máximo (+) o el mínimo (−) de 3 sesiones (`ruptura`): +0.0013
- retroceso de Fibonacci del último tramo (`fib_ret`): +0.0007
- distancia a la resistencia de arriba (`res`): -0.0006
