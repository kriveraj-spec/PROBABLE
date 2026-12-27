# LAB-PV1 · ¿se puede prever qué precios tocará el gráfico? (resultados)

79 activos, velas SIP de 15 min. Aprende en 2016–2021 (1,402,404 miradas) y se juzga una vez en 2022–2024 (702,684 miradas en 747 sesiones). La forma se eligió en 2021. 2025 en adelante sigue sellado.

**En corto:** PROBABLE sabe decir con qué probabilidad se tocará cada precio y cumple lo que promete (dice 62 %, pasa 63 %), pero casi todo sale de la distancia, la hora y cuánto se mueve el día. El dibujo mejora 0,32 % hasta el cierre de hoy, por debajo del 1 % exigido, y nada hasta mañana. Comparar con gráficos parecidos, solo, empeora. No sabe qué toca primero. Esperar un mejor precio sale 0,95 pb peor que entrar ya. **No se adopta.**

| hipótesis | qué compara | error | error de la base | mejora | p | Holm |
|---|---|---|---|---|---|---|
| H1 | qué tocará hoy: mezcla frente a riesgo | 0.14910 | 0.14958 | +0.32 % | 0.0003 | pasa |
| H2 | qué tocará hasta mañana: mezcla frente a riesgo | 0.15746 | 0.15741 | -0.03 % | 0.6680 | no pasa |
| H3 | qué toca primero, arriba o abajo, frente a la frecuencia de siempre | 0.25037 | 0.24994 | -0.17 % | 0.9367 | no pasa |
| H4 | esperar un mejor precio frente a entrar ya, a las 10:30 | -0.95 pb | 0 | IC 90 % -1.82 a -0.08 | 0.9627 | no pasa |

## Elección en 2021 (error medio)

| plazo | curva | riesgo | curva_riesgo | parecidos | modelo | mezcla | base | elegida |
|---|---|---|---|---|---|---|---|---|
| hoy | 0.14628 | 0.14478 | 0.14521 | 0.14452 | 0.14366 | 0.14365 | riesgo | mezcla |
| mañana | 0.15651 | 0.15608 | 0.15615 | 0.15612 | 0.15583 | 0.15569 | riesgo | mezcla |

## Hasta el cierre de hoy: lo que dijo y lo que pasó (2022–2024, mezcla)

| dijo | veces | tocó |
|---|---|---|
| 0–10 % | 1,094,807 | 5.6 % |
| 10–20 % | 499,686 | 15.3 % |
| 20–30 % | 393,635 | 26.2 % |
| 30–40 % | 134,028 | 33.8 % |
| 40–50 % | 184,651 | 47.4 % |
| 50–60 % | 385,696 | 55.9 % |
| 60–70 % | 191,839 | 64.4 % |
| 70–80 % | 526,237 | 75.9 % |
| 80–90 % | 102,666 | 80.8 % |
| 90–100 % | 175 | 85.7 % |

Seguro (80 % o más) en 48 % de las preguntas; ahí acierta 90.7 %. En todas: 78.4 %, contra 78.1 % de la curva.

| distancia | tocó | acierto curva | acierto elegida |
|---|---|---|---|
| 0.25 | 76 % | 75.6 % | 75.6 % |
| 0.5 | 54 % | 54.9 % | 56.6 % |
| 1 | 25 % | 75.0 % | 75.0 % |
| 1.5 | 11 % | 89.4 % | 89.4 % |
| 2 | 5 % | 95.4 % | 95.4 % |

Mejora frente a la base, por cortes (lo de riesgo, frente a la curva):

| corte | riesgo | parecidos | modelo | mezcla |
|---|---|---|---|---|
| 2022 | +0.72 % | -0.42 % | +0.26 % | +0.37 % |
| 2023 | +1.10 % | -0.21 % | +0.13 % | +0.29 % |
| 2024 | +1.02 % | -0.12 % | +0.11 % | +0.29 % |
| 10:30 | +0.62 % | -0.15 % | -0.14 % | +0.18 % |
| 11:30 | +0.66 % | -0.22 % | -0.01 % | +0.19 % |
| 12:30 | +0.78 % | -0.32 % | +0.13 % | +0.21 % |
| 13:30 | +0.94 % | -0.25 % | -0.19 % | +0.12 % |
| 14:30 | +1.24 % | -0.26 % | +0.73 % | +0.65 % |
| 15:15 | +1.43 % | -0.33 % | +0.53 % | +0.58 % |
| hacia arriba | +1.08 % | -0.29 % | +0.21 % | +0.31 % |
| hacia abajo | +0.81 % | -0.22 % | +0.13 % | +0.32 % |

Mejora en 72 de 79 activos.

## Hasta el cierre de mañana: lo que dijo y lo que pasó (2022–2024, mezcla)

| dijo | veces | tocó |
|---|---|---|
| 0–10 % | 928,551 | 6.1 % |
| 10–20 % | 523,045 | 14.0 % |
| 20–30 % | 552,259 | 26.9 % |
| 30–40 % | 85,587 | 32.4 % |
| 40–50 % | 210,842 | 49.9 % |
| 50–60 % | 426,484 | 55.5 % |
| 60–70 % | 193,923 | 66.4 % |
| 70–80 % | 509,842 | 74.9 % |
| 80–90 % | 42,505 | 78.7 % |
| 90–100 % | 2 | 100.0 % |

Seguro (80 % o más) en 43 % de las preguntas; ahí acierta 90.7 %. En todas: 76.9 %, contra 76.7 % de la curva.

| distancia | tocó | acierto curva | acierto elegida |
|---|---|---|---|
| 0.25 | 74 % | 73.9 % | 73.9 % |
| 0.5 | 54 % | 53.4 % | 54.2 % |
| 1 | 27 % | 73.3 % | 73.3 % |
| 1.5 | 12 % | 88.1 % | 88.1 % |
| 2 | 5 % | 94.9 % | 94.9 % |

Mejora frente a la base, por cortes (lo de riesgo, frente a la curva):

| corte | riesgo | parecidos | modelo | mezcla |
|---|---|---|---|---|
| 2022 | +0.25 % | -0.11 % | -0.14 % | +0.09 % |
| 2023 | +0.40 % | -0.17 % | -0.12 % | +0.03 % |
| 2024 | +0.43 % | -0.27 % | -0.58 % | -0.22 % |
| 10:30 | +0.31 % | -0.06 % | -0.22 % | +0.09 % |
| 11:30 | +0.32 % | -0.14 % | -0.17 % | +0.04 % |
| 12:30 | +0.34 % | -0.20 % | -0.37 % | -0.10 % |
| 13:30 | +0.35 % | -0.21 % | -0.33 % | -0.10 % |
| 14:30 | +0.40 % | -0.25 % | -0.19 % | -0.03 % |
| 15:15 | +0.40 % | -0.22 % | -0.37 % | -0.09 % |
| hacia arriba | +0.42 % | -0.24 % | -0.27 % | -0.08 % |
| hacia abajo | +0.30 % | -0.13 % | -0.28 % | +0.01 % |

Mejora en 32 de 79 activos.

## Entrar ya o esperar (2022–2024, 10:30 de Nueva York)

| con qué | espera | promete | se cumplió | mejora media | compras | ventas |
|---|---|---|---|---|---|---|
| curva | 100 % | 62 % | 62 % | -1.07 pb | -1.49 pb | -0.67 pb |
| mezcla | 100 % | 62 % | 63 % | -0.95 pb | -1.34 pb | -0.56 pb |

¿Qué toca primero? Acierto 51.4 % (arriba primero: 51.2 %). Con 55 % o más de certeza, 50,428 veces y 51.3 % de acierto.

Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: saber qué precio se toca no dice si conviene comprar.
