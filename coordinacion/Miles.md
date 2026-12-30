# Miles de cuentas en la bolsa · 30-12 15:05 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

4.371 cuentas operaron en 2 sesiones. Va ganando el 61 % de los caminos con razones y el 41 % de las que tiran una moneda. Las 40 elegidas van US$ +0.59 por cada 1.000; las monedas elegidas igual, US$ -0.64; SPY, US$ -14.61.

Hoy: 61.388 operaciones nuevas. Con las que venían de sesiones anteriores, 64.170 siguen abiertas, hasta 201 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1500, US$ +15.06: sigue «lejos de su apertura, 2.0»; mañana; todos; sale stop móvil 1,5, o al cierre; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +14.69.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ +0.59; quitando lo que les dio SPY, US$ +0.30.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 36.661 operaciones y dejan +14.07 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +7.65. Hoy cada libre llegó a tener abiertos US$ 3.063 en promedio y la que más, US$ 172.400.
Las 10 libres elegidas llevan US$ +27.74 cada una; las monedas libres elegidas igual, US$ -1.11.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.60 | -0.11 | 6 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.14 | +0.16 | 7 | 5 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.69 | -0.02 | 6 | 3 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +3.94 | +2.35 | 6 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.26 | +0.58 | 10 | 6 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -1.41 | -0.97 | 8 | 6 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.18 | +0.18 | 6 | 6 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.60 | -1.06 | 5 | 4 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.51 | -0.08 | 23 | 7 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +0.96 | +0.96 | 4 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.22 | -0.15 | 3 | 3 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +1.52 | +1.58 | 3 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +1.82 | +2.08 | 17 | 5 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.24 | +0.95 | 21 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.58 | -0.51 | 3 | 3 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.90 | +0.40 | 10 | 8 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.23 | -0.51 | 5 | 7 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -0.21 | -0.95 | 31 | 16 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.30 | +1.49 | 25 | 11 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +5.20 | +4.89 | 7 | 2 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.72 | +1.01 | 38 | 18 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +1.72 | +1.01 | 38 | 18 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | +0.89 | +1.68 | 11 | 6 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -2.50 | -0.66 | 5 | 2 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | -0.98 | +0.55 | 11 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.42 | +0.49 | 2 | 1 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.42 | +0.68 | 13 | 7 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.11 | +1.11 | 13 | 6 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -0.64 | -0.62 | 10 | 8 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -1.07 | +0.47 | 5 | 2 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +2.59 | +2.25 | 54 | 16 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +4.60 | +5.10 | 66 | 19 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -0.45 | +0.71 | 4 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -1.94 | -0.83 | 5 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +5.66 | +4.56 | 48 | 12 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.75 | +0.16 | 14 | 4 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +6.29 | +9.12 | 16 | 10 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -11.52 | -11.51 | 25 | 21 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -24.60 | -16.38 | 19 | 16 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +14.20 | +12.67 | 16 | 11 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +36.80 | +28.55 | 81 | 30 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | +18.06 | -3.19 | 101 | 66 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +56.69 | +55.58 | 69 | 22 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +20.75 | +6.57 | 101 | 53 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +159.30 | +176.28 | 194 | 59 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.48 | +1.37 | 0 | 1 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 51 % de 497 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| tendencia, precio a más de 1.5 del VWAP | a la baja | 3 | 100 % | 47.4 % | -3.0 | +42.0 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 24 | 67 % | 48.0 % | -1.3 | +11.3 |
| rompe el extremo del día con volumen 2.5 | a la baja | 2 | 100 % | 46.6 % | -2.2 | +11.4 |
| impulso de 30 min mayor que 2.0 | a la baja | 8 | 75 % | 47.6 % | -0.8 | +28.2 |
| impulso de 60 min mayor que 2.0 | a la baja | 8 | 75 % | 47.1 % | -2.1 | +18.9 |
| vela grande con volumen 2.0 | a la baja | 2 | 100 % | 47.4 % | -2.5 | +18.7 |
| 6 de 7 temporalidades de acuerdo | a la baja | 5 | 80 % | 46.1 % | -5.5 | +43.6 |
| rompe el extremo del día con volumen 1.5 | a la baja | 10 | 70 % | 47.2 % | -1.0 | +10.8 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 28 | 61 % | 48.4 % | -1.3 | +11.7 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 1 | 100 % | 48.5 % | +0.5 | +72.2 |
| rompe el extremo del día con volumen 1.0 | al alza | 1 | 100 % | 50.2 % | +1.3 | +3.0 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 4 | 75 % | 48.1 % | +0.5 | +15.9 |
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
