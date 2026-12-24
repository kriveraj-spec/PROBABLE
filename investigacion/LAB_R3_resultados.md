# LAB-R3 · resultados: ¿el POC intacto es un imán?

Generado por `herramientas/labr3.py` con el protocolo de `investigacion/LAB_R3.md` (subido antes de la corrida). La comparación es con precios igual de lejos y al mismo lado que no eran el POC.

| prueba | tramo | días | diferencia con el azar | neto | p |
|---|---|---:|---:|---:|---:|
| M1 el precio vuelve al POC intacto | 2016–21 | 1340 | +0.6 puntos |  | 0.2680 |
| M1 el precio vuelve al POC intacto | 2022–24 | 657 | -0.9 puntos |  | 0.7093 |
| M2 ir hacia el POC intacto deja dinero | 2016–21 | 1303 | -13.9 pb | -20.8 pb | 0.9132 |
| M2 ir hacia el POC intacto deja dinero | 2022–24 | 644 | -17.7 pb | -9.6 pb | 0.9255 |

## Veredicto (Holm al 5 % sobre dos)

- M1 el precio vuelve al POC intacto: **no pasa**
- M2 ir hacia el POC intacto deja dinero: **no pasa**

## Con qué frecuencia vuelve en 5 sesiones

| tramo | distancia (rangos diarios) | casos | POC intacto | otro precio |
|---|---|---:|---:|---:|
| 2016–21 | todas | 4814 | 56.8 % | 56.3 % |
| 2016–21 | menos de 0,5 | 1155 | 77.7 % | 78.9 % |
| 2016–21 | 0,5 a 1 | 1764 | 61.2 % | 60.1 % |
| 2016–21 | más de 1 | 1895 | 39.8 % | 39.1 % |
| 2022–24 | todas | 2392 | 56.3 % | 57.1 % |
| 2022–24 | menos de 0,5 | 496 | 80.2 % | 80.7 % |
| 2022–24 | 0,5 a 1 | 930 | 63.4 % | 64.3 % |
| 2022–24 | más de 1 | 966 | 37.2 % | 38.1 % |

## Solo QQQ, el fondo del Nasdaq 100 (descriptivo, no decide)

| prueba | tramo | días | diferencia con el azar | neto | p |
|---|---|---:|---:|---:|---:|
| M1 el precio vuelve al POC intacto | 2016–21 | 668 | -0.1 puntos |  | 0.5358 |
| M1 el precio vuelve al POC intacto | 2022–24 | 310 | -3.8 puntos |  | 0.8787 |
| M2 ir hacia el POC intacto deja dinero | 2016–21 | 617 | -1.0 pb | -3.8 pb | 0.5411 |
| M2 ir hacia el POC intacto deja dinero | 2022–24 | 284 | -24.9 pb | -16.8 pb | 0.9098 |

## Diferencia por año (descriptivo)

- M1 el precio vuelve al POC intacto: 2016: +0.1 · 2017: +1.6 · 2018: -1.2 · 2019: -0.0 · 2020: +2.1 · 2021: +0.9 · 2022: -0.1 · 2023: -0.7 · 2024: -1.8
- M2 ir hacia el POC intacto deja dinero: 2016: -31.8 · 2017: +6.1 · 2018: -6.0 · 2019: -11.6 · 2020: -35.7 · 2021: -6.5 · 2022: -20.7 · 2023: +3.5 · 2024: -36.0

## Datos

- Velas de 1 minuto SIP de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD, sesión regular, 2016–2024
