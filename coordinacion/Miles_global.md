# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 31-12 12:00 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

2.533 cuentas operaron en 2 sesiones. Va ganando el 40 % de los caminos con razones y el 33 % de las que tiran una moneda. Las 20 elegidas van US$ -0.48 por cada 1.000; las monedas elegidas igual, US$ +1.63; SPY, US$ -20.23.

Hoy: 19.134 operaciones nuevas. Con las que venían de sesiones anteriores, 29.861 siguen abiertas, hasta 167 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1459, US$ +14.90: va en contra de «impulso de 60 min mayor que 1.0»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +20.91.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.48; quitando lo que les dio SPY, US$ -1.05.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 23.070 operaciones y dejan -30.61 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -9.53. Hoy cada libre llegó a tener abiertos US$ 3.019 en promedio y la que más, US$ 221.800.
Las 5 libres elegidas llevan US$ -7.31 cada una; las monedas libres elegidas igual, US$ +0.59.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.61 | -0.23 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.19 | +0.00 | 2 | 0 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.23 | +0.25 | 2 | 2 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.17 | +0.00 | 0 | 0 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -5.53 | -9.74 | 4 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | +2.51 | +3.57 | 4 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -2.80 | -1.30 | 11 | 6 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -1.94 | -1.16 | 8 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | +0.78 | +0.81 | 2 | 2 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.80 | -1.80 | 4 | 3 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -2.18 | -0.83 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -1.03 | +0.00 | 3 | 0 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -56.02 | -25.01 | 34 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | +22.69 | +42.26 | 58 | 18 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 61 % de 757 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| 4 de 7 temporalidades de acuerdo | a la baja | 26 | 85 % | 49.3 % | -0.3 | +32.5 |
| lejos de su apertura, 1.5 | a la baja | 22 | 86 % | 48.9 % | -0.2 | +20.5 |
| lejos de su apertura, 1.0 | a la baja | 28 | 82 % | 48.9 % | +0.2 | +24.3 |
| SPY se movió 1.0 y este aún no | a la baja | 20 | 85 % | 50.2 % | +0.0 | +19.7 |
| impulso de 30 min mayor que 1.0 | a la baja | 23 | 83 % | 48.6 % | -0.1 | +23.6 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 8 | 100 % | 48.7 % | -0.5 | +22.1 |
| SPY se movió 1.5 y este aún no | a la baja | 7 | 100 % | 50.0 % | -0.4 | +20.4 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 30 | 73 % | 48.8 % | +0.1 | +23.1 |
| 3 de 6 lecturas juntas | a la baja | 23 | 74 % | 48.7 % | +0.2 | +20.4 |
| 5 de 7 temporalidades de acuerdo | a la baja | 20 | 75 % | 49.4 % | -0.1 | +31.7 |
| impulso de 60 min mayor que 1.0 | a la baja | 22 | 73 % | 48.6 % | +0.2 | +17.6 |
| 6 de 7 temporalidades de acuerdo | a la baja | 8 | 88 % | 50.2 % | +0.5 | +29.4 |
| impulso de 120 min mayor que 2.0 | a la baja | 10 | 30 % | 47.7 % | -0.3 | -8.9 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 5 | 20 % | 50.1 % | +0.5 | -16.2 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 8 | 25 % | 49.9 % | +0.4 | -13.4 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 8 | 25 % | 50.0 % | +0.7 | -13.4 |
| impulso de 30 min mayor que 2.0 | al alza | 2 | 0 % | 49.7 % | +0.6 | -46.4 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 16 | 31 % | 49.5 % | -0.2 | -29.7 |
| 4 de 7 temporalidades de acuerdo | al alza | 21 | 33 % | 50.2 % | -0.3 | -10.9 |
| salto de apertura mayor que 0.5 | al alza | 12 | 25 % | 50.1 % | -0.3 | -19.8 |
| lejos de su apertura, 2.0 | al alza | 7 | 14 % | 49.2 % | -0.1 | -18.0 |
| salto de apertura mayor que 1.0 | al alza | 10 | 20 % | 50.3 % | -0.3 | -21.5 |
| lejos de su apertura, 1.0 | al alza | 12 | 17 % | 49.7 % | -0.1 | -39.4 |
| lejos de su apertura, 1.5 | al alza | 9 | 11 % | 49.6 % | +0.2 | -33.6 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
