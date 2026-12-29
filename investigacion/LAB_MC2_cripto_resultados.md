# LAB-MC2 · miles de cuentas en cripto y memecoins, resultados

Generado por `herramientas/miles.py historia`. Costos incluidos. 1 pb = 0,01 % del capital de la cuenta.

Aprendizaje: 2021-01-13 a 2022-12-31 (718 sesiones). Examen: 2023-01-01 a 2024-12-31 (731 sesiones), con las 20 elegidas de nuevo cada 20 sesiones usando solo lo anterior.

| prueba | pb por sesión | IC 90 % | p |
|---|---:|---|---:|
| H1, las elegidas ganan aparte de lo que da BTC | +1.90 | -3.21 a +7.73 | 0.271 |
| H2, las elegidas ganan dinero tras costos | +4.15 | -1.19 a +10.63 | 0.135 |
| H3, las elegidas superan a las monedas elegidas igual | +7.10 | +2.75 a +11.38 | 0.005 |

**Veredicto (hacen falta las tres al 2.5 %): no pasa.**

## Elegidas por año

| año | elegidas | aparte de BTC | monedas elegidas |
|---|---:|---:|---:|
| 2023 | -0.08 | -2.93 | -5.40 |
| 2024 | +8.38 | +6.72 | +1.96 |

## La suerte, en números

| | caminos con razones | monedas |
|---|---:|---:|
| cuentas que operaron | 1985 | 500 |
| ganan en 2023–2024 | 18.6 % | 2.6 % |
| ganan en los dos periodos | 11.0 % | 1.2 % |
| la mejor en 2021–2022 (US$ por 1.000) | +1647 | +833 |
| esa misma en 2023–2024 | +382 | -559 |
| parecido entre un periodo y el otro (correlación) | +0.97 | +0.99 |
| neto por sesión, media (pb) | -27.14 | -45.78 |
| antes de costos (pb) | +3.65 | +1.71 |

## ¿Sirve abrir varias a la vez en un mismo mercado?

Descriptivo. Las cuentas no son gemelas exactas, pero el sorteo reparte todo lo demás.

| tope por mercado | cuentas | ganan | neto por sesión (pb) | operaciones por sesión | neto por dólar operado (pb) | peor caída media |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 506 | 15 % | -44.98 | 2.8 | -74.82 | US$ -6962 |
| 3 | 510 | 18 % | -25.34 | 5.4 | -71.91 | US$ -4078 |
| 6 | 460 | 19 % | -21.47 | 9.3 | -71.97 | US$ -3456 |
| 10 | 509 | 19 % | -16.33 | 11.8 | -70.87 | US$ -2661 |

## Las cuentas libres: entrar todas las veces que quieran, sin límite de dinero

Mismos caminos, con y sin tope. Las libres ponen US$ 100 en cada entrada.

| grupo | operaciones por sesión | neto por dólar operado (pb), 2021–2022 | 2023–2024 | dinero en uso, máximo medio | peor caída media |
|---|---:|---:|---:|---:|---:|
| caminos con tope | 7.0 | -73.91 | -72.96 | US$ 803 | US$ -4,580 |
| los mismos, libres | 44.4 | -59.05 | -51.57 | US$ 38,377 | US$ -49,068 |
| monedas con tope | 10.0 | -83.50 | -77.87 | US$ 700 | US$ -7,920 |
| las mismas, libres | 12.5 | -83.05 | -67.93 | US$ 3,186 | US$ -15,081 |

- **H4, entrar sin tope rinde más por dólar que con tope (2023–2024):** -40.89 pb, IC 90 % -54.30 a -27.72, p 1.000. No pasa.
- Las 5 libres elegidas cada 20 sesiones: US$ -1.44 por sesión cada una (p 0.657); aparte de BTC, US$ -3.18 (p 0.850); contra monedas libres elegidas igual, US$ +0.15 (p 0.484). Descriptivo.

## Por forma de salir

| salida | cuentas | ganan | neto por sesión (pb) |
|---|---:|---:|---:|
| a los 30 min | 174 | 4 % | -79.01 |
| a las 2 h | 163 | 7 % | -48.40 |
| al cierre | 165 | 30 % | -12.59 |
| al cierre de mañana | 154 | 44 % | -2.12 |
| al cierre de pasado mañana | 153 | 76 % | +2.07 |
| stop 1, objetivo 2, o al cierre | 177 | 3 % | -56.26 |
| stop 1, objetivo 2, o mañana | 159 | 13 % | -10.28 |
| stop 1, objetivo 2, o pasado mañana | 183 | 13 % | -6.48 |
| stop móvil 1,5, o al cierre | 173 | 5 % | -37.80 |
| stop móvil 1,5, o pasado mañana | 161 | 11 % | -6.25 |
| stop 2, objetivo 1, o al cierre | 167 | 2 % | -48.32 |
| stop 2, objetivo 1, o mañana | 156 | 16 % | -11.24 |

## ¿Se cumple el porqué?

A las 2 horas, aparte de lo que se movió BTC y antes de costos (la ida y vuelta cuesta unos 85 pb). La unidad es la sesión. Descriptivo.

| porqué | hacia dónde | casos | se cumplió 2021–2022 | 2023–2024 | se movió 2021–2022 (pb) | 2023–2024 (pb) | t 2023–2024 |
|---|---|---:|---:|---:|---:|---:|---:|
| rebote desde 2.0 del VWAP | al alza | 384 | 66.7 % | 71.5 % | +156.9 | +110.6 | +2.1 |
| rebote desde 1.5 del VWAP | al alza | 1025 | 61.7 % | 61.4 % | +80.8 | +41.7 | +3.9 |
| BTC se movió 1.0 y este aún no | al alza | 25602 | 51.6 % | 47.1 % | +7.1 | -2.7 | -1.0 |
| vela grande con volumen 3.0 | al alza | 22937 | 47.0 % | 48.2 % | +7.1 | +6.4 | +2.1 |
| rompe el rango de la primera media hora con volumen 1.5 | al alza | 17288 | 46.2 % | 45.6 % | +6.3 | +0.5 | -1.7 |
| vela grande con volumen 2.0 | al alza | 26173 | 47.4 % | 47.6 % | +5.8 | +3.3 | +1.0 |
| rompe el rango de la primera media hora con volumen 0.0 | al alza | 26810 | 47.2 % | 45.7 % | +5.7 | -0.3 | -1.6 |
| rompe el extremo del día con volumen 2.5 | al alza | 18558 | 45.3 % | 45.0 % | +5.6 | +2.3 | -2.2 |
| impulso de 30 min mayor que 2.0 | al alza | 21851 | 46.7 % | 46.6 % | +5.0 | +3.1 | +0.5 |
| BTC se movió 1.5 y este aún no | al alza | 22213 | 51.1 % | 47.9 % | +5.0 | -0.0 | +0.3 |
| rebote desde 2.0 del VWAP | a la baja | 330 | 53.6 % | 56.1 % | +4.9 | -5.0 | +0.7 |
| rompe el extremo del día con volumen 1.5 | al alza | 22162 | 45.5 % | 45.0 % | +4.3 | +0.6 | -2.1 |
| impulso de 60 min mayor que 2.0 | al alza | 18090 | 46.0 % | 46.1 % | +4.2 | +4.2 | -0.6 |
| rompe el extremo del día con volumen 1.0 | al alza | 23985 | 46.0 % | 45.4 % | +4.1 | +1.7 | -1.1 |
| de los más fuertes o débiles frente a BTC, 0.5 | al alza | 11967 | 44.6 % | 43.8 % | +3.9 | +0.9 | -0.6 |
| tendencia, precio a más de 1.0 del VWAP | al alza | 7998 | 45.3 % | 44.9 % | +3.9 | +5.8 | -1.2 |
| 4 de 7 temporalidades de acuerdo | al alza | 25250 | 46.6 % | 45.3 % | +3.9 | +0.0 | -0.5 |
| lejos de su apertura, 1.0 | al alza | 14126 | 45.3 % | 45.8 % | +3.4 | +4.1 | -2.3 |
| tendencia, precio a más de 0.5 del VWAP | al alza | 22180 | 45.9 % | 46.6 % | +3.1 | +2.8 | -1.0 |
| tendencia, precio a más de 0.25 del VWAP | al alza | 28930 | 47.2 % | 46.4 % | +2.9 | +0.1 | -0.5 |
| 4 de 6 lecturas juntas | al alza | 15559 | 43.7 % | 44.5 % | +2.8 | +2.6 | -2.0 |
| rebote desde 1.5 del VWAP | a la baja | 946 | 50.0 % | 52.3 % | +2.8 | -5.6 | -0.5 |
| 3 de 6 lecturas juntas | al alza | 20314 | 44.3 % | 45.3 % | +2.5 | +1.3 | -2.0 |
| impulso de 30 min mayor que 1.0 | al alza | 29874 | 47.6 % | 47.2 % | +2.3 | +1.5 | +0.7 |
| impulso de 120 min mayor que 2.0 | al alza | 13541 | 46.0 % | 45.7 % | +2.2 | +3.0 | -1.6 |
| de los más fuertes o débiles frente a BTC, 1.0 | al alza | 7008 | 43.4 % | 43.5 % | +1.9 | +5.6 | -0.4 |
| última hora y media, el día va 0.5 | al alza | 8722 | 45.4 % | 50.3 % | +1.9 | +7.7 | +1.2 |
| 6 de 7 temporalidades de acuerdo | a la baja | 8266 | 48.6 % | 47.6 % | +1.8 | -0.5 | -0.7 |
| última hora y media, el día va 0.0 | al alza | 16100 | 46.4 % | 49.2 % | +1.7 | +5.1 | +2.1 |
| tendencia, precio a más de 1.5 del VWAP | al alza | 2693 | 45.3 % | 44.6 % | +1.6 | +5.8 | -2.1 |
| lejos de su apertura, 1.5 | al alza | 7838 | 44.5 % | 44.4 % | +0.5 | +4.7 | -3.5 |
| 5 de 7 temporalidades de acuerdo | a la baja | 17674 | 48.6 % | 49.0 % | -0.0 | -0.1 | -1.2 |
| 5 de 7 temporalidades de acuerdo | al alza | 15883 | 44.5 % | 44.3 % | -0.8 | -2.2 | -1.9 |
| 6 de 7 temporalidades de acuerdo | al alza | 6849 | 45.6 % | 44.5 % | -1.5 | -2.2 | -1.3 |
| impulso de 60 min mayor que 1.0 | al alza | 29135 | 45.5 % | 46.0 % | -1.7 | +1.6 | +0.7 |
| lejos de su apertura, 2.0 | al alza | 4280 | 44.9 % | 45.0 % | -1.7 | +5.2 | -3.2 |
| impulso de 120 min mayor que 1.0 | al alza | 27165 | 44.6 % | 45.2 % | -2.0 | +0.8 | -0.2 |
| última hora y media, el día va 0.0 | a la baja | 16511 | 49.7 % | 47.4 % | -2.3 | -5.2 | -3.1 |
| BTC se movió 1.0 y este aún no | a la baja | 24711 | 53.1 % | 54.7 % | -4.6 | +2.9 | +1.7 |
| BTC se movió 1.5 y este aún no | a la baja | 20518 | 52.1 % | 54.1 % | -4.7 | +1.8 | +1.4 |
| rompe el extremo del día con volumen 1.5 | a la baja | 22771 | 47.9 % | 48.9 % | -5.0 | -1.4 | -3.3 |
| rompe el extremo del día con volumen 1.0 | a la baja | 24289 | 47.5 % | 49.8 % | -5.8 | -0.7 | -2.7 |
| impulso de 30 min mayor que 1.0 | a la baja | 29831 | 48.8 % | 52.3 % | -6.3 | +1.1 | +0.6 |
| última hora y media, el día va 0.5 | a la baja | 9036 | 46.3 % | 43.1 % | -6.4 | -8.7 | -1.6 |
| impulso de 60 min mayor que 1.0 | a la baja | 29109 | 48.6 % | 50.8 % | -6.5 | +0.3 | -0.0 |
| rompe el rango de la primera media hora con volumen 0.0 | a la baja | 26672 | 47.5 % | 50.8 % | -7.3 | +0.3 | -1.3 |
| rompe el extremo del día con volumen 2.5 | a la baja | 19602 | 46.9 % | 47.3 % | -7.6 | -4.1 | -4.9 |
| rompe el rango de la primera media hora con volumen 1.5 | a la baja | 18012 | 47.8 % | 49.7 % | -7.7 | -1.8 | -1.5 |
| vela grande con volumen 2.0 | a la baja | 26858 | 48.2 % | 50.8 % | -8.0 | -1.5 | -0.8 |
| 4 de 7 temporalidades de acuerdo | a la baja | 26275 | 46.7 % | 49.7 % | -8.3 | -1.2 | -1.2 |
| impulso de 120 min mayor que 1.0 | a la baja | 27371 | 47.7 % | 50.4 % | -8.4 | -0.8 | -0.6 |
| 4 de 6 lecturas juntas | a la baja | 16463 | 45.8 % | 46.0 % | -9.6 | -5.8 | -5.7 |
| tendencia, precio a más de 0.25 del VWAP | a la baja | 29035 | 46.6 % | 51.3 % | -10.0 | +1.9 | +0.5 |
| vela grande con volumen 3.0 | a la baja | 24225 | 47.6 % | 49.6 % | -10.4 | -3.5 | -1.8 |
| 3 de 6 lecturas juntas | a la baja | 21540 | 46.4 % | 47.2 % | -10.7 | -3.1 | -3.8 |
| impulso de 30 min mayor que 2.0 | a la baja | 22325 | 47.4 % | 48.4 % | -11.0 | -6.0 | -3.7 |
| tendencia, precio a más de 0.5 del VWAP | a la baja | 23039 | 45.1 % | 49.2 % | -12.1 | -0.3 | -2.3 |
| impulso de 60 min mayor que 2.0 | a la baja | 18409 | 45.9 % | 47.3 % | -14.9 | -6.9 | -3.4 |
| de los más fuertes o débiles frente a BTC, 0.5 | a la baja | 11461 | 44.9 % | 48.9 % | -15.9 | -5.4 | -4.1 |
| lejos de su apertura, 1.0 | a la baja | 14595 | 43.4 % | 45.5 % | -18.1 | -8.9 | -5.9 |
| de los más fuertes o débiles frente a BTC, 2.0 | al alza | 2264 | 40.4 % | 43.8 % | -19.6 | -1.2 | -1.6 |
| impulso de 120 min mayor que 2.0 | a la baja | 13960 | 43.7 % | 44.4 % | -20.8 | -8.7 | -4.0 |
| de los más fuertes o débiles frente a BTC, 1.0 | a la baja | 5497 | 44.6 % | 46.4 % | -28.0 | -11.5 | -5.2 |
| lejos de su apertura, 1.5 | a la baja | 8034 | 40.7 % | 41.0 % | -31.7 | -19.8 | -5.3 |
| tendencia, precio a más de 1.0 del VWAP | a la baja | 8602 | 40.4 % | 40.1 % | -35.4 | -17.3 | -6.6 |
| lejos de su apertura, 2.0 | a la baja | 4326 | 38.7 % | 37.8 % | -57.1 | -29.6 | -5.4 |
| tendencia, precio a más de 1.5 del VWAP | a la baja | 3124 | 38.4 % | 36.6 % | -79.8 | -35.2 | -3.1 |
| de los más fuertes o débiles frente a BTC, 2.0 | a la baja | 1112 | 38.3 % | 40.9 % | -112.3 | -45.7 | -4.1 |

## Las 10 primeras de la última ronda

| cuenta | qué hace | 2021–2022 (US$) | 2023–2024 (US$) |
|---|---|---:|---:|
| camino-1721 | sigue «de los más fuertes o débiles frente a BTC, 1.0»; de 16 a 24 h; grandes; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 3 a la vez por mercado | +429 | +344 |
| camino-0403 | va en contra de «vela grande con volumen 3.0»; todo el día; memecoins; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +1106 | +1162 |
| camino-0710 | va en contra de «vela grande con volumen 2.0»; de 8 a 16 h; memecoins; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 10 a la vez por mercado | +732 | +614 |
| camino-0195 | va en contra de «lejos de su apertura, 2.0»; de 0 a 8 h; memecoins; solo si 4 de 7 temporalidades a favor; sale stop 1, objetivo 2, o mañana; hasta 6 a la vez por mercado | +104 | +82 |
| camino-1023 | sigue «6 de 7 temporalidades de acuerdo»; de 16 a 24 h; memecoins; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 10 a la vez por mercado | +680 | +346 |
| camino-1704 | sigue «6 de 7 temporalidades de acuerdo»; de 0 a 8 h; memecoins; sale al cierre de pasado mañana; hasta 10 a la vez por mercado | +1056 | +487 |
| camino-1164 | va en contra de «tendencia, precio a más de 1.5 del VWAP»; de 8 a 16 h; todas; solo si 4 de 7 temporalidades a favor; sale al cierre de mañana; hasta 3 a la vez por mercado | +34 | +170 |
| camino-1592 | sigue «lejos de su apertura, 1.5»; de 16 a 24 h; memecoins; sale al cierre de mañana; hasta 10 a la vez por mercado | +493 | +498 |
| camino-1145 | va en contra de «impulso de 60 min mayor que 2.0»; de 8 a 16 h; otras; solo si 4 de 7 temporalidades a favor; sale al cierre de pasado mañana; hasta 6 a la vez por mercado | +35 | +353 |
| camino-1129 | sigue «tendencia, precio a más de 1.5 del VWAP»; todo el día; memecoins; solo si el mercado va para ese lado; sale al cierre de pasado mañana; hasta 1 a la vez por mercado | +772 | +620 |
