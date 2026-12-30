# Miles de cuentas en materias primas, monedas, bonos, países y sectores · 30-12 13:40 de Lima (simulación)

Generado por `herramientas/miles.py`. 2.000 caminos distintos y 500 cuentas que tiran una moneda, US$ 1.000 simulados cada una, y otras 750 sin límite de dinero ni de operaciones, costos incluidos. Ninguna manda órdenes. Los caminos se fijaron antes y no cambian ([protocolo](../investigacion/LAB_MC2.md)).

1.855 cuentas operaron en 1 sesion. Va ganando el 52 % de los caminos con razones y el 38 % de las que tiran una moneda. Las 20 elegidas van US$ -0.02 por cada 1.000; las monedas elegidas igual, US$ +0.46; SPY, US$ -8.57.

Hoy: 25.964 operaciones nuevas. Con las que venían de sesiones anteriores, 36.789 siguen abiertas, hasta 187 a la vez en un mismo mercado.

## ¿Suerte o acierto?

- La mejor de todas es camino-0207, US$ +11.59: sigue «5 de 7 temporalidades de acuerdo»; mañana; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 3 a la vez por mercado. La mejor moneda, sin saber nada, va US$ +5.94.
- Por eso no se sigue a la mejor de hoy. Cada 20 sesiones se eligen 20 con todo lo anterior y solo cuenta lo que hacen después.
- Ronda 1: las elegidas llevan US$ -0.02; quitando lo que les dio SPY, US$ -0.26.

## ¿Conviene entrar todas las veces que quiera?

Las 500 cuentas libres ponen US$ 100 en cada entrada, sin tope. Llevan 10.940 operaciones y dejan +21.59 pb por dólar operado, costos incluidos. Las mismas cuentas con tope dejan +10.19. Hoy cada libre llegó a tener abiertos US$ 3.300 en promedio y la que más, US$ 259.700.
Las 5 libres elegidas llevan US$ -8.96 cada una; las monedas libres elegidas igual, US$ +1.11.

## Las elegidas

| cuenta | qué hace | US$ desde que empezó | hoy | operaciones | máximo a la vez en un mercado hoy |
|---|---|---:|---:|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -0.32 | -0.32 | 0 | 1 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | -0.10 | -0.10 | 2 | 2 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0770 | sigue «4 de 6 lecturas juntas»; tarde; sectores; solo si el mercado va para ese lado; sale stop 2, objetivo 1, o mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1239 | sigue «rompe el extremo del día con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 10 a la vez por mercado | -0.15 | -0.15 | 0 | 1 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +3.14 | +3.14 | 3 | 2 |
| camino-0338 | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; hasta 1 a la vez por mercado | -0.90 | -0.90 | 0 | 1 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -1.47 | -1.47 | 6 | 7 |
| camino-0826 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0808 | sigue «tendencia, precio a más de 1.5 del VWAP»; tarde; todos; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | -0.55 | -0.55 | 6 | 8 |
| camino-1178 | va en contra de «impulso de 60 min mayor que 2.0»; mediodía; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1826 | va en contra de «4 de 6 lecturas juntas»; mediodía; materias primas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1269 | va en contra de «rebote desde 2.0 del VWAP»; mañana; materias primas; sale stop 2, objetivo 1, o al cierre; hasta 6 a la vez por mercado | +0.00 | +0.00 | 0 | 0 |
| camino-1704 | va en contra de «impulso de 120 min mayor que 1.0»; tarde; todos; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 10 a la vez por mercado | +0.02 | +0.02 | 0 | 1 |
| camino-0884 | va en contra de «rebote desde 1.5 del VWAP»; todo el día; materias primas; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | -0.03 | -0.03 | 3 | 3 |
| camino-0086-libre | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; entra todas las veces que quiera | -1.15 | -1.15 | 0 | 1 |
| camino-0194-libre | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; entra todas las veces que quiera | -0.49 | -0.49 | 3 | 3 |
| camino-0295-libre | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; entra todas las veces que quiera | -32.33 | -32.33 | 19 | 31 |
| camino-0338-libre | sigue «lejos de su apertura, 1.0»; tarde; sectores; sale stop 2, objetivo 1, o mañana; entra todas las veces que quiera | -10.82 | -10.82 | 0 | 15 |
| camino-0196-libre | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; entra todas las veces que quiera | +0.00 | +0.00 | 0 | 0 |

## ¿Se cumplió el porqué?

Cada caso es la primera vez del día que una lectura habla de un activo. Se cumple si a las 2 horas el precio fue hacia donde decía, aparte de lo que se movió SPY y sin contar costos. Adivinar da cerca de 50 %.

En total se cumplió el 62 % de 408 casos.

| porqué | hacia dónde | casos | se cumplió | en la historia | esperaba (pb) | se movió (pb) |
|---|---|---:|---:|---:|---:|---:|
| impulso de 30 min mayor que 1.0 | a la baja | 20 | 85 % | 48.6 % | -0.1 | +26.8 |
| 4 de 7 temporalidades de acuerdo | a la baja | 14 | 86 % | 49.3 % | -0.3 | +43.9 |
| SPY se movió 1.5 y este aún no | a la baja | 7 | 100 % | 50.0 % | -0.4 | +20.4 |
| lejos de su apertura, 1.5 | a la baja | 10 | 90 % | 48.9 % | -0.2 | +33.4 |
| SPY se movió 1.0 y este aún no | a la baja | 13 | 85 % | 50.2 % | +0.0 | +16.6 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 18 | 78 % | 48.8 % | +0.1 | +33.7 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 15 | 80 % | 48.5 % | +0.1 | +38.5 |
| 6 de 7 temporalidades de acuerdo | a la baja | 5 | 100 % | 50.2 % | +0.5 | +45.9 |
| lejos de su apertura, 1.0 | a la baja | 14 | 79 % | 48.9 % | +0.2 | +32.1 |
| 4 de 6 lecturas juntas | a la baja | 8 | 88 % | 48.0 % | -0.1 | +47.5 |
| impulso de 60 min mayor que 1.0 | a la baja | 19 | 74 % | 48.6 % | +0.2 | +22.0 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 4 | 100 % | 48.7 % | -0.5 | +29.3 |
| impulso de 120 min mayor que 1.0 | a la baja | 12 | 33 % | 48.3 % | +0.3 | -0.6 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 5 | 20 % | 49.6 % | +0.1 | -66.1 |
| impulso de 120 min mayor que 2.0 | a la baja | 5 | 20 % | 47.7 % | -0.3 | -8.5 |
| vela grande con volumen 2.0 | al alza | 2 | 0 % | 49.6 % | +0.2 | -32.9 |
| 5 de 7 temporalidades de acuerdo | al alza | 8 | 25 % | 50.1 % | -0.5 | -28.2 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 3 | 0 % | 50.1 % | +0.5 | -22.3 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 4 | 0 % | 49.9 % | +0.4 | -20.9 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 4 | 0 % | 50.0 % | +0.7 | -20.9 |
| lejos de su apertura, 2.0 | al alza | 6 | 0 % | 49.2 % | -0.1 | -22.7 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 10 | 10 % | 49.5 % | -0.2 | -51.0 |
| lejos de su apertura, 1.5 | al alza | 7 | 0 % | 49.6 % | +0.2 | -41.4 |
| lejos de su apertura, 1.0 | al alza | 9 | 0 % | 49.7 % | -0.1 | -51.5 |

Van 1 sesiones en vivo. Antes de 60 no se concluye nada.
