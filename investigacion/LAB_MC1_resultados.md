# LAB-MC1 · miles de cuentas, resultados

Generado por `herramientas/miles.py historia`. Costos incluidos. 1 pb = 0,01 % del capital de la cuenta.

Aprendizaje: 2016-01-21 a 2021-12-31 (1499 sesiones). Examen: 2022-01-03 a 2024-12-31 (753 sesiones), con las 40 elegidas de nuevo cada 20 sesiones usando solo lo anterior.

| prueba | pb por sesión | IC 90 % | p |
|---|---:|---|---:|
| H1, las elegidas ganan aparte de lo que da SPY | +1.45 | -0.36 a +3.26 | 0.091 |
| H2, las elegidas ganan dinero tras costos | +1.34 | -0.44 a +3.16 | 0.108 |
| H3, las elegidas superan a las monedas elegidas igual | +1.96 | +0.27 a +3.64 | 0.025 |

**Veredicto (hacen falta las tres al 5 %): no pasa.**

## Elegidas por año

| año | elegidas | aparte de SPY | monedas elegidas |
|---|---:|---:|---:|
| 2022 | +0.63 | +0.52 | -1.07 |
| 2023 | +1.14 | +1.37 | -0.02 |
| 2024 | +2.26 | +2.45 | -0.41 |

## La suerte, en números

| | caminos con razones | monedas |
|---|---:|---:|
| cuentas que operaron | 3934 | 1000 |
| ganan en 2022–2024 | 27.2 % | 8.7 % |
| ganan en los dos periodos | 10.2 % | 1.1 % |
| la mejor en 2016–2021 (US$ por 1.000) | +869 | +238 |
| esa misma en 2022–2024 | +183 | -44 |
| parecido entre un periodo y el otro (correlación) | +0.89 | +0.93 |
| neto por sesión, media (pb) | -1.01 | -2.01 |
| antes de costos (pb) | +0.14 | +0.10 |

## ¿Sirve abrir varias a la vez en un mismo mercado?

Descriptivo. Las cuentas no son gemelas exactas, pero el sorteo reparte todo lo demás.

| tope por mercado | cuentas | ganan | neto por sesión (pb) | operaciones por sesión | neto por dólar operado (pb) | peor caída media |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1002 | 19 % | -1.60 | 2.1 | -3.89 | US$ -458 |
| 3 | 972 | 21 % | -1.14 | 4.6 | -4.00 | US$ -334 |
| 6 | 952 | 20 % | -0.72 | 6.4 | -3.77 | US$ -220 |
| 10 | 1008 | 20 % | -0.58 | 8.0 | -3.87 | US$ -170 |

## Las cuentas libres: entrar todas las veces que quieran, sin límite de dinero

Mismos caminos, con y sin tope. Las libres ponen US$ 100 en cada entrada.

| grupo | operaciones por sesión | neto por dólar operado (pb), 2016–21 | 2022–24 | dinero en uso, máximo medio | peor caída media |
|---|---:|---:|---:|---:|---:|
| 1.000 caminos con tope | 5.0 | -3.89 | -3.46 | US$ 686 | US$ -279 |
| los mismos, libres | 21.6 | -2.95 | -2.67 | US$ 12,366 | US$ -2,676 |
| 500 monedas con tope | 9.2 | -4.20 | -4.03 | US$ 714 | US$ -484 |
| las mismas, libres | 13.7 | -3.79 | -3.72 | US$ 3,818 | US$ -1,260 |

- **H4, entrar sin tope rinde más por dólar que con tope (2022–2024):** -1.36 pb, IC 90 % -2.60 a -0.16, p 0.962. No pasa.
- Las 10 libres elegidas cada 20 sesiones: US$ +0.82 por sesión cada una (p 0.395); aparte de SPY, US$ +1.05 (p 0.353); contra monedas libres elegidas igual, US$ +1.27 (p 0.318). Descriptivo.

## Por forma de salir

| salida | cuentas | ganan | neto por sesión (pb) |
|---|---:|---:|---:|
| a los 30 min | 356 | 4 % | -2.58 |
| a las 2 h | 315 | 8 % | -1.63 |
| al cierre | 331 | 13 % | -1.33 |
| al cierre de mañana | 298 | 26 % | -0.61 |
| al cierre de pasado mañana | 306 | 34 % | -0.24 |
| stop 1, objetivo 2, o al cierre | 324 | 8 % | -1.61 |
| stop 1, objetivo 2, o mañana | 341 | 33 % | -0.28 |
| stop 1, objetivo 2, o pasado mañana | 357 | 38 % | -0.07 |
| stop móvil 1,5, o al cierre | 341 | 11 % | -1.17 |
| stop móvil 1,5, o pasado mañana | 319 | 35 % | -0.12 |
| stop 2, objetivo 1, o al cierre | 322 | 6 % | -1.75 |
| stop 2, objetivo 1, o mañana | 324 | 27 % | -0.63 |

## ¿Se cumple el porqué?

A las 2 horas, aparte de lo que se movió la bolsa y antes de costos (la ida y vuelta cuesta unos 4 pb). La unidad es la sesión. Descriptivo.

| porqué | hacia dónde | casos | se cumplió 2016–21 | 2022–24 | se movió 2016–21 (pb) | 2022–24 (pb) | t 2022–24 |
|---|---|---:|---:|---:|---:|---:|---:|
| de los más fuertes o débiles frente a SPY, 2.0 | al alza | 4284 | 50.1 % | 48.9 % | +8.3 | +2.9 | +1.0 |
| de los más fuertes o débiles frente a SPY, 1.0 | al alza | 7597 | 50.3 % | 48.5 % | +6.0 | +0.3 | +0.9 |
| de los más fuertes o débiles frente a SPY, 0.5 | al alza | 9429 | 50.6 % | 49.6 % | +5.6 | +1.2 | +2.7 |
| rebote desde 1.5 del VWAP | al alza | 978 | 51.8 % | 49.3 % | +5.0 | -2.0 | +0.0 |
| vela grande con volumen 2.0 | al alza | 11812 | 51.0 % | 49.8 % | +3.6 | +0.5 | +0.1 |
| lejos de su apertura, 2.0 | al alza | 9221 | 49.7 % | 47.9 % | +3.5 | -0.1 | -1.1 |
| rompe el extremo del día con volumen 2.5 | al alza | 5280 | 49.9 % | 49.5 % | +3.4 | +1.2 | -0.2 |
| rompe el extremo del día con volumen 1.5 | al alza | 11007 | 50.3 % | 49.8 % | +2.9 | -0.1 | -1.3 |
| rompe el rango de la primera media hora con volumen 1.5 | al alza | 7448 | 50.6 % | 49.0 % | +2.9 | +0.1 | -0.8 |
| 4 de 6 lecturas juntas | al alza | 12242 | 49.8 % | 48.4 % | +2.8 | -1.5 | -2.9 |
| vela grande con volumen 3.0 | al alza | 6235 | 49.8 % | 48.5 % | +2.6 | +1.1 | -1.9 |
| lejos de su apertura, 1.5 | al alza | 13091 | 49.8 % | 48.6 % | +2.4 | -0.5 | -1.8 |
| impulso de 120 min mayor que 2.0 | al alza | 5030 | 49.1 % | 48.0 % | +2.3 | -0.5 | -0.2 |
| rompe el extremo del día con volumen 1.0 | al alza | 14964 | 50.5 % | 49.5 % | +2.3 | -0.6 | -1.8 |
| lejos de su apertura, 1.0 | al alza | 17576 | 50.0 % | 49.6 % | +1.8 | -0.5 | -1.3 |
| tendencia, precio a más de 1.0 del VWAP | al alza | 13125 | 49.4 % | 48.0 % | +1.8 | -1.0 | -1.2 |
| rompe el rango de la primera media hora con volumen 0.0 | al alza | 18375 | 50.1 % | 50.1 % | +1.6 | -0.3 | -0.9 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 5995 | 48.9 % | 47.6 % | +1.6 | -1.6 | -1.3 |
| impulso de 30 min mayor que 2.0 | al alza | 13976 | 50.0 % | 50.6 % | +1.6 | +0.3 | -1.8 |
| 3 de 6 lecturas juntas | al alza | 18664 | 49.9 % | 48.8 % | +1.5 | -0.3 | -1.1 |
| última hora y media, el día va 0.5 | al alza | 12132 | 51.2 % | 48.1 % | +1.1 | -1.6 | -2.1 |
| impulso de 30 min mayor que 1.0 | al alza | 29301 | 50.0 % | 49.6 % | +1.0 | -0.2 | -0.2 |
| 6 de 7 temporalidades de acuerdo | al alza | 11134 | 50.0 % | 49.6 % | +0.9 | +0.6 | -0.8 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 22560 | 49.4 % | 49.1 % | +0.8 | -0.2 | -0.4 |
| última hora y media, el día va 0.5 | a la baja | 11061 | 49.5 % | 47.4 % | +0.7 | -1.6 | -2.4 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 7726 | 48.5 % | 47.2 % | +0.7 | -0.0 | -0.4 |
| impulso de 60 min mayor que 2.0 | al alza | 9238 | 48.9 % | 48.0 % | +0.6 | -2.0 | -2.2 |
| última hora y media, el día va 0.0 | al alza | 18555 | 50.9 % | 48.6 % | +0.6 | -1.0 | -1.6 |
| última hora y media, el día va 0.0 | a la baja | 17182 | 49.3 % | 47.8 % | +0.4 | -1.2 | -1.6 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 26485 | 49.1 % | 49.8 % | +0.4 | +0.1 | -0.2 |
| salto de apertura mayor que 1.0 | al alza | 3059 | 51.2 % | 49.9 % | +0.3 | +0.5 | -0.4 |
| impulso de 120 min mayor que 1.0 | al alza | 18253 | 49.1 % | 49.6 % | +0.3 | -0.0 | -0.5 |
| impulso de 120 min mayor que 1.0 | a la baja | 16520 | 47.4 % | 48.7 % | +0.2 | -0.8 | -1.9 |
| SPY se movió 1.5 y este aún no | al alza | 11832 | 50.7 % | 49.9 % | +0.1 | -0.8 | +0.5 |
| 4 de 7 temporalidades de acuerdo | al alza | 25037 | 49.4 % | 49.8 % | +0.1 | +0.2 | +0.1 |
| impulso de 60 min mayor que 1.0 | a la baja | 23241 | 49.0 % | 48.6 % | +0.1 | -0.0 | -0.9 |
| impulso de 60 min mayor que 1.0 | al alza | 25274 | 49.1 % | 49.3 % | -0.0 | -1.2 | -1.4 |
| salto de apertura mayor que 0.5 | al alza | 8313 | 50.2 % | 51.2 % | -0.1 | +2.9 | +0.3 |
| 5 de 7 temporalidades de acuerdo | al alza | 18429 | 49.0 % | 49.6 % | -0.2 | +0.1 | -1.0 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 17416 | 48.2 % | 47.5 % | -0.3 | -1.3 | -1.9 |
| impulso de 30 min mayor que 1.0 | a la baja | 28070 | 48.7 % | 49.3 % | -0.4 | -0.4 | -0.8 |
| rompe el extremo del día con volumen 1.0 | a la baja | 14383 | 47.5 % | 47.5 % | -0.5 | -1.2 | -1.8 |
| SPY se movió 1.0 y este aún no | al alza | 18630 | 50.5 % | 50.2 % | -0.8 | -0.1 | +0.2 |
| lejos de su apertura, 1.0 | a la baja | 17701 | 48.4 % | 49.3 % | -0.9 | -1.0 | -1.5 |
| impulso de 30 min mayor que 2.0 | a la baja | 14253 | 47.5 % | 47.7 % | -0.9 | -0.6 | -1.7 |
| rompe el extremo del día con volumen 1.5 | a la baja | 11072 | 47.0 % | 47.6 % | -1.1 | -0.9 | -2.0 |
| impulso de 120 min mayor que 2.0 | a la baja | 5470 | 46.2 % | 46.1 % | -1.1 | -3.3 | -2.9 |
| lejos de su apertura, 1.5 | a la baja | 13575 | 47.9 % | 48.8 % | -1.2 | -1.2 | -1.5 |
| 4 de 6 lecturas juntas | a la baja | 9491 | 48.1 % | 49.0 % | -1.2 | -1.3 | -2.2 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 21369 | 48.0 % | 48.0 % | -1.4 | -1.2 | -3.0 |
| rompe el extremo del día con volumen 2.5 | a la baja | 5958 | 47.7 % | 44.0 % | -1.5 | -4.2 | -2.8 |
| SPY se movió 1.0 y este aún no | a la baja | 17338 | 49.5 % | 50.5 % | -1.5 | -0.5 | -0.2 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 24807 | 48.1 % | 49.1 % | -1.5 | -0.8 | -2.1 |
| 3 de 6 lecturas juntas | a la baja | 15050 | 48.0 % | 47.6 % | -1.5 | -2.0 | -3.3 |
| de los más fuertes o débiles frente a SPY, 1.0 | a la baja | 7859 | 49.5 % | 49.9 % | -1.7 | -0.8 | +0.7 |
| de los más fuertes o débiles frente a SPY, 0.5 | a la baja | 9821 | 49.3 % | 49.6 % | -1.7 | -1.6 | +1.2 |
| vela grande con volumen 3.0 | a la baja | 6612 | 48.0 % | 46.2 % | -1.8 | -3.3 | -1.9 |
| 4 de 7 temporalidades de acuerdo | a la baja | 14868 | 48.1 % | 50.0 % | -1.8 | -0.9 | -1.4 |
| lejos de su apertura, 2.0 | a la baja | 9946 | 47.9 % | 48.8 % | -1.9 | -2.5 | -2.3 |
| tendencia, precio a más de 1.0 del VWAP | a la baja | 13566 | 47.4 % | 47.3 % | -1.9 | -2.3 | -2.6 |
| SPY se movió 1.5 y este aún no | a la baja | 11826 | 49.7 % | 50.6 % | -2.4 | -1.2 | -1.0 |
| impulso de 60 min mayor que 2.0 | a la baja | 9607 | 46.8 % | 47.6 % | -2.4 | -1.6 | -1.1 |
| de los más fuertes o débiles frente a SPY, 2.0 | a la baja | 4319 | 48.8 % | 50.4 % | -2.6 | -3.1 | -1.8 |
| vela grande con volumen 2.0 | a la baja | 12167 | 47.3 % | 47.6 % | -2.8 | -2.0 | -2.0 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 7163 | 47.5 % | 47.2 % | -3.0 | -2.9 | -2.0 |
| rebote desde 1.5 del VWAP | a la baja | 692 | 48.9 % | 53.2 % | -3.1 | +5.0 | +0.9 |
| salto de apertura mayor que 0.5 | a la baja | 6472 | 47.9 % | 51.1 % | -3.3 | +2.1 | +1.4 |
| 5 de 7 temporalidades de acuerdo | a la baja | 8125 | 47.3 % | 47.6 % | -4.9 | -2.9 | -1.9 |
| 6 de 7 temporalidades de acuerdo | a la baja | 3035 | 47.7 % | 44.8 % | -4.9 | -6.0 | -1.5 |
| salto de apertura mayor que 1.0 | a la baja | 2712 | 49.0 % | 52.0 % | -5.6 | +4.0 | +2.8 |

## Las 10 primeras de la última ronda

| cuenta | qué hace | 2016–21 (US$) | 2022–24 (US$) |
|---|---|---:|---:|
| camino-0876 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +773 | +161 |
| camino-0573 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +345 | +213 |
| camino-0695 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop móvil 1,5, o pasado mañana; hasta 1 a la vez por mercado | +869 | +183 |
| camino-0485 | sigue «6 de 7 temporalidades de acuerdo»; mediodía; todos; sale stop 1, objetivo 2, o mañana; hasta 1 a la vez por mercado | +645 | +254 |
| camino-3923 | sigue «de los más fuertes o débiles frente a SPY, 1.0»; mañana; tecnología; solo si SPY va para ese lado; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +170 | +103 |
| camino-0571 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +334 | +190 |
| camino-1033 | sigue «de los más fuertes o débiles frente a SPY, 0.5»; mediodía; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 3 a la vez por mercado | +374 | +230 |
| camino-2306 | sigue «tendencia, precio a más de 1.0 del VWAP»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 1 a la vez por mercado | +539 | +357 |
| camino-2093 | sigue «4 de 6 lecturas juntas»; todo el día; tecnología; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 6 a la vez por mercado | +428 | +248 |
| camino-2882 | sigue «de los más fuertes o débiles frente a SPY, 2.0»; mediodía; todos; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o pasado mañana; hasta 10 a la vez por mercado | +145 | +44 |
