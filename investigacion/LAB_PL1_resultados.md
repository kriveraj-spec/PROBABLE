# LAB-PL1 · ¿sirven los planes de un gráfico? (resultados)

79 activos, velas diarias. Un plan por activo y sesión, 52,179 en 2022–2024 (743 sesiones). Costo de ida y vuelta: 4 pb.

**En corto:** las probabilidades son ciertas (dijo 28 %, llegó 28 %; dijo 42 %, llegó 41 %) y salen de la distancia y la volatilidad. Pero el plan no gana: pierde 7 pb por operación después de costos, llega al objetivo 29 % de las veces y cae al stop 46 %. Mirar los niveles apenas cambia (+1,5 pb, p 0,19) y comprar siempre con las mismas reglas rinde más. Que todas las lecturas coincidan no lo mejora. El plan se muestra con su probabilidad, mide el riesgo y **no vota**.

| prueba | media | IC 90 % | p | Holm |
|---|---|---|---|---|
| H1 probabilidades: error 0.5754 contra 0.6332 de la base | +0.05754 | +0.05233 a +0.06279 | 0.0000 | pasa |
| H2 ganancia neta por plan | -7.165 pb | -23.83 a +9.547 | 0.7548 | no pasa |
| H3 frente al mismo plan sin mirar niveles | +1.51 pb | -1.459 a +4.261 | 0.1915 | no pasa |
| H4 frente a comprar siempre | -21.59 pb | -52.46 a +11.48 | 0.8728 | no pasa |

| planes | cuántos | llegó al objetivo 1 | cayó al stop | terminó ganando | pb por plan | contra sin niveles | contra comprar siempre |
|---|---|---|---|---|---|---|---|
| 2016–2021 (contexto) | 90,317 | 28 % | 44 % | 43.9 % | -8.0 | +0.3 | -46.0 |
| 2022–2024 | 52,179 | 29 % | 46 % | 42.8 % | -6.7 | +1.6 | -23.0 |
| 2022 | 17,653 | 31 % | 45 % | 44.0 % | +6.6 | -0.0 | +18.7 |
| 2023 | 17,664 | 29 % | 46 % | 42.9 % | -9.1 | +2.3 | -39.5 |
| 2024 | 16,862 | 27 % | 46 % | 41.3 % | -18.2 | +2.6 | -49.3 |

## Por tipo de plan (2022–2024, para describir, sin prueba)
| planes | cuántos | llegó al objetivo 1 | cayó al stop | terminó ganando | pb por plan | contra sin niveles | contra comprar siempre |
|---|---|---|---|---|---|---|---|
| compras | 28,460 | 30 % | 43 % | 45.9 % | +18.4 | -1.0 | +0.0 |
| ventas | 23,719 | 27 % | 49 % | 39.0 % | -36.9 | +4.7 | -50.9 |
| beneficio/riesgo 1 a 1,25 | 10,135 | 39 % | 44 % | 44.1 % | -7.3 | -3.4 | -13.4 |
| beneficio/riesgo más de 1,5 | 18,326 | 27 % | 52 % | 40.0 % | -3.9 | +0.2 | -14.6 |
| nivel tocado 3 o más veces | 23,328 | 28 % | 44 % | 43.6 % | -4.9 | +0.2 | -21.8 |
| todo de acuerdo (4 o 5 votos) | 18,352 | 27 % | 44 % | 42.4 % | -18.7 | +2.9 | -42.3 |
| sin figura | 24,365 | 29 % | 46 % | 42.4 % | -12.0 | +0.7 | -30.9 |
| doble suelo | 4,609 | 30 % | 41 % | 46.8 % | +23.6 | +9.6 | -0.2 |
| doble techo | 4,509 | 25 % | 50 % | 37.8 % | -46.6 | +12.1 | -81.9 |
| hombro-cabeza-hombro | 1,782 | 27 % | 49 % | 39.1 % | -22.2 | -0.9 | +2.1 |
| hombro-cabeza-hombro invertido | 1,945 | 32 % | 40 % | 47.7 % | +25.8 | +0.7 | +0.8 |
| rompió hacia abajo su línea de mínimos | 6,996 | 31 % | 47 % | 43.4 % | +4.1 | -1.1 | +16.2 |
| rompió hacia arriba su línea de máximos | 6,442 | 30 % | 45 % | 43.8 % | +3.4 | -2.3 | -21.6 |
| triángulo (se está cerrando) | 1,531 | 28 % | 49 % | 41.3 % | -12.9 | -5.8 | -37.7 |

## Lo que dijo y lo que pasó (2022–2024)

| dijo que llegaba al objetivo | veces | llegó | le habría bastado para empatar |
|---|---|---|---|
| 12 % | 12,424 | 12 % | 39 % |
| 23 % | 5,076 | 22 % | 39 % |
| 28 % | 7,096 | 28 % | 38 % |
| 33 % | 8,602 | 32 % | 39 % |
| 37 % | 8,320 | 37 % | 41 % |
| 42 % | 6,453 | 41 % | 43 % |
| 47 % | 3,250 | 45 % | 46 % |
| 52 % | 958 | 45 % | 48 % |

Fuente: velas diarias SIP de Alpaca; solo se publican resultados agregados. Es simulación.
