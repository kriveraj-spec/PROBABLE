# Miles de cuentas en la bolsa · 29-12 12:50 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

2.663 cuentas operaron en 1 sesion. Va ganando el 44 % de los caminos con razones y el 41 % de las que tiran una moneda. Las 40 elegidas van US$ -0.26 por cada 1.000; las monedas elegidas igual, US$ -0.29; SPY, US$ -3.61.

Hoy: 21.257 operaciones nuevas. Con las que venían de sesiones anteriores, 41.205 siguen abiertas, hasta 138 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-0686, US$ +3.79: sigue «lejos de su apertura, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +3.80.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.26; quitando lo que les dio SPY, US$ -0.33.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 5.632 operaciones y dejan -21.12 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -8.71. Hoy cada libre llegó a tener abiertos US$ 1.379 en promedio y la que más, US$ 117.600.
Las 10 libres elegidas llevan US$ -2.05 cada una; las monedas libres elegidas igual, US$ -0.69.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.72 | -0.72 | 2 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.16 | +0.16 | 2 | 2 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -0.72 | -0.72 | 2 | 2 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | -0.10 | -0.10 | 2 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.09 | -0.09 | 5 | 7 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.10 | -0.10 | 3 | 3 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.20 | -0.20 | 3 | 3 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.16 | -0.16 | 5 | 4 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.03 | -0.03 | 1 | 1 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.46 | +0.46 | 1 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.39 | -0.39 | 3 | 2 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.05 | +0.05 | 5 | 5 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.26 | -0.26 | 0 | 2 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.31 | +0.31 | 2 | 11 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.15 | -1.15 | 0 | 13 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -0.15 | -0.15 | 6 | 10 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +0.07 | +0.07 | 6 | 5 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.16 | -0.16 | 2 | 1 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.18 | -0.18 | 6 | 11 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.18 | -0.18 | 6 | 11 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.66 | -0.66 | 0 | 3 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.40 | -1.40 | 1 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.81 | -0.81 | 4 | 3 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.08 | +0.08 | 1 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | -0.20 | -0.20 | 0 | 3 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.12 | +0.12 | 2 | 2 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -1.22 | -1.22 | 0 | 1 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.06 | +0.06 | 9 | 5 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.55 | -0.55 | 12 | 7 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.52 | -0.52 | 2 | 1 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -1.11 | -1.11 | 2 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.38 | -0.38 | 17 | 11 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.44 | -0.44 | 4 | 3 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -1.28 | -1.28 | 4 | 2 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.32 | +1.32 | 4 | 4 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -1.64 | -1.64 | 9 | 9 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.04 | +1.04 | 1 | 1 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.20 | +1.20 | 13 | 13 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | -2.24 | -2.24 | 16 | 29 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +1.61 | +1.61 | 28 | 15 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -4.83 | -4.83 | 16 | 28 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -16.15 | -16.15 | 31 | 19 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +0.46 | +0.46 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 37 % de 123 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 2 | 100 % | 48.1 % | +0.5 | +21.3 |
| impulso de 60 min mayor que 1.0 | a la baja | 2 | 100 % | 48.8 % | +0.0 | +21.1 |
| SPY se movió 1.0 y este aún no | a la baja | 8 | 75 % | 49.9 % | -1.1 | +25.7 |
| rompe el extremo del día con volumen 1.0 | al alza | 1 | 100 % | 50.2 % | +1.3 | +3.0 |
| rompe el extremo del día con volumen 1.5 | a la baja | 1 | 100 % | 47.2 % | -1.0 | +8.7 |
| de los más fuertes o débiles frente a SPY, 1.0 | a la baja | 1 | 100 % | 49.6 % | -1.4 | +9.1 |
| impulso de 30 min mayor que 2.0 | a la baja | 1 | 100 % | 47.6 % | -0.8 | +8.7 |
| impulso de 60 min mayor que 2.0 | a la baja | 1 | 100 % | 47.1 % | -2.1 | +21.1 |
| 6 de 7 temporalidades de acuerdo | a la baja | 1 | 100 % | 46.1 % | -5.5 | +60.1 |
| tendencia, precio a más de 1.0 del VWAP | a la baja | 2 | 50 % | 47.4 % | -2.0 | +12.1 |
| rompe el extremo del día con volumen 1.0 | a la baja | 2 | 50 % | 47.5 % | -0.7 | -12.6 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 6 | 50 % | 48.0 % | -0.6 | +3.7 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 1 | 0 % | 49.3 % | -2.8 | -8.4 |
| salto de apertura mayor que 0.5 | a la baja | 1 | 0 % | 49.1 % | -1.3 | -7.6 |
| salto de apertura mayor que 1.0 | a la baja | 1 | 0 % | 50.1 % | -2.1 | -7.6 |
| lejos de su apertura, 1.5 | al alza | 2 | 0 % | 49.4 % | +1.4 | -33.2 |
| 5 de 7 temporalidades de acuerdo | al alza | 2 | 0 % | 49.2 % | -0.1 | -45.6 |
| 4 de 6 lecturas juntas | al alza | 2 | 0 % | 49.3 % | +1.4 | -25.6 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 6 | 17 % | 49.3 % | +0.3 | -24.8 |
| 4 de 7 temporalidades de acuerdo | al alza | 9 | 22 % | 49.5 % | +0.1 | -26.2 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 3 | 0 % | 49.3 % | +0.5 | -48.1 |
| 3 de 6 lecturas juntas | al alza | 4 | 0 % | 49.5 % | +0.9 | -40.3 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 5 | 0 % | 49.7 % | +4.1 | -20.7 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 6 | 0 % | 50.3 % | +4.1 | -28.4 |

Van 1 sesiones en vivo. Antes de 60 no se concluye nada.
