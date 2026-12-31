# Miles de cuentas en la bolsa · 31-12 16:00 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

4.915 cuentas operaron en 3 sesiones. Va ganando el 51 % de los caminos con razones y el 36 % de las que tiran una moneda. Las 40 elegidas van US$ -2.31 por cada 1.000; las monedas elegidas igual, US$ -0.58; SPY, US$ -21.20.

Hoy: 60.758 operaciones nuevas. Con las que venían de sesiones anteriores, 38.635 siguen abiertas, hasta 208 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-2500, US$ +24.80: va en contra de «última hora y media, el día va 0.5»; tarde; oro, bonos y cobre; sale al cierre de pasado mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +23.80.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -2.31; quitando lo que les dio SPY, US$ -2.73.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 62.301 operaciones y dejan -17.35 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -7.38. Hoy cada libre llegó a tener abiertos US$ 3.298 en promedio y la que más, US$ 173.700.
Las 10 libres elegidas llevan US$ -60.90 cada una; las monedas libres elegidas igual, US$ +1.84.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -11.92 | -12.35 | 9 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.71 | +1.03 | 8 | 3 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -10.62 | -11.55 | 9 | 3 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | -14.07 | -17.62 | 9 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.32 | +0.68 | 12 | 5 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.12 | +0.29 | 17 | 5 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.67 | +0.64 | 6 | 6 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.41 | +0.19 | 11 | 4 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.10 | +2.64 | 37 | 9 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +2.81 | +2.67 | 4 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.03 | +0.17 | 8 | 5 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.98 | +1.36 | 5 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +1.67 | +0.85 | 27 | 5 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -12.50 | -13.49 | 45 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.33 | +0.70 | 6 | 6 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.10 | -0.12 | 13 | 5 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.07 | +0.39 | 9 | 9 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -9.36 | -10.02 | 40 | 15 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +2.59 | +2.31 | 36 | 9 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +5.34 | +1.48 | 10 | 2 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -11.66 | -13.32 | 47 | 8 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -11.66 | -13.32 | 47 | 8 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | +2.69 | +3.35 | 17 | 9 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.14 | +1.84 | 7 | 4 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | +0.49 | +2.29 | 20 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.46 | +0.48 | 4 | 2 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +1.28 | +1.55 | 23 | 12 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.80 | +1.59 | 25 | 7 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -1.87 | -1.49 | 11 | 6 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +2.28 | +4.72 | 9 | 3 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -8.47 | -10.26 | 94 | 16 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +7.40 | +5.28 | 104 | 23 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +1.43 | +1.63 | 8 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -21.93 | -20.26 | 9 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -8.75 | -13.55 | 72 | 13 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +1.63 | +3.56 | 23 | 5 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +14.78 | +11.82 | 37 | 12 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -6.83 | +8.57 | 27 | 5 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -18.40 | +6.79 | 38 | 12 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +23.71 | +17.20 | 41 | 14 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -349.61 | -378.17 | 239 | 30 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | -303.17 | -330.71 | 124 | 53 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +73.98 | +43.53 | 124 | 32 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -318.89 | -341.68 | 124 | 53 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +274.37 | +204.35 | 292 | 71 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.03 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 49 % de 931 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| vela grande con volumen 2.0 | a la baja | 6 | 100 % | 47.4 % | -2.5 | +19.2 |
| 6 de 7 temporalidades de acuerdo | a la baja | 9 | 89 % | 46.1 % | -5.5 | +31.7 |
| SPY se movió 1.5 y este aún no | al alza | 7 | 86 % | 50.4 % | -0.2 | +27.5 |
| vela grande con volumen 3.0 | a la baja | 3 | 100 % | 47.5 % | -2.2 | +22.0 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 6 | 83 % | 48.1 % | +0.5 | +14.7 |
| rompe el extremo del día con volumen 2.5 | a la baja | 5 | 80 % | 46.6 % | -2.2 | +9.2 |
| SPY se movió 1.0 y este aún no | al alza | 10 | 70 % | 50.4 % | -0.5 | +21.9 |
| rompe el extremo del día con volumen 1.5 | a la baja | 17 | 65 % | 47.2 % | -1.0 | +7.9 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 7 | 71 % | 47.4 % | -3.0 | +19.7 |
| SPY se movió 1.0 y este aún no | a la baja | 28 | 61 % | 49.9 % | -1.1 | -0.2 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 1 | 100 % | 48.5 % | +0.5 | +72.2 |
| salto de apertura mayor que 0.5 | a la baja | 4 | 75 % | 49.1 % | -1.3 | +12.1 |
| vela grande con volumen 2.0 | al alza | 10 | 30 % | 50.6 % | +2.7 | -13.1 |
| lejos de su apertura, 1.0 | al alza | 15 | 33 % | 49.8 % | +1.0 | -4.3 |
| última hora y media, el día va 0.0 | a la baja | 38 | 39 % | 48.8 % | -0.1 | -3.4 |
| 4 de 6 lecturas juntas | al alza | 5 | 20 % | 49.3 % | +1.4 | -16.6 |
| salto de apertura mayor que 1.0 | al alza | 2 | 0 % | 50.8 % | +0.4 | -40.7 |
| vela grande con volumen 3.0 | al alza | 8 | 25 % | 49.5 % | +2.2 | -18.9 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 14 | 29 % | 50.3 % | +4.1 | -3.9 |
| rompe el rango de la primera media hora con volumen 0.0 | al alza | 6 | 17 % | 50.1 % | +1.0 | -25.7 |
| lejos de su apertura, 1.5 | al alza | 7 | 14 % | 49.4 % | +1.4 | -23.0 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 13 | 23 % | 49.3 % | +0.5 | -18.3 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 19 | 26 % | 49.3 % | +0.3 | -16.6 |
| 3 de 6 lecturas juntas | al alza | 8 | 12 % | 49.5 % | +0.9 | -20.1 |

Van 3 sesiones en vivo. Antes de 60 no se concluye nada.
