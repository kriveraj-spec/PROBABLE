# LAB-MC2 · miles de cuentas en materias primas, monedas, bonos, países y sectores, resultados

Generado por `herramientas/miles.py historia`. Costos incluidos. 1 pb = 0,01 % del capital de la cuenta.

Aprendizaje: 2016-01-21 a 2021-12-31 (1499 sesiones). Examen: 2022-01-03 a 2024-12-31 (753 sesiones), con las 20 elegidas de nuevo cada 20 sesiones usando solo lo anterior.

| prueba | pb por sesión | IC 90 % | p |
|---|---:|---|---:|
| H1, las elegidas ganan aparte de lo que da SPY | -0.13 | -0.42 a +0.17 | 0.761 |
| H2, las elegidas ganan dinero tras costos | -0.21 | -0.47 a +0.05 | 0.906 |
| H3, las elegidas superan a las monedas elegidas igual | +1.15 | +0.29 a +2.06 | 0.018 |

**Veredicto (hacen falta las tres al 2.5 %): no pasa.**

## Elegidas por año

| año | elegidas | aparte de SPY | monedas elegidas |
|---|---:|---:|---:|
| 2022 | +0.01 | -0.31 | -1.54 |
| 2023 | -0.51 | -0.21 | -0.68 |
| 2024 | -0.13 | +0.14 | -1.60 |

## La suerte, en números

| | caminos con razones | monedas |
|---|---:|---:|
| cuentas que operaron | 1960 | 500 |
| ganan en 2022–2024 | 12.0 % | 1.8 % |
| ganan en los dos periodos | 2.9 % | 0.0 % |
| la mejor en 2016–2021 (US$ por 1.000) | +103 | -20 |
| esa misma en 2022–2024 | -4 | -16 |
| parecido entre un periodo y el otro (correlación) | +0.96 | +0.97 |
| neto por sesión, media (pb) | -1.86 | -3.26 |
| antes de costos (pb) | -0.01 | +0.02 |

## ¿Sirve abrir varias a la vez en un mismo mercado?

Descriptivo. Las cuentas no son gemelas exactas, pero el sorteo reparte todo lo demás.

| tope por mercado | cuentas | ganan | neto por sesión (pb) | operaciones por sesión | neto por dólar operado (pb) | peor caída media |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 500 | 5 % | -3.01 | 2.5 | -6.12 | US$ -706 |
| 3 | 500 | 7 % | -1.89 | 5.2 | -6.04 | US$ -447 |
| 6 | 464 | 6 % | -1.46 | 8.0 | -6.07 | US$ -343 |
| 10 | 496 | 6 % | -1.03 | 9.2 | -6.06 | US$ -242 |

## Las cuentas libres: entrar todas las veces que quieran, sin límite de dinero

Mismos caminos, con y sin tope. Las libres ponen US$ 100 en cada entrada.

| grupo | operaciones por sesión | neto por dólar operado (pb), 2016–2021 | 2022–2024 | dinero en uso, máximo medio | peor caída media |
|---|---:|---:|---:|---:|---:|
| caminos con tope | 6.1 | -6.12 | -5.88 | US$ 724 | US$ -462 |
| los mismos, libres | 29.2 | -6.17 | -5.47 | US$ 13,909 | US$ -4,190 |
| monedas con tope | 10.9 | -6.02 | -5.98 | US$ 802 | US$ -703 |
| las mismas, libres | 19.0 | -5.89 | -5.88 | US$ 4,835 | US$ -2,552 |

- **H4, entrar sin tope rinde más por dólar que con tope (2022–2024):** -1.07 pb, IC 90 % -1.90 a -0.25, p 0.981. No pasa.
- Las 5 libres elegidas cada 20 sesiones: US$ -0.51 por sesión cada una (p 0.941); aparte de SPY, US$ -0.42 (p 0.902); contra monedas libres elegidas igual, US$ +0.02 (p 0.474). Descriptivo.

## Por forma de salir

| salida | cuentas | ganan | neto por sesión (pb) |
|---|---:|---:|---:|
| a los 30 min | 171 | 2 % | -4.19 |
| a las 2 h | 163 | 3 % | -2.81 |
| al cierre | 166 | 6 % | -2.02 |
| al cierre de mañana | 151 | 9 % | -1.07 |
| al cierre de pasado mañana | 149 | 11 % | -0.64 |
| stop 1, objetivo 2, o al cierre | 168 | 4 % | -2.81 |
| stop 1, objetivo 2, o mañana | 165 | 6 % | -1.05 |
| stop 1, objetivo 2, o pasado mañana | 182 | 9 % | -0.70 |
| stop móvil 1,5, o al cierre | 166 | 4 % | -2.26 |
| stop móvil 1,5, o pasado mañana | 159 | 5 % | -0.79 |
| stop 2, objetivo 1, o al cierre | 167 | 4 % | -2.65 |
| stop 2, objetivo 1, o mañana | 153 | 8 % | -1.02 |

## ¿Se cumple el porqué?

A las 2 horas, aparte de lo que se movió SPY y antes de costos (la ida y vuelta cuesta unos 6 pb). La unidad es la sesión. Descriptivo.

| porqué | hacia dónde | casos | se cumplió 2016–2021 | 2022–2024 | se movió 2016–2021 (pb) | 2022–2024 (pb) | t 2022–2024 |
|---|---|---:|---:|---:|---:|---:|---:|
| rebote desde 2.0 del VWAP | al alza | 439 | 52.8 % | 51.0 % | +2.5 | -0.9 | -0.2 |
| rebote desde 1.5 del VWAP | al alza | 1620 | 52.6 % | 48.2 % | +1.4 | -2.4 | +0.3 |
| 6 de 7 temporalidades de acuerdo | a la baja | 7718 | 49.5 % | 51.2 % | +1.2 | -0.4 | -0.6 |
| 4 de 6 lecturas juntas | al alza | 19391 | 49.9 % | 50.4 % | +1.0 | +1.3 | +0.3 |
| salto de apertura mayor que 1.0 | a la baja | 7926 | 49.4 % | 52.2 % | +0.9 | +2.0 | +1.0 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 16104 | 48.7 % | 49.6 % | +0.8 | +0.0 | -0.4 |
| rompe el extremo del día con volumen 2.5 | al alza | 12072 | 49.1 % | 48.5 % | +0.8 | +1.3 | +0.1 |
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 8218 | 50.5 % | 49.5 % | +0.7 | +0.2 | -0.1 |
| impulso de 60 min mayor que 2.0 | al alza | 15490 | 49.6 % | 49.4 % | +0.7 | -0.1 | -0.1 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 13894 | 50.4 % | 49.4 % | +0.7 | +0.7 | +1.9 |
| de los más fuertes o débiles frente a SPY, 1.0 | a la baja | 14202 | 48.3 % | 49.5 % | +0.7 | -1.7 | +0.7 |
| última hora y media, el día va 0.5 | al alza | 20469 | 50.1 % | 51.0 % | +0.6 | +0.2 | -0.8 |
| lejos de su apertura, 1.5 | al alza | 21241 | 50.0 % | 48.7 % | +0.6 | -0.5 | -1.8 |
| rompe el rango de la primera media hora con volumen 1.5 | al alza | 15193 | 50.1 % | 49.0 % | +0.6 | +1.1 | +1.3 |
| rompe el extremo del día con volumen 1.0 | a la baja | 24889 | 48.4 % | 48.7 % | +0.6 | -0.1 | -1.6 |
| lejos de su apertura, 1.0 | a la baja | 30968 | 48.4 % | 50.0 % | +0.6 | -0.4 | -2.7 |
| impulso de 30 min mayor que 2.0 | al alza | 23717 | 49.8 % | 49.3 % | +0.5 | +0.7 | +0.1 |
| rompe el extremo del día con volumen 1.5 | a la baja | 20181 | 47.8 % | 48.1 % | +0.5 | +0.2 | -0.9 |
| última hora y media, el día va 0.0 | al alza | 31580 | 50.2 % | 50.7 % | +0.5 | +0.3 | -0.2 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 15253 | 50.4 % | 49.0 % | +0.5 | +0.2 | +2.5 |
| impulso de 60 min mayor que 1.0 | a la baja | 41335 | 48.6 % | 48.7 % | +0.5 | -0.3 | -1.2 |
| vela grande con volumen 3.0 | al alza | 15332 | 50.1 % | 47.8 % | +0.5 | -0.2 | -0.7 |
| impulso de 120 min mayor que 1.0 | a la baja | 28816 | 48.1 % | 48.8 % | +0.4 | +0.0 | -0.9 |
| 3 de 6 lecturas juntas | a la baja | 27629 | 48.5 % | 49.1 % | +0.4 | -0.3 | -2.2 |
| de los más fuertes o débiles frente a SPY, 0.5 | a la baja | 15556 | 48.3 % | 49.6 % | +0.4 | -1.4 | +1.9 |
| rompe el extremo del día con volumen 1.0 | al alza | 24641 | 49.5 % | 48.8 % | +0.4 | +0.2 | +0.1 |
| rompe el extremo del día con volumen 1.5 | al alza | 19311 | 49.1 % | 48.4 % | +0.3 | +0.8 | +0.4 |
| impulso de 120 min mayor que 2.0 | al alza | 8308 | 50.4 % | 50.9 % | +0.2 | +2.1 | +1.3 |
| salto de apertura mayor que 0.5 | a la baja | 14739 | 49.2 % | 51.5 % | +0.2 | +1.5 | +0.4 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 32819 | 48.0 % | 49.3 % | +0.2 | -0.1 | -1.3 |
| rompe el rango de la primera media hora con volumen 0.0 | al alza | 33757 | 49.9 % | 48.7 % | +0.2 | -0.2 | -0.3 |
| lejos de su apertura, 1.0 | al alza | 30121 | 50.0 % | 49.3 % | +0.2 | -0.5 | -2.1 |
| lejos de su apertura, 2.0 | al alza | 14264 | 49.6 % | 48.4 % | +0.2 | -0.5 | -2.0 |
| última hora y media, el día va 0.0 | a la baja | 30383 | 49.3 % | 49.3 % | +0.1 | -0.9 | -3.0 |
| rompe el extremo del día con volumen 2.5 | a la baja | 13344 | 48.1 % | 48.7 % | +0.1 | +0.1 | -1.1 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 38488 | 49.7 % | 49.2 % | +0.1 | +0.2 | -1.6 |
| tendencia, precio a más de 1.0 del VWAP | al alza | 20755 | 49.4 % | 49.4 % | +0.1 | +0.2 | -1.0 |
| impulso de 120 min mayor que 1.0 | al alza | 30936 | 49.7 % | 49.9 % | +0.1 | +0.4 | -0.4 |
| 4 de 6 lecturas juntas | a la baja | 17855 | 47.4 % | 49.0 % | +0.1 | -0.6 | -1.9 |
| última hora y media, el día va 0.5 | a la baja | 19561 | 49.0 % | 49.1 % | +0.1 | -1.1 | -2.9 |
| SPY se movió 1.0 y este aún no | a la baja | 34614 | 49.9 % | 50.6 % | +0.1 | -0.1 | -0.5 |
| vela grande con volumen 2.0 | al alza | 23663 | 50.1 % | 48.4 % | +0.1 | +0.6 | +0.1 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 36974 | 48.4 % | 49.9 % | +0.0 | +0.7 | -1.3 |
| 3 de 6 lecturas juntas | al alza | 30645 | 49.9 % | 49.5 % | +0.0 | +0.6 | -0.7 |
| impulso de 60 min mayor que 1.0 | al alza | 43728 | 49.7 % | 48.9 % | -0.0 | -0.2 | -1.1 |
| impulso de 60 min mayor que 2.0 | a la baja | 15949 | 47.9 % | 47.9 % | -0.0 | -0.5 | -2.1 |
| lejos de su apertura, 1.5 | a la baja | 22727 | 48.3 % | 50.1 % | -0.0 | -0.5 | -2.5 |
| impulso de 30 min mayor que 1.0 | a la baja | 50283 | 48.0 % | 49.9 % | -0.0 | -0.3 | -0.8 |
| lejos de su apertura, 2.0 | a la baja | 15940 | 48.2 % | 49.6 % | -0.1 | -1.1 | -2.0 |
| 4 de 7 temporalidades de acuerdo | a la baja | 31069 | 49.1 % | 49.7 % | -0.1 | -0.6 | -1.2 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 8714 | 47.9 % | 50.2 % | -0.1 | -1.3 | -0.7 |
| SPY se movió 1.0 y este aún no | al alza | 36876 | 51.4 % | 49.7 % | -0.1 | -0.1 | -0.1 |
| 5 de 7 temporalidades de acuerdo | a la baja | 18094 | 49.1 % | 49.9 % | -0.1 | -0.2 | -0.5 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 45927 | 49.8 % | 48.9 % | -0.1 | -0.3 | -2.1 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 43826 | 48.3 % | 49.7 % | -0.1 | +0.5 | -0.8 |
| vela grande con volumen 2.0 | a la baja | 24715 | 47.5 % | 49.1 % | -0.1 | -0.5 | -1.2 |
| SPY se movió 1.5 y este aún no | al alza | 22996 | 52.0 % | 49.5 % | -0.1 | -0.2 | +0.5 |
| impulso de 30 min mayor que 1.0 | al alza | 51569 | 49.8 % | 49.1 % | -0.2 | -0.1 | -0.6 |
| impulso de 30 min mayor que 2.0 | a la baja | 24193 | 48.0 % | 48.6 % | -0.2 | -1.3 | -2.8 |
| salto de apertura mayor que 0.5 | al alza | 16608 | 50.4 % | 49.6 % | -0.2 | -0.5 | -0.9 |
| tendencia, precio a más de 1.0 del VWAP | a la baja | 21692 | 47.5 % | 49.2 % | -0.2 | -0.5 | -2.9 |
| 4 de 7 temporalidades de acuerdo | al alza | 39549 | 50.4 % | 49.8 % | -0.3 | -0.2 | -0.7 |
| vela grande con volumen 3.0 | a la baja | 16191 | 47.3 % | 48.7 % | -0.4 | -1.3 | -2.7 |
| salto de apertura mayor que 1.0 | al alza | 8496 | 50.5 % | 49.9 % | -0.4 | +0.0 | +0.1 |
| 6 de 7 temporalidades de acuerdo | al alza | 14399 | 50.2 % | 50.2 % | -0.5 | -0.3 | -1.4 |
| impulso de 120 min mayor que 2.0 | a la baja | 8945 | 46.8 % | 49.2 % | -0.6 | +0.3 | -1.2 |
| 5 de 7 temporalidades de acuerdo | al alza | 26816 | 50.3 % | 49.5 % | -0.7 | -0.1 | -0.8 |
| SPY se movió 1.5 y este aún no | a la baja | 23522 | 49.4 % | 50.9 % | -0.7 | +0.0 | -0.2 |
| rebote desde 1.5 del VWAP | a la baja | 1241 | 47.9 % | 46.4 % | -0.9 | -7.2 | -2.4 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 8754 | 48.6 % | 48.6 % | -1.0 | +0.5 | -0.0 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 10313 | 47.3 % | 50.1 % | -1.2 | -0.4 | -1.2 |
| rebote desde 2.0 del VWAP | a la baja | 325 | 43.4 % | 43.4 % | -2.5 | -8.3 | -1.4 |

## Las 10 primeras de la última ronda

| cuenta | qué hace | 2016–2021 (US$) | 2022–2024 (US$) |
|---|---|---:|---:|
| camino-0650 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +53 | +10 |
| camino-0086 | sigue «rompe el rango de la primera media hora con volumen 1.5»; tarde; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +19 | +6 |
| camino-0739 | va en contra de «rebote desde 2.0 del VWAP»; mediodía; materias primas; solo si el mercado va para ese lado; sale stop móvil 1,5, o pasado mañana; hasta 10 a la vez por mercado | +5 | +2 |
| camino-1864 | sigue «rebote desde 2.0 del VWAP»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 3 a la vez por mercado | +11 | +2 |
| camino-0194 | va en contra de «impulso de 60 min mayor que 2.0»; mañana; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre; hasta 10 a la vez por mercado | +32 | -11 |
| camino-0196 | va en contra de «impulso de 120 min mayor que 2.0»; tarde; sectores; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +12 | +2 |
| camino-1589 | sigue «rompe el extremo del día con volumen 1.5»; mañana; materias primas; solo si el mercado va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +76 | +51 |
| camino-0554 | va en contra de «SPY se movió 1.5 y este aún no»; mediodía; países; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +20 | -10 |
| camino-0295 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mañana; países; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | -11 | +86 |
| camino-0898 | va en contra de «impulso de 60 min mayor que 1.0»; todo el día; sectores; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +44 | -73 |
