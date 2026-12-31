# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 31-12 10:30 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

2.501 cuentas operaron en 2 sesiones. Va ganando el 39 % de los caminos con razones y el 36 % de las que tiran una moneda. Las 20 elegidas van US$ -0.54 por cada 1.000; las monedas elegidas igual, US$ +1.70; SPY, US$ -15.08.

Hoy: 6.302 operaciones nuevas. Con las que venían de sesiones anteriores, 20.886 siguen abiertas, hasta 149 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-1503, US$ +16.35: va en contra de «última hora y media, el día va 0.0»; tarde; materias primas; sale al cierre de pasado mañana; hasta 1 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +20.83.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.54; quitando lo que les dio SPY, US$ -0.96.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 17.379 operaciones y dejan -43.42 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan -13.52. Hoy cada libre llegó a tener abiertos US$ 2.292 en promedio y la que más, US$ 201.300.
Las 5 libres elegidas llevan US$ -11.17 cada una; las monedas libres elegidas igual, US$ +3.72.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.52 | -0.15 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.19 | +0.00 | 2 | 0 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.21 | +0.23 | 2 | 2 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.17 | +0.00 | 0 | 0 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | -6.28 | -10.49 | 3 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | +1.51 | +2.56 | 4 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -3.13 | -1.62 | 10 | 6 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -1.36 | -0.58 | 6 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | +0.96 | +0.99 | 2 | 2 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -1.74 | -1.74 | 4 | 3 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -1.88 | -0.53 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -1.03 | +0.00 | 3 | 0 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -66.36 | -35.35 | 27 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | +13.42 | +32.98 | 58 | 18 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 60 % de 611 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| 4 de 7 temporalidades de acuerdo | a la baja | 18 | 89 % | 49.3 % | -0.3 | +36.3 |
| impulso de 30 min mayor que 1.0 | a la baja | 23 | 83 % | 48.6 % | -0.1 | +23.6 |
| SPY se movió 1.0 y este aún no | a la baja | 17 | 82 % | 50.2 % | +0.0 | +19.3 |
| SPY se movió 1.5 y este aún no | a la baja | 7 | 100 % | 50.0 % | -0.4 | +20.4 |
| lejos de su apertura, 1.5 | a la baja | 13 | 85 % | 48.9 % | -0.2 | +22.4 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 5 | 100 % | 48.7 % | -0.5 | +23.9 |
| 3 de 6 lecturas juntas | a la baja | 20 | 75 % | 48.7 % | +0.2 | +22.6 |
| lejos de su apertura, 1.0 | a la baja | 17 | 76 % | 48.9 % | +0.2 | +26.7 |
| 5 de 7 temporalidades de acuerdo | a la baja | 14 | 79 % | 49.4 % | -0.1 | +34.2 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 22 | 73 % | 48.8 % | +0.1 | +28.4 |
| impulso de 60 min mayor que 1.0 | a la baja | 22 | 73 % | 48.6 % | +0.2 | +17.6 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 19 | 74 % | 48.5 % | +0.1 | +33.7 |
| impulso de 120 min mayor que 2.0 | a la baja | 10 | 30 % | 47.7 % | -0.3 | -8.9 |
| vela grande con volumen 2.0 | al alza | 5 | 20 % | 49.6 % | +0.2 | -7.2 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 13 | 31 % | 49.5 % | -0.2 | -34.2 |
| impulso de 30 min mayor que 2.0 | al alza | 2 | 0 % | 49.7 % | +0.6 | -46.4 |
| 5 de 7 temporalidades de acuerdo | al alza | 8 | 25 % | 50.1 % | -0.5 | -28.2 |
| 4 de 7 temporalidades de acuerdo | al alza | 16 | 31 % | 50.2 % | -0.3 | -14.3 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 3 | 0 % | 50.1 % | +0.5 | -22.3 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 4 | 0 % | 49.9 % | +0.4 | -20.9 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 4 | 0 % | 50.0 % | +0.7 | -20.9 |
| lejos de su apertura, 2.0 | al alza | 6 | 0 % | 49.2 % | -0.1 | -22.7 |
| lejos de su apertura, 1.5 | al alza | 7 | 0 % | 49.6 % | +0.2 | -41.4 |
| lejos de su apertura, 1.0 | al alza | 9 | 0 % | 49.7 % | -0.1 | -51.5 |

Van 2 sesiones en vivo. Antes de 60 no se concluye nada.
