# Miles de cuentas en la bolsa · 31-12 15:30 de Lima (simulación)

Generado por `herramientas/miles.py`. 4.000 caminos distintos y 1.000 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 1.500 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC1.md)).

4.884 cuentas operaron en 3 sesiones. Va ganando el 48 % de los caminos con razones y el 36 % de las que tiran una moneda. Las 40 elegidas van US$ -2.56 por cada 1.000; las monedas elegidas igual, US$ -0.61; SPY, US$ -20.70.

Hoy: 59.898 operaciones nuevas. Con las que venían de sesiones anteriores, 63.861 siguen abiertas, hasta 207 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-2500, US$ +25.98: va en contra de «última hora y media, el día va 0.5»; tarde; oro, bonos y cobre; sale al cierre de pasado mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +24.39.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 40 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -2.56; quitando lo que les dio SPY, US$ -2.97.

## ¿Conviene entrar todas las veces que quiera?

Las 1.000 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 61.990 operaciones y dejan -20.14 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -8.82. Hoy cada libre llegó a tener abiertos US$ 3.273 en promedio y la que más, US$ 172.900.
Las 10 libres elegidas llevan US$ -65.47 cada una; las monedas libres elegidas igual, US$ +1.46.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -12.53 | -12.96 | 9 | 2 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +0.64 | +0.96 | 8 | 3 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | -11.44 | -12.37 | 9 | 3 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | -15.00 | -18.56 | 9 | 2 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.32 | +0.68 | 12 | 5 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -0.86 | +0.55 | 17 | 5 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.67 | +0.64 | 6 | 6 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.09 | +0.51 | 11 | 4 |
| camino-2006 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.03 | +2.57 | 37 | 9 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +2.45 | +2.30 | 4 | 1 |
| camino-1242 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | +0.32 | +0.46 | 8 | 5 |
| camino-2319 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +0.98 | +1.36 | 5 | 2 |
| camino-1900 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +1.33 | +0.51 | 27 | 5 |
| camino-2118 | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -12.59 | -13.58 | 45 | 6 |
| camino-3222 | sigue «rompe el extremo del día con volumen 2.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0555 | sigue «6 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -0.62 | +0.40 | 6 | 6 |
| camino-2180 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 6 a la vez por mercado | -0.08 | -0.11 | 13 | 5 |
| camino-3210 | sigue «6 de 7 temporalidades de acuerdo»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.20 | +0.26 | 9 | 9 |
| camino-1609 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -11.02 | -11.68 | 40 | 15 |
| camino-3870 | sigue «3 de 6 lecturas juntas»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | +2.29 | +2.01 | 36 | 9 |
| camino-0115 | sigue «rompe el extremo del día con volumen 1.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +5.14 | +1.28 | 10 | 2 |
| camino-0661 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -11.94 | -13.60 | 47 | 8 |
| camino-3906 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -11.94 | -13.60 | 47 | 8 |
| camino-3519 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | +2.05 | +2.72 | 17 | 9 |
| camino-2733 | sigue «rompe el extremo del día con volumen 1.5»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | -1.40 | +1.59 | 7 | 4 |
| camino-2471 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado | +0.41 | +2.21 | 20 | 6 |
| camino-1899 | sigue «rompe el extremo del día con volumen 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.34 | +0.36 | 4 | 2 |
| camino-3627 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +1.02 | +1.28 | 23 | 12 |
| camino-2822 | sigue «lejos de su apertura, 1.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +1.56 | +1.35 | 25 | 7 |
| camino-0608 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -1.88 | -1.51 | 11 | 6 |
| camino-2756 | sigue «5 de 7 temporalidades de acuerdo»; tarde; tecnología; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +2.27 | +4.71 | 9 | 3 |
| camino-1093 | va en contra de «rebote desde 1.5 del VWAP»; tarde; índices; sale a las 2 h; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0278 | sigue «3 de 6 lecturas juntas»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -8.61 | -10.41 | 94 | 16 |
| camino-0985 | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +6.94 | +4.82 | 104 | 23 |
| camino-0174 | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +1.54 | +1.75 | 8 | 2 |
| camino-3258 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | -23.52 | -21.84 | 9 | 2 |
| camino-1955 | sigue «5 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | -9.42 | -14.22 | 72 | 13 |
| camino-2902 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +1.30 | +3.23 | 23 | 5 |
| camino-1344 | sigue «rompe el rango de la primera media hora con volumen 1.5»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0174-libre | sigue «4 de 6 lecturas juntas»; mañana; tecnología; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +14.47 | +11.51 | 37 | 12 |
| camino-0573-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -7.37 | +8.02 | 27 | 5 |
| camino-0571-libre | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -13.73 | +11.47 | 38 | 12 |
| camino-0367-libre | sigue «impulso de 60 min mayor que 1.0»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +21.94 | +15.43 | 41 | 14 |
| camino-0026-libre | sigue «lejos de su apertura, 2.0»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -357.50 | -386.06 | 239 | 30 |
| camino-0695-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; entra todas las veces que quiera | -311.58 | -339.13 | 124 | 53 |
| camino-0952-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mañana; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; entra todas las veces que quiera | +65.82 | +35.37 | 124 | 32 |
| camino-0876-libre | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | -324.14 | -346.93 | 124 | 53 |
| camino-0985-libre | sigue «tendencia, precio a más de 0.25 del VWAP»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +256.33 | +186.31 | 292 | 71 |
| camino-0353-libre | va en contra de «rebote desde 1.5 del VWAP»; todo el día; tecnología; sale stop 1, objetivo 2, o pasado mañana; entra todas las veces que quiera | +1.03 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 48 % de 858 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| vela grande con volumen 2.0 | a la baja | 5 | 100 % | 47.4 % | -2.5 | +18.5 |
| 6 de 7 temporalidades de acuerdo | a la baja | 8 | 88 % | 46.1 % | -5.5 | +32.2 |
| SPY se movió 1.5 y este aún no | al alza | 7 | 86 % | 50.4 % | -0.2 | +27.5 |
| vela grande con volumen 3.0 | a la baja | 3 | 100 % | 47.5 % | -2.2 | +22.0 |
| SPY se movió 1.0 y este aún no | al alza | 9 | 78 % | 50.4 % | -0.5 | +28.7 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 6 | 83 % | 48.1 % | +0.5 | +14.7 |
| rompe el extremo del día con volumen 2.5 | a la baja | 5 | 80 % | 46.6 % | -2.2 | +9.2 |
| rompe el extremo del día con volumen 1.5 | a la baja | 17 | 65 % | 47.2 % | -1.0 | +7.9 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 7 | 71 % | 47.4 % | -3.0 | +19.7 |
| SPY se movió 1.0 y este aún no | a la baja | 28 | 61 % | 49.9 % | -1.1 | -0.2 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 1 | 100 % | 48.5 % | +0.5 | +72.2 |
| salto de apertura mayor que 0.5 | a la baja | 4 | 75 % | 49.1 % | -1.3 | +12.1 |
| lejos de su apertura, 1.0 | al alza | 15 | 33 % | 49.8 % | +1.0 | -4.3 |
| impulso de 120 min mayor que 1.0 | al alza | 2 | 0 % | 49.3 % | +0.2 | -24.8 |
| salto de apertura mayor que 1.0 | al alza | 2 | 0 % | 50.8 % | +0.4 | -40.7 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 14 | 29 % | 50.3 % | +4.1 | -3.9 |
| rompe el rango de la primera media hora con volumen 0.0 | al alza | 6 | 17 % | 50.1 % | +1.0 | -25.7 |
| vela grande con volumen 2.0 | al alza | 9 | 22 % | 50.6 % | +2.7 | -15.2 |
| 4 de 7 temporalidades de acuerdo | al alza | 17 | 29 % | 49.5 % | +0.1 | -5.6 |
| lejos de su apertura, 1.5 | al alza | 7 | 14 % | 49.4 % | +1.4 | -23.0 |
| vela grande con volumen 3.0 | al alza | 7 | 14 % | 49.5 % | +2.2 | -22.4 |
| 3 de 6 lecturas juntas | al alza | 7 | 14 % | 49.5 % | +0.9 | -14.3 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 12 | 17 % | 49.3 % | +0.5 | -20.0 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 18 | 22 % | 49.3 % | +0.3 | -18.3 |

Van 3 sesiones en vivo. Antes de 60 no se concluye nada.
