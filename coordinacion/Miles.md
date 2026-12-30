# Miles de cuentas en la bolsa · 30-12 16:00 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

4.383 cuentas operaron en 2 sesiones. Va ganando el 55 % de los caminos con razones y el 37 % de las que tiran una moneda. Las 40 elegidas van US$ +0.08 por cada 1.000; las monedas elegidas igual, US$ -0.94; SPY, US$ -12.28.

Hoy: 65.802 operaciones nuevas. Con las que venían de sesiones anteriores, 37.231 siguen abiertas, hasta 207 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1500, US$ +10.51: sigue «lejos de su apertura, 2.0»; mañana; todos; sale stop móvil 1,5, o al cierre; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +13.36.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ +0.08; quitando lo que les dio SPY, US$ -0.16.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 38.799 operaciones y dejan +1.38 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +0.34. Hoy cada libre llegó a tener abiertos US$ 3.238 en promedio y la que más, US$ 177.000.
Las 10 libres elegidas llevan US$ +14.93 cada una; las monedas libres elegidas igual, US$ -1.45.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.43 | -0.28 | 6 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.32 | -0.30 | 7 | 5 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.93 | +0.22 | 6 | 3 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +3.56 | +1.97 | 6 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.36 | -0.03 | 10 | 6 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.41 | -0.97 | 8 | 6 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.03 | +0.03 | 6 | 6 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.60 | -1.06 | 5 | 4 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.53 | -1.10 | 23 | 7 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.15 | +0.15 | 4 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.14 | -0.07 | 3 | 3 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -0.38 | -0.32 | 3 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.82 | +1.08 | 17 | 5 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.99 | +0.70 | 21 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.02 | -0.96 | 3 | 3 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.03 | -0.47 | 10 | 8 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.46 | -0.73 | 5 | 7 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.66 | -0.08 | 31 | 16 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +0.28 | +0.46 | 25 | 11 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +3.86 | +3.55 | 7 | 2 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.66 | +0.96 | 38 | 18 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.66 | +0.96 | 38 | 18 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.66 | +0.13 | 11 | 6 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -2.99 | -1.15 | 5 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -1.80 | -0.28 | 11 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | -0.02 | +0.04 | 2 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | -0.26 | -0.00 | 16 | 8 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.21 | +0.21 | 13 | 6 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -0.37 | -0.36 | 10 | 8 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -2.45 | -0.91 | 6 | 2 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +1.80 | +1.46 | 54 | 16 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +2.12 | +2.62 | 66 | 19 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.21 | +0.95 | 4 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -1.67 | -0.56 | 5 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +4.80 | +3.71 | 48 | 12 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.93 | -1.03 | 14 | 4 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +2.96 | +5.79 | 16 | 10 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -15.39 | -15.38 | 25 | 21 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -25.20 | -16.97 | 19 | 16 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +6.52 | +4.98 | 16 | 11 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +28.56 | +20.31 | 81 | 30 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | +27.54 | +6.29 | 101 | 66 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +30.45 | +29.34 | 69 | 22 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +22.79 | +8.61 | 101 | 53 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +70.02 | +86.99 | 194 | 59 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.03 | +0.91 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 49 % de 551 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| tendencia, precio a más de 1.5 del VWAP | a la baja | 3 | 100 % | 47.4 % | -3.0 | +42.0 |
| vela grande con volumen 2.0 | a la baja | 3 | 100 % | 47.4 % | -2.5 | +12.8 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 24 | 67 % | 48.0 % | -1.3 | +11.3 |
| 6 de 7 temporalidades de acuerdo | a la baja | 6 | 83 % | 46.1 % | -5.5 | +37.8 |
| rompe el extremo del día con volumen 2.5 | a la baja | 2 | 100 % | 46.6 % | -2.2 | +11.4 |
| impulso de 30 min mayor que 2.0 | a la baja | 8 | 75 % | 47.6 % | -0.8 | +28.2 |
| impulso de 60 min mayor que 2.0 | a la baja | 8 | 75 % | 47.1 % | -2.1 | +18.9 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 28 | 61 % | 48.4 % | -1.3 | +11.7 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 1 | 100 % | 48.5 % | +0.5 | +72.2 |
| rompe el extremo del día con volumen 1.0 | al alza | 1 | 100 % | 50.2 % | +1.3 | +3.0 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 4 | 75 % | 48.1 % | +0.5 | +15.9 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 1 | 100 % | 49.7 % | +6.6 | +72.2 |
| última hora y media, el día va 0.0 | a la baja | 26 | 38 % | 48.8 % | -0.1 | -4.0 |
| impulso de 120 min mayor que 1.0 | al alza | 2 | 0 % | 49.3 % | +0.2 | -24.8 |
| vela grande con volumen 3.0 | al alza | 2 | 0 % | 49.5 % | +2.2 | -7.5 |
| lejos de su apertura, 1.5 | al alza | 6 | 17 % | 49.4 % | +1.4 | -14.6 |
| 3 de 6 lecturas juntas | al alza | 6 | 17 % | 49.5 % | +0.9 | -15.0 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 9 | 22 % | 49.3 % | +0.5 | -11.5 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 15 | 27 % | 49.3 % | +0.3 | -12.8 |
| 4 de 7 temporalidades de acuerdo | al alza | 15 | 27 % | 49.5 % | +0.1 | -16.4 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 7 | 14 % | 49.7 % | +4.1 | -4.6 |
| vela grande con volumen 2.0 | al alza | 4 | 0 % | 50.6 % | +2.7 | -14.5 |
| SPY se movió 1.5 y este aún no | a la baja | 4 | 0 % | 50.0 % | -2.0 | -43.5 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 11 | 18 % | 50.3 % | +4.1 | -11.5 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
