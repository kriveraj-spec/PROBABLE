# LAB-R10 · resultados: hueco invertido (IFVG) y bajo más bajo según su volumen

Generado por `herramientas/labr10.py` con el protocolo de `investigacion/LAB_R10.md` (subido antes de la corrida). En pb, promedio de cada día con operaciones. «Exceso» resta el costo y lo que da entrar a la misma hora y lado otro día, con el mismo stop y objetivo.

| idea | operaciones | acierta | al azar | exceso 1.ª mitad | exceso 2.ª mitad | exceso | neto | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I1 hueco invertido (video) | 20524 | 48.6 % | 49.4 % | -3.10 | -1.16 | -2.19 | -2.29 | 1.0000 |
| I2 rompe Asia, Londres o Nueva York (comentario) | 2087 | 52.0 % | 49.9 % | -2.74 | -0.27 | -1.60 | -1.56 | 1.0000 |
| V1 bajo más bajo con más volumen | 74097 | 47.4 % | 47.2 % | -8.59 | -2.99 | -5.76 | -5.97 | 1.0000 |
| V2 bajo más bajo con menos volumen | 46003 | 46.2 % | 45.4 % | -8.29 | -2.72 | -5.47 | -5.74 | 1.0000 |

## Veredicto (Holm al 5 % sobre cuatro)

- I1 hueco invertido (video): **no pasa**
- I2 rompe Asia, Londres o Nueva York (comentario): **no pasa**
- V1 bajo más bajo con más volumen: **no pasa**
- V2 bajo más bajo con menos volumen: **no pasa**

## Costo y tamaño (solo describe)

| idea | stop típico (pb) | costo (pb) | resultado antes de costos (veces lo arriesgado) |
|---|---:|---:|---:|
| I1 hueco invertido (video) | 10.0 | 2.22 | -0.028 |
| I2 rompe Asia, Londres o Nueva York (comentario) | 12.7 | 2.02 | +0.040 |
| V1 bajo más bajo con más volumen | 7.9 | 5.40 | -0.052 |
| V2 bajo más bajo con menos volumen | 5.7 | 4.97 | -0.077 |

## Exceso por año (pb; solo describe)

- I1 hueco invertido (video): 2011: -4.6 · 2012: -4.0 · 2013: -3.3 · 2014: -2.8 · 2015: -2.4 · 2016: -2.6 · 2017: -1.8 · 2018: -1.1 · 2019: -1.6 · 2020: -0.8 · 2021: -1.0 · 2022: -1.2 · 2023: -1.5 · 2024: -1.0
- I2 rompe Asia, Londres o Nueva York (comentario): 2011: -4.2 · 2012: -3.6 · 2013: -3.1 · 2014: -1.7 · 2015: -2.6 · 2016: -2.2 · 2017: -1.9 · 2018: -1.2 · 2019: -1.5 · 2020: +1.1 · 2021: +1.7 · 2022: -2.6 · 2023: -2.7 · 2024: +2.5
- V1 bajo más bajo con más volumen: 2016: -14.8 · 2017: -8.5 · 2018: -6.6 · 2019: -6.7 · 2020: -4.0 · 2021: -2.8 · 2022: -3.7 · 2023: -2.9 · 2024: -2.6
- V2 bajo más bajo con menos volumen: 2016: -15.5 · 2017: -7.8 · 2018: -6.4 · 2019: -5.9 · 2020: -3.6 · 2021: -2.6 · 2022: -2.8 · 2023: -2.9 · 2024: -2.7

## Datos

- I1 e I2: Nasdaq 100 por minuto (HistData, NSXUSD), casi 24 horas
- V1 y V2: velas de 1 minuto con todo el volumen (SIP) de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD
