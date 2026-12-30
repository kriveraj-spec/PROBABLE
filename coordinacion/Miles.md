# Miles de cuentas en la bolsa · 30-12 15:55 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

4.383 cuentas operaron en 2 sesiones. Va ganando el 55 % de los caminos con razones y el 39 % de las que tiran una moneda. Las 40 elegidas van US$ -0.04 por cada 1.000; las monedas elegidas igual, US$ -0.90; SPY, US$ -11.32.

Hoy: 65.802 operaciones nuevas. Con las que venían de sesiones anteriores, 64.922 siguen abiertas, hasta 207 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1500, US$ +11.38: sigue «lejos de su apertura, 2.0»; mañana; todos; sale stop móvil 1,5, o al cierre; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +13.44.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.04; quitando lo que les dio SPY, US$ -0.26.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 38.799 operaciones y dejan +1.29 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +0.69. Hoy cada libre llegó a tener abiertos US$ 3.238 en promedio y la que más, US$ 177.000.
Las 10 libres elegidas llevan US$ +12.23 cada una; las monedas libres elegidas igual, US$ -1.53.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.16 | -0.55 | 6 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.35 | -0.33 | 7 | 5 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.67 | -0.04 | 6 | 3 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +3.27 | +1.69 | 6 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.33 | -0.01 | 10 | 6 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.41 | -0.97 | 8 | 6 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.03 | +0.03 | 6 | 6 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.60 | -1.06 | 5 | 4 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.66 | -1.23 | 23 | 7 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.03 | -0.03 | 4 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.15 | -0.07 | 3 | 3 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -0.30 | -0.24 | 3 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.53 | +0.79 | 17 | 5 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.86 | +0.57 | 21 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.08 | -1.02 | 3 | 3 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.09 | -0.41 | 10 | 8 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.48 | -0.76 | 5 | 7 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.46 | -0.28 | 31 | 16 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +0.17 | +0.36 | 25 | 11 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +3.44 | +3.13 | 7 | 2 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.49 | +0.79 | 38 | 18 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.49 | +0.79 | 38 | 18 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.87 | -0.07 | 11 | 6 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -3.08 | -1.24 | 5 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -1.88 | -0.36 | 11 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | -0.04 | +0.03 | 2 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | -0.35 | -0.09 | 16 | 8 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.09 | +0.09 | 13 | 6 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -0.43 | -0.41 | 10 | 8 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -2.79 | -1.25 | 6 | 2 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +1.53 | +1.20 | 54 | 16 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +1.78 | +2.28 | 66 | 19 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.38 | +0.78 | 4 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -1.75 | -0.64 | 5 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +4.45 | +3.36 | 48 | 12 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -2.11 | -1.21 | 14 | 4 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +2.00 | +4.82 | 16 | 10 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -15.54 | -15.53 | 25 | 21 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -25.16 | -16.94 | 19 | 16 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +5.76 | +4.22 | 16 | 11 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +25.79 | +17.53 | 81 | 30 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | +22.50 | +1.25 | 101 | 66 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +30.32 | +29.21 | 69 | 22 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +17.47 | +3.30 | 101 | 53 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +58.10 | +75.07 | 194 | 59 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.09 | +0.98 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 50 % de 506 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| tendencia, precio a más de 1.5 del VWAP | a la baja | 3 | 100 % | 47.4 % | -3.0 | +42.0 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 24 | 67 % | 48.0 % | -1.3 | +11.3 |
| 6 de 7 temporalidades de acuerdo | a la baja | 6 | 83 % | 46.1 % | -5.5 | +37.8 |
| rompe el extremo del día con volumen 2.5 | a la baja | 2 | 100 % | 46.6 % | -2.2 | +11.4 |
| impulso de 30 min mayor que 2.0 | a la baja | 8 | 75 % | 47.6 % | -0.8 | +28.2 |
| impulso de 60 min mayor que 2.0 | a la baja | 8 | 75 % | 47.1 % | -2.1 | +18.9 |
| vela grande con volumen 2.0 | a la baja | 2 | 100 % | 47.4 % | -2.5 | +18.7 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 28 | 61 % | 48.4 % | -1.3 | +11.7 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 1 | 100 % | 48.5 % | +0.5 | +72.2 |
| rompe el extremo del día con volumen 1.0 | al alza | 1 | 100 % | 50.2 % | +1.3 | +3.0 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 4 | 75 % | 48.1 % | +0.5 | +15.9 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 1 | 100 % | 49.7 % | +6.6 | +72.2 |
| impulso de 120 min mayor que 1.0 | al alza | 1 | 0 % | 49.3 % | +0.2 | -18.5 |
| 6 de 7 temporalidades de acuerdo | al alza | 1 | 0 % | 49.9 % | +0.8 | -3.7 |
| vela grande con volumen 3.0 | al alza | 2 | 0 % | 49.5 % | +2.2 | -7.5 |
| lejos de su apertura, 1.5 | al alza | 6 | 17 % | 49.4 % | +1.4 | -14.6 |
| 3 de 6 lecturas juntas | al alza | 6 | 17 % | 49.5 % | +0.9 | -15.0 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 9 | 22 % | 49.3 % | +0.5 | -11.5 |
| vela grande con volumen 2.0 | al alza | 3 | 0 % | 50.6 % | +2.7 | -11.2 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 15 | 27 % | 49.3 % | +0.3 | -12.8 |
| 4 de 7 temporalidades de acuerdo | al alza | 15 | 27 % | 49.5 % | +0.1 | -16.4 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 7 | 14 % | 49.7 % | +4.1 | -4.6 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 10 | 20 % | 50.3 % | +4.1 | -11.8 |
| SPY se movió 1.5 y este aún no | a la baja | 4 | 0 % | 50.0 % | -2.0 | -43.5 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
