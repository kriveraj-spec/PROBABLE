# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 30-12 15:30 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

2.433 cuentas operaron en 1 sesion. Va ganando el 44 % de los caminos con razones y el 36 % de las que tiran una moneda. Las 20 elegidas van US$ +0.00 por cada 1.000; las monedas elegidas igual, US$ +0.65; SPY, US$ -9.72.

Hoy: 35.702 operaciones nuevas. Con las que venían de sesiones anteriores, 41.497 siguen abiertas, hasta 198 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-0207, US$ +11.04: sigue «5 de 7 temporalidades de acuerdo»; mañana; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +6.94.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ +0.00; quitando lo que les dio SPY, US$ -0.27.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 15.235 operaciones y dejan +10.39 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +4.84. Hoy cada libre llegó a tener abiertos US$ 3.942 en promedio y la que más, US$ 288.000.
Las 5 libres elegidas llevan US$ -9.58 cada una; las monedas libres elegidas igual, US$ +1.67.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.38 | -0.38 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.16 | -0.16 | 2 | 2 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | -0.02 | -0.02 | 2 | 2 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.17 | -0.17 | 0 | 1 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +3.81 | +3.81 | 3 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | -0.89 | -0.89 | 4 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -1.34 | -1.34 | 6 | 7 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -0.73 | -0.73 | 6 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | -0.01 | -0.01 | 2 | 2 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.04 | -0.04 | 3 | 3 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -1.36 | -1.36 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -0.89 | -0.89 | 3 | 3 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -29.43 | -29.43 | 19 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | -16.24 | -16.24 | 55 | 17 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 61 % de 497 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| impulso de 30 min mayor que 1.0 | a la baja | 22 | 82 % | 48.6 % | -0.1 | +24.3 |
| 4 de 7 temporalidades de acuerdo | a la baja | 15 | 87 % | 49.3 % | -0.3 | +41.2 |
| SPY se movió 1.0 y este aún no | a la baja | 14 | 86 % | 50.2 % | +0.0 | +21.0 |
| SPY se movió 1.5 y este aún no | a la baja | 7 | 100 % | 50.0 % | -0.4 | +20.4 |
| lejos de su apertura, 1.5 | a la baja | 13 | 85 % | 48.9 % | -0.2 | +22.4 |
| 6 de 7 temporalidades de acuerdo | a la baja | 6 | 100 % | 50.2 % | +0.5 | +38.8 |
| impulso de 60 min mayor que 1.0 | a la baja | 21 | 76 % | 48.6 % | +0.2 | +20.9 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 18 | 78 % | 48.5 % | +0.1 | +36.2 |
| 4 de 6 lecturas juntas | a la baja | 9 | 89 % | 48.0 % | -0.1 | +42.5 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 5 | 100 % | 48.7 % | -0.5 | +23.9 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 22 | 73 % | 48.8 % | +0.1 | +28.4 |
| 3 de 6 lecturas juntas | a la baja | 19 | 74 % | 48.7 % | +0.2 | +23.0 |
| impulso de 120 min mayor que 2.0 | a la baja | 10 | 30 % | 47.7 % | -0.3 | -8.9 |
| vela grande con volumen 3.0 | al alza | 2 | 0 % | 49.4 % | +0.3 | -35.8 |
| 5 de 7 temporalidades de acuerdo | al alza | 8 | 25 % | 50.1 % | -0.5 | -28.2 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 6 | 17 % | 49.6 % | +0.1 | -56.3 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 3 | 0 % | 50.1 % | +0.5 | -22.3 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 4 | 0 % | 49.9 % | +0.4 | -20.9 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 4 | 0 % | 50.0 % | +0.7 | -20.9 |
| vela grande con volumen 2.0 | al alza | 4 | 0 % | 49.6 % | +0.2 | -20.3 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 11 | 18 % | 49.5 % | -0.2 | -45.3 |
| lejos de su apertura, 2.0 | al alza | 6 | 0 % | 49.2 % | -0.1 | -22.7 |
| lejos de su apertura, 1.5 | al alza | 7 | 0 % | 49.6 % | +0.2 | -41.4 |
| lejos de su apertura, 1.0 | al alza | 9 | 0 % | 49.7 % | -0.1 | -51.5 |

Van 1 sesiones en vivo. Antes de 60 no se concluye nada.
