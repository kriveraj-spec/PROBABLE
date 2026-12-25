# LAB-R2 · resultados

Generado por `herramientas/labr2.py` con el protocolo de `investigacion/LAB_R2.md` (subido antes de la corrida). En pb por día con operación o posición (promedio de los activos de ese día). «Exceso» resta lo que da el azar comparable, y el costo; «neto» solo el costo.

| idea | tramo | días | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | p |
|---|---|---:|---:|---:|---:|---:|---:|
| S1 bala de plata (ICT) | 2016–21 | 1313 | -3.7 | -3.7 | -10.5 | -13.6 | 0.9924 |
| S1 bala de plata (ICT) | 2022–24 | 653 | -6.2 | -5.9 | -9.1 | -16.5 | 0.9992 |
| S2 Smash Day de Larry Williams | 2016–21 | 1502 | +0.6 | -1.3 | +0.2 | -11.1 | 0.3208 |
| S2 Smash Day de Larry Williams | 2022–24 | 753 | +2.0 | +1.3 | +1.6 | -7.0 | 0.0426 |
| S3 lunes de caída en acciones con tendencia | 2016–21 | 943 | +5.8 | +14.4 | +4.3 | -23.0 | 0.0880 |
| S3 lunes de caída en acciones con tendencia | 2022–24 | 537 | +3.5 | +7.4 | +2.0 | -21.2 | 0.2585 |

## Veredicto (Holm al 5 % sobre tres)

- S1 bala de plata (ICT): **no pasa** · 4954 entradas en total
- S2 Smash Day de Larry Williams: **no pasa** · 4897 entradas en total
- S3 lunes de caída en acciones con tendencia: **no pasa** · 1540 entradas en total

## Acierto de la bala de plata (antes de costos)

- 2016–21: 3176 operaciones; termina ganando 50.1 %; el azar con el mismo stop y objetivo, 47.4 %; promedio por operación -3.7 pb netos
- 2022–24: 1778 operaciones; termina ganando 49.2 %; el azar con el mismo stop y objetivo, 48.7 %; promedio por operación -5.1 pb netos

## Exceso medio por año (descriptivo)

- S1 bala de plata (ICT): 2016: -7.3 · 2017: -4.5 · 2018: -4.2 · 2019: -7.0 · 2020: +5.0 · 2021: -4.2 · 2022: -5.1 · 2023: -11.1 · 2024: -2.0
- S2 Smash Day de Larry Williams: 2016: +0.7 · 2017: +0.1 · 2018: +4.5 · 2019: +1.2 · 2020: -3.4 · 2021: +1.0 · 2022: +1.6 · 2023: +1.8 · 2024: +2.4
- S3 lunes de caída en acciones con tendencia: 2016: +45.9 · 2017: -6.7 · 2018: +12.1 · 2019: -0.1 · 2020: +17.4 · 2021: +1.6 · 2022: -5.0 · 2023: +3.4 · 2024: +10.0

## Datos

- S1: velas de 1 minuto SIP de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD
- S2: 79 activos, barras diarias SIP
- S3: las acciones del universo de 79, que son empresas que siguen existiendo hoy; por eso el juicio es contra tener la misma acción un día cualquiera
