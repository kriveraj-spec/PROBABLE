# LAB-AN1 · El análisis paso a paso, calificado a ciegas (resultados)

79 activos, 743 cierres de 2022–2024, 58,217 lecturas a 10 sesiones. 2025 en adelante sigue sellado.

| prueba | media | IC 90 % | p | Holm |
|---|---|---|---|---|
| H1 seguir la conclusión, frente a comprar siempre y a repartir al azar los mismos lados (la peor), pb | -14.395 | -40.785 a +10.979 | 0.8277 | no pasa |
| H2 los 15 minutos a favor frente a en contra, pb | +0.732 | -15.026 a +17.074 | 0.4695 | no pasa |
| H3 toca primero lo que debía, frente a lo simulado sin rumbo, puntos | -0.316 | -1.829 a +1.102 | 0.6360 | no pasa |
| H4 la credibilidad se equivoca menos que la base, puntos de Brier | -0.017 | -0.055 a +0.021 | 0.7682 | no pasa |

## Nota de cada paso

| paso | opinó | acertó | al azar | diferencia | diferencia en 2016–2021 | siempre «sube» |
|---|---|---|---|---|---|---|
| 1. Tendencia en días | 39,817 | 49.1 % | 50.1 % | -1.0 | -0.6 | 54.0 % |
| 2. Tramos parecidos | 39,772 | 52.0 % | 51.5 % | +0.5 | +1.5 | 53.2 % |
| 3. Toca lo que debía | 38,998 | 29.6 % | 29.9 % | -0.3 | +1.5 | — |
| 4. Los 15 minutos | 28,790 | 50.4 % | 50.2 % | +0.2 | -1.1 | 53.1 % |
| 5. Conclusión | 28,546 | 51.0 % | 51.2 % | -0.2 | +0.3 | 53.2 % |

«Al azar» es repartir por sorteo los mismos «sube» y «baja»; en el paso 3, lo que daban las simulaciones sin saber el rumbo.

| conclusión | veces | terminó arriba | movimiento medio |
|---|---|---|---|
| sube | 19,706 | 53.1 % | +0.06 % |
| baja | 8,840 | 53.3 % | +0.36 % |
| esperar | 29,671 | 53.0 % | +0.20 % |

## Cómo van los altos y los bajos, y qué pasó después (para describir, sin prueba)

| el gráfico venía | veces | terminó arriba | movimiento medio |
|---|---|---|---|
| altos más altos y bajos más altos | 20,567 | 53.1 % | +0.18 % |
| altos más bajos y bajos más bajos | 19,250 | 55.0 % | +0.42 % |
| altos más altos y bajos más bajos: se está ensanchando | 8,926 | 47.7 % | -0.40 % |
| altos más bajos y bajos más altos: se está cerrando | 9,344 | 54.2 % | +0.23 % |
| rompió apenas un alto y se devolvió ese día | 1,697 | 53.8 % | +0.28 % |
| rompió apenas un bajo y se devolvió ese día | 1,682 | 49.5 % | -0.19 % |
| cualquier día | 58,217 | 53.1 % | +0.18 % |

## Cuando la conclusión falló, qué paso apuntó mal primero

| paso | parte de los fallos |
|---|---|
| 1. Tendencia en días | 67.8 % |
| 2. Tramos parecidos | 31.9 % |
| 3. Toca lo que debía | 0.2 % |
| ninguno: los pasos no opinaron | 0.1 % |

## Lo que dijo la credibilidad y lo que pasó

| dijo | veces | se cumplió |
|---|---|---|
| 43.3 % | 8,396 | 47.3 % |
| 46.0 % | 4,291 | 43.7 % |
| 54.7 % | 1,133 | 60.9 % |
| 57.1 % | 24,812 | 52.9 % |
| 60.3 % | 366 | 41.3 % |

Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: la lectura explica, no abre operaciones.
