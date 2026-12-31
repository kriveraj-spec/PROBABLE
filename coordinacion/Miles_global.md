# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 31-12 12:25 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

2.540 cuentas operaron en 2 sesiones. Va ganando el 42 % de los caminos con razones y el 33 % de las que tiran una moneda. Las 20 elegidas van US$ -0.46 por cada 1.000; las monedas elegidas igual, US$ +1.57; SPY, US$ -20.78.

Hoy: 22.027 operaciones nuevas. Con las que venían de sesiones anteriores, 31.381 siguen abiertas, hasta 172 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1459, US$ +14.30: va en contra de «impulso de 60 min mayor que 1.0»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +20.36.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.46; quitando lo que les dio SPY, US$ -1.05.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 24.273 operaciones y dejan -27.27 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -7.99. Hoy cada libre llegó a tener abiertos US$ 3.157 en promedio y la que más, US$ 226.600.
Las 5 libres elegidas llevan US$ -7.10 cada una; las monedas libres elegidas igual, US$ +0.44.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.66 | -0.29 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.19 | +0.00 | 2 | 0 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.23 | +0.25 | 2 | 2 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.17 | +0.00 | 0 | 0 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -5.18 | -9.39 | 4 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | +2.65 | +3.71 | 4 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -2.99 | -1.48 | 11 | 6 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -2.06 | -1.28 | 8 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | +0.85 | +0.88 | 2 | 2 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.76 | -1.76 | 4 | 3 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -2.39 | -1.03 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -1.03 | +0.00 | 3 | 0 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -56.81 | -25.80 | 34 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | +24.71 | +44.27 | 58 | 18 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 58 % de 889 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| impulso de 30 min mayor que 1.0 | a la baja | 34 | 85 % | 48.6 % | -0.1 | +20.9 |
| lejos de su apertura, 1.5 | a la baja | 24 | 88 % | 48.9 % | -0.2 | +20.5 |
| 4 de 7 temporalidades de acuerdo | a la baja | 27 | 85 % | 49.3 % | -0.3 | +31.6 |
| lejos de su apertura, 1.0 | a la baja | 30 | 83 % | 48.9 % | +0.2 | +24.1 |
| SPY se movió 1.0 y este aún no | a la baja | 20 | 85 % | 50.2 % | +0.0 | +19.7 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 9 | 100 % | 48.7 % | -0.5 | +20.4 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 33 | 76 % | 48.8 % | +0.1 | +23.5 |
| SPY se movió 1.5 y este aún no | a la baja | 7 | 100 % | 50.0 % | -0.4 | +20.4 |
| 4 de 6 lecturas juntas | a la baja | 13 | 85 % | 48.0 % | -0.1 | +25.4 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 24 | 75 % | 48.5 % | +0.1 | +27.0 |
| 3 de 6 lecturas juntas | a la baja | 24 | 75 % | 48.7 % | +0.2 | +19.8 |
| 5 de 7 temporalidades de acuerdo | a la baja | 21 | 76 % | 49.4 % | -0.1 | +30.5 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 9 | 22 % | 50.0 % | +0.7 | -16.5 |
| 4 de 7 temporalidades de acuerdo | al alza | 22 | 32 % | 50.2 % | -0.3 | -11.5 |
| tendencia, precio a más de 1.0 del VWAP | al alza | 3 | 0 % | 49.4 % | +0.2 | -46.8 |
| salto de apertura mayor que 0.5 | al alza | 12 | 25 % | 50.1 % | -0.3 | -19.8 |
| salto de apertura mayor que 1.0 | al alza | 10 | 20 % | 50.3 % | -0.3 | -21.5 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 8 | 12 % | 50.1 % | +0.5 | -23.6 |
| impulso de 30 min mayor que 2.0 | al alza | 5 | 0 % | 49.7 % | +0.6 | -44.6 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 23 | 26 % | 49.5 % | -0.2 | -29.9 |
| lejos de su apertura, 2.0 | al alza | 10 | 10 % | 49.2 % | -0.1 | -25.1 |
| impulso de 30 min mayor que 1.0 | al alza | 25 | 24 % | 49.5 % | -0.1 | -23.6 |
| lejos de su apertura, 1.5 | al alza | 11 | 9 % | 49.6 % | +0.2 | -34.1 |
| lejos de su apertura, 1.0 | al alza | 17 | 12 % | 49.7 % | -0.1 | -37.6 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
