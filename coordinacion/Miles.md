# Miles de cuentas en la bolsa · 30-12 11:05 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

3.913 cuentas operaron en 2 sesiones. Va ganando el 53 % de los caminos con razones y el 38 % de las que tiran una moneda. Las 40 elegidas van US$ -0.14 por cada 1.000; las monedas elegidas igual, US$ -0.68; SPY, US$ -7.04.

Hoy: 17.711 operaciones nuevas. Con las que venían de sesiones anteriores, 41.117 siguen abiertas, hasta 153 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-2179, US$ +8.41: va en contra de «de los más fuertes o débiles frente a SPY, 1.0»; todo el día; tecnología; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +9.66.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.14; quitando lo que les dio SPY, US$ -0.28.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 17.016 operaciones y dejan +0.13 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -0.64. Hoy cada libre llegó a tener abiertos US$ 1.503 en promedio y la que más, US$ 122.900.
Las 10 libres elegidas llevan US$ +7.42 cada una; las monedas libres elegidas igual, US$ -0.99.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.52 | -0.19 | 2 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.37 | -0.35 | 7 | 5 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.57 | -0.14 | 2 | 2 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +2.20 | +0.61 | 2 | 1 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.40 | -0.08 | 10 | 6 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.40 | -0.95 | 6 | 6 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.57 | -1.04 | 3 | 3 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.07 | -0.64 | 12 | 7 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.13 | -0.13 | 3 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.14 | -0.06 | 1 | 1 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -0.06 | +0.00 | 3 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.10 | +0.16 | 6 | 3 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.52 | +0.24 | 6 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.49 | -0.43 | 0 | 2 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.60 | +0.10 | 9 | 7 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.12 | -0.39 | 0 | 7 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.68 | -0.06 | 10 | 10 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.28 | -0.09 | 19 | 10 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +2.25 | +1.95 | 3 | 1 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.16 | +0.46 | 14 | 10 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.16 | +0.46 | 14 | 10 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.38 | +0.41 | 5 | 3 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -2.30 | -0.47 | 1 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -1.93 | -0.41 | 10 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | -0.26 | -0.19 | 1 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | -0.06 | +0.20 | 6 | 4 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -0.36 | -0.34 | 9 | 7 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -2.54 | -1.00 | 3 | 2 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.84 | +0.51 | 14 | 10 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +1.04 | +1.54 | 26 | 12 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -1.03 | +0.13 | 4 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -2.30 | -1.19 | 2 | 1 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +3.04 | +1.95 | 24 | 8 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.72 | -0.82 | 7 | 4 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -2.57 | +0.26 | 11 | 5 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -4.02 | -4.01 | 22 | 18 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -25.14 | -16.92 | 16 | 16 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.39 | -0.15 | 9 | 6 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +16.17 | +7.92 | 28 | 28 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | +25.43 | +4.19 | 37 | 43 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +11.68 | +10.56 | 55 | 22 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +12.94 | -1.24 | 37 | 42 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +37.31 | +54.29 | 71 | 34 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.05 | +0.94 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 45 % de 211 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| rompe el extremo del día con volumen 1.5 | a la baja | 3 | 100 % | 47.2 % | -1.0 | +17.8 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 12 | 75 % | 48.0 % | -0.6 | +17.0 |
| SPY se movió 1.0 y este aún no | a la baja | 9 | 78 % | 49.9 % | -1.1 | +24.1 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 10 | 70 % | 48.0 % | -1.3 | +17.2 |
| rompe el extremo del día con volumen 1.0 | al alza | 1 | 100 % | 50.2 % | +1.3 | +3.0 |
| impulso de 30 min mayor que 2.0 | a la baja | 1 | 100 % | 47.6 % | -0.8 | +8.7 |
| impulso de 60 min mayor que 2.0 | a la baja | 1 | 100 % | 47.1 % | -2.1 | +21.1 |
| impulso de 120 min mayor que 2.0 | a la baja | 1 | 100 % | 46.2 % | -1.9 | +20.8 |
| 3 de 6 lecturas juntas | a la baja | 4 | 75 % | 47.8 % | -1.7 | +21.7 |
| rompe el extremo del día con volumen 1.0 | a la baja | 8 | 62 % | 47.5 % | -0.7 | -0.5 |
| 4 de 7 temporalidades de acuerdo | a la baja | 10 | 60 % | 48.8 % | -1.5 | +18.3 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 3 | 67 % | 48.1 % | +0.5 | +12.4 |
| salto de apertura mayor que 1.0 | a la baja | 1 | 0 % | 50.1 % | -2.1 | -7.6 |
| vela grande con volumen 2.0 | al alza | 1 | 0 % | 50.6 % | +2.7 | -8.4 |
| vela grande con volumen 3.0 | al alza | 1 | 0 % | 49.5 % | +2.2 | -7.7 |
| 5 de 7 temporalidades de acuerdo | al alza | 4 | 25 % | 49.2 % | -0.1 | -18.9 |
| lejos de su apertura, 1.5 | al alza | 2 | 0 % | 49.4 % | +1.4 | -33.2 |
| 4 de 6 lecturas juntas | al alza | 2 | 0 % | 49.3 % | +1.4 | -25.6 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 3 | 0 % | 49.3 % | +0.5 | -48.1 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 7 | 14 % | 49.3 % | +0.3 | -22.9 |
| 4 de 7 temporalidades de acuerdo | al alza | 10 | 20 % | 49.5 % | +0.1 | -26.3 |
| 3 de 6 lecturas juntas | al alza | 4 | 0 % | 49.5 % | +0.9 | -40.3 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 5 | 0 % | 49.7 % | +4.1 | -20.7 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 6 | 0 % | 50.3 % | +4.1 | -28.4 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
