# LAB-R1 · resultados

Generado por `herramientas/labr1.py` con el protocolo de `investigacion/LAB_R1.md` (subido antes de la corrida). En pb por día con señal (promedio de los activos de ese día). «Exceso» resta lo que da entrar un día cualquiera en el mismo activo, y el costo; «neto» solo el costo.

| idea | tramo | operaciones | días | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R1 cierre en el mínimo (IBS) | 2016–21 | 3381 | 825 | +5.4 | +10.6 | +0.0 | -27.1 | 0.1383 |
| R1 cierre en el mínimo (IBS) | 2022–24 | 1948 | 378 | +5.3 | +5.7 | -0.0 | -26.0 | 0.2379 |
| R2 martes de rebote | 2016–21 | 2757 | 270 | +14.4 | +18.2 | +9.2 | -16.8 | 0.0462 |
| R2 martes de rebote | 2022–24 | 1370 | 130 | -3.2 | -1.4 | -8.4 | -24.0 | 0.6482 |
| R3 barrido de liquidez (CRT) | 2016–21 | 34370 | 1509 | -8.1 | -8.7 | -13.9 | -23.4 | 1.0000 |
| R3 barrido de liquidez (CRT) | 2022–24 | 16778 | 752 | -6.0 | -6.0 | -11.8 | -21.5 | 0.9616 |
| R4 Oops de Larry Williams | 2016–21 | 27109 | 1509 | -9.2 | -9.8 | -14.8 | -21.9 | 1.0000 |
| R4 Oops de Larry Williams | 2022–24 | 13553 | 753 | -12.5 | -12.9 | -18.1 | -25.7 | 1.0000 |

## Acierto por operación (antes de costos)

| idea | tramo | acierta | entrar cualquier día |
|---|---|---:|---:|
| R1 cierre en el mínimo (IBS) | 2016–21 | 57.0 % | 53.4 % |
| R1 cierre en el mínimo (IBS) | 2022–24 | 53.3 % | 50.7 % |
| R2 martes de rebote | 2016–21 | 57.9 % | 53.4 % |
| R2 martes de rebote | 2022–24 | 51.4 % | 50.9 % |
| R3 barrido de liquidez (CRT) | 2016–21 | 48.9 % | 49.9 % |
| R3 barrido de liquidez (CRT) | 2022–24 | 49.5 % | 50.0 % |
| R4 Oops de Larry Williams | 2016–21 | 49.2 % | 49.6 % |
| R4 Oops de Larry Williams | 2022–24 | 48.6 % | 49.8 % |

## Veredicto (Holm al 5 % sobre cuatro)

- R1 cierre en el mínimo (IBS): **no pasa**
- R2 martes de rebote: **no pasa**
- R3 barrido de liquidez (CRT): **no pasa**
- R4 Oops de Larry Williams: **no pasa**

## Exceso medio por año (descriptivo)

- R1 cierre en el mínimo (IBS): 2016: +5 · 2017: +5 · 2018: -4 · 2019: +4 · 2020: +24 · 2021: -2 · 2022: -5 · 2023: +13 · 2024: +6
- R2 martes de rebote: 2016: +13 · 2017: -15 · 2018: +14 · 2019: +27 · 2020: +46 · 2021: +1 · 2022: +8 · 2023: -3 · 2024: -14
- R3 barrido de liquidez (CRT): 2016: -9 · 2017: -8 · 2018: +1 · 2019: -3 · 2020: -18 · 2021: -12 · 2022: -8 · 2023: -1 · 2024: -9
- R4 Oops de Larry Williams: 2016: -8 · 2017: -5 · 2018: -14 · 2019: -12 · 2020: -10 · 2021: -6 · 2022: -17 · 2023: -10 · 2024: -11

## Si se entra en la apertura siguiente (descriptivo, exceso en pb por día)

- R1: 2016–21 -0.6 · 2022–24 -3.6
- R2: 2016–21 +7.3 · 2022–24 -3.6
- R3: 2016–21 -6.4 · 2022–24 -3.3

## Datos

- 79 activos, 2264 sesiones de 2016-01-04 a 2024-12-31, barras diarias SIP ajustadas
