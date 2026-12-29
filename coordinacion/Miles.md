# Miles de cuentas en la bolsa · 29-12 12:00 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

2.453 cuentas operaron en 1 sesion. Va ganando el 45 % de los caminos con razones y el 42 % de las que tiran una moneda. Las 40 elegidas van US$ -0.11 por cada 1.000; las monedas elegidas igual, US$ -0.14; SPY, US$ -2.84.

Hoy: 16.080 operaciones nuevas. Con las que venían de sesiones anteriores, 37.695 siguen abiertas, hasta 128 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-2179, US$ +4.24: va en contra de «de los más fuertes o débiles frente a SPY, 1.0»; todo el día; tecnología; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +3.14.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.11; quitando lo que les dio SPY, US$ -0.17.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 4.144 operaciones y dejan -21.42 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -9.03. Hoy cada libre llegó a tener abiertos US$ 1.254 en promedio y la que más, US$ 110.800.
Las 10 libres elegidas llevan US$ -0.05 cada una; las monedas libres elegidas igual, US$ -0.73.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.05 | +0.05 | 1 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.02 | +0.02 | 2 | 2 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.05 | +0.05 | 1 | 2 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +0.59 | +0.59 | 1 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.29 | -0.29 | 5 | 7 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.09 | -0.09 | 0 | 1 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.18 | -0.18 | 0 | 1 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.20 | -0.20 | 4 | 3 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.21 | +0.21 | 1 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.21 | -0.21 | 1 | 1 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.01 | +0.01 | 2 | 2 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.07 | -0.07 | 0 | 2 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.17 | +0.17 | 2 | 11 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.61 | -0.61 | 0 | 13 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.33 | +0.33 | 2 | 8 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.10 | -0.10 | 6 | 5 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +0.36 | +0.36 | 2 | 8 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +0.36 | +0.36 | 2 | 8 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.28 | -0.28 | 0 | 3 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.22 | -1.22 | 0 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.76 | -0.76 | 4 | 3 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | -0.03 | -0.03 | 1 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | -0.09 | -0.09 | 0 | 3 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.02 | +0.02 | 2 | 2 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -0.64 | -0.64 | 0 | 1 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.05 | +0.05 | 4 | 3 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.32 | -0.32 | 4 | 4 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.81 | -0.81 | 2 | 1 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -0.69 | -0.69 | 1 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.38 | +0.38 | 7 | 9 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.45 | -0.45 | 3 | 2 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -2.00 | -2.00 | 4 | 2 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +0.30 | +0.30 | 4 | 4 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -1.31 | -1.31 | 0 | 2 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.03 | +1.03 | 1 | 1 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +0.29 | +0.29 | 5 | 5 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | +7.11 | +7.11 | 5 | 21 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | -3.78 | -3.78 | 28 | 15 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +6.88 | +6.88 | 5 | 21 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -9.14 | -9.14 | 8 | 10 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +0.13 | +0.13 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 27 % de 56 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| de los más fuertes o débiles frente a SPY, 1.0 | a la baja | 1 | 100 % | 49.6 % | -1.4 | +9.1 |
| 6 de 7 temporalidades de acuerdo | a la baja | 1 | 100 % | 46.1 % | -5.5 | +60.1 |
| lejos de su apertura, 1.0 | a la baja | 2 | 50 % | 48.7 % | -0.9 | +25.8 |
| lejos de su apertura, 1.5 | a la baja | 2 | 50 % | 48.2 % | -1.2 | +25.8 |
| lejos de su apertura, 2.0 | a la baja | 2 | 50 % | 48.2 % | -2.1 | +25.8 |
| 5 de 7 temporalidades de acuerdo | a la baja | 2 | 50 % | 47.5 % | -4.0 | +26.2 |
| 3 de 6 lecturas juntas | a la baja | 2 | 50 % | 47.8 % | -1.7 | +24.5 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 5 | 40 % | 48.4 % | -1.3 | +10.4 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 3 | 33 % | 48.0 % | -1.3 | +14.2 |
| de los más fuertes o débiles frente a SPY, 0.5 | a la baja | 3 | 33 % | 49.4 % | -1.7 | -2.2 |
| 4 de 7 temporalidades de acuerdo | a la baja | 3 | 33 % | 48.8 % | -1.5 | +14.7 |
| lejos de su apertura, 1.0 | al alza | 6 | 33 % | 49.8 % | +1.0 | +0.2 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 1 | 0 % | 49.3 % | +0.5 | -93.0 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 1 | 0 % | 49.3 % | -2.8 | -8.4 |
| salto de apertura mayor que 0.5 | a la baja | 1 | 0 % | 49.1 % | -1.3 | -7.6 |
| salto de apertura mayor que 1.0 | a la baja | 1 | 0 % | 50.1 % | -2.1 | -7.6 |
| lejos de su apertura, 1.5 | al alza | 1 | 0 % | 49.4 % | +1.4 | -9.8 |
| 5 de 7 temporalidades de acuerdo | al alza | 1 | 0 % | 49.2 % | -0.1 | -81.9 |
| 4 de 6 lecturas juntas | a la baja | 1 | 0 % | 48.5 % | -1.2 | -8.4 |
| 4 de 7 temporalidades de acuerdo | al alza | 5 | 20 % | 49.5 % | +0.1 | -21.1 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 2 | 0 % | 49.7 % | +4.1 | -13.1 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 3 | 0 % | 49.3 % | +0.3 | -44.6 |
| 3 de 6 lecturas juntas | al alza | 3 | 0 % | 49.5 % | +0.9 | -39.8 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 4 | 0 % | 50.3 % | +4.1 | -34.3 |

Van 1 sesiones en vivo. Antes de 60 no se concluye nada.
