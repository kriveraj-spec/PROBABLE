# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 30-12 12:15 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

1.813 cuentas operaron en 1 sesion. Va ganando el 51 % de los caminos con razones y el 36 % de las que tiran una moneda. Las 20 elegidas van US$ -0.01 por cada 1.000; las monedas elegidas igual, US$ +0.42; SPY, US$ -6.56.

Hoy: 19.251 operaciones nuevas. Con las que venían de sesiones anteriores, 32.954 siguen abiertas, hasta 170 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-0207, US$ +12.50: sigue «5 de 7 temporalidades de acuerdo»; mañana; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +5.47.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.01; quitando lo que les dio SPY, US$ -0.19.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 7.667 operaciones y dejan +38.26 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +15.37. Hoy cada libre llegó a tener abiertos US$ 2.787 en promedio y la que más, US$ 239.400.
Las 5 libres elegidas llevan US$ -9.80 cada una; las monedas libres elegidas igual, US$ +0.74.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.33 | -0.33 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.06 | -0.06 | 2 | 2 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.15 | -0.15 | 0 | 1 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +3.49 | +3.49 | 3 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | -0.88 | -0.88 | 0 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -1.77 | -1.77 | 6 | 7 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -0.47 | -0.47 | 6 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 1 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.00 | -0.00 | 2 | 2 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -1.18 | -1.18 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -0.30 | -0.30 | 3 | 3 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -36.95 | -36.95 | 19 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | -10.58 | -10.58 | 0 | 15 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 54 % de 159 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| 4 de 7 temporalidades de acuerdo | a la baja | 11 | 100 % | 49.3 % | -0.3 | +55.9 |
| 5 de 7 temporalidades de acuerdo | a la baja | 5 | 100 % | 49.4 % | -0.1 | +79.2 |
| lejos de su apertura, 1.5 | a la baja | 4 | 100 % | 48.9 % | -0.2 | +46.0 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 7 | 86 % | 48.8 % | +0.1 | +52.0 |
| de los más fuertes o débiles frente a SPY, 0.5 | a la baja | 3 | 100 % | 48.8 % | -0.2 | +51.9 |
| de los más fuertes o débiles frente a SPY, 1.0 | a la baja | 3 | 100 % | 48.7 % | -0.1 | +51.9 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 6 | 83 % | 48.9 % | +0.3 | +61.0 |
| impulso de 30 min mayor que 1.0 | a la baja | 6 | 83 % | 48.6 % | -0.1 | +34.5 |
| salto de apertura mayor que 0.5 | a la baja | 6 | 83 % | 50.1 % | +0.7 | +17.1 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 2 | 100 % | 48.3 % | -0.9 | +95.0 |
| rompe el extremo del día con volumen 1.0 | a la baja | 2 | 100 % | 48.5 % | +0.4 | +73.2 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 2 | 100 % | 48.7 % | -0.5 | +5.3 |
| impulso de 30 min mayor que 2.0 | al alza | 1 | 0 % | 49.7 % | +0.6 | -89.4 |
| 3 de 6 lecturas juntas | al alza | 1 | 0 % | 49.8 % | +0.2 | -0.1 |
| 5 de 7 temporalidades de acuerdo | al alza | 7 | 29 % | 50.1 % | -0.5 | -31.3 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 5 | 20 % | 49.6 % | +0.1 | -66.1 |
| impulso de 30 min mayor que 1.0 | al alza | 2 | 0 % | 49.5 % | -0.1 | -48.7 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 3 | 0 % | 49.9 % | +0.4 | -22.3 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 3 | 0 % | 50.0 % | +0.7 | -22.3 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 3 | 0 % | 50.1 % | +0.5 | -22.3 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 9 | 11 % | 49.5 % | -0.2 | -56.0 |
| lejos de su apertura, 2.0 | al alza | 6 | 0 % | 49.2 % | -0.1 | -22.7 |
| lejos de su apertura, 1.5 | al alza | 7 | 0 % | 49.6 % | +0.2 | -41.4 |
| lejos de su apertura, 1.0 | al alza | 9 | 0 % | 49.7 % | -0.1 | -51.5 |

Van 1 sesiones en vivo. Antes de 60 no se concluye nada.
