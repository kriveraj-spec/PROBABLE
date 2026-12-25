# LAB-PR3 · operar solo donde lo esperado supera el costo, en 54 acciones movidas (2017–2024)

Generado por `herramientas/labpr3.py`.

| prueba | sesiones | media | IC 90 % | p |
|---|---:|---:|---|---:|
| acierta qué acción le gana a su grupo al cierre | 2,012 | +0.71 puntos por sesión | +0.40 a +1.00 | 0.0000 |
| gana operando solo si espera más que el costo | 109 | +0.34 pb por operación | -36.16 a +36.93 | 0.4568 |
| esperar rinde más que operar siempre | 109 | +9.85 pb por operación | -21.53 a +40.95 | 0.2818 |

**Veredicto (Holm, 3 pruebas al 5 %):** pasa: acierta qué acción le gana a su grupo al cierre.

Acierto al cierre: 50.9 % en 302,931 predicciones (siempre lo mismo, 50.2 %); en el 20 % más seguro, 51.9 % (siempre lo mismo, 50.7 %).

## ¿Mientras más segura, mejor? (antes de costos; ida y vuelta cuesta 8 pb)

Cada operación pesa igual. La última columna promedia primero cada sesión.

| opera si espera más de | operaciones | sesiones | esperaba (pb) | ganó (pb) | tras costos (pb) | tras costos, por sesión (pb) |
|---|---:|---:|---:|---:|---:|---:|
| siempre 5 y 5 | 60,190 | 2,012 | +3.2 | -0.5 | -8.5 | -8.5 |
| 0 pb | 59,926 | 2,012 | +3.2 | -0.5 | -8.5 | -8.4 |
| 4 pb | 6,492 | 1,095 | +6.7 | -2.9 | -10.9 | -6.4 |
| 8 pb | 360 | 109 | +13.0 | +8.3 | +0.3 | -14.1 |
| 12 pb | 52 | 18 | +18.3 | +18.3 | +10.3 | +11.4 |
| 16 pb | 4 | 2 | +24.1 | +9.3 | +1.3 | +1.3 |

## Por año

| año | acierto (puntos) | operaciones | tras costos (pb por operación) |
|---|---:|---:|---:|
| 2017 | +0.8 | 92 | -36.1 |
| 2018 | +1.1 | 42 | +10.3 |
| 2019 | +1.5 | 30 | +10.0 |
| 2020 | -0.5 | 182 | +8.1 |
| 2021 | +0.7 | 0 | – |
| 2022 | +0.4 | 14 | +88.9 |
| 2023 | +0.7 | 0 | – |
| 2024 | +1.1 | 0 | – |

Acciones sin ninguna vela en la fuente: ninguna.
