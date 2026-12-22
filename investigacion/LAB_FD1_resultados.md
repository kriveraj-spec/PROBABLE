# LAB-FD1 · resultados

Generado por `herramientas/labfd1.py` con el protocolo de `investigacion/LAB_FD1.md` (subido antes de la corrida). En pb por evento. «Exceso» resta la media de los días sin evento y el costo; «neto» solo el costo.

| prueba | tramo | eventos | exceso | neto | exceso con costo doble | exceso sin el mejor 10 % | gana % | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 cobertura de divisas | 2016–21 | 71 | -0.8 | -0.9 | -7.0 | -11.4 | 48 | 0.5523 |
| F1 cobertura de divisas | 2022–24 | 36 | -2.0 | -2.6 | -8.4 | -11.8 | 50 | 0.6003 |
| F2 pago de dividendos | 2016–21 | 157 | +27.2 | +31.3 | +26.4 | -9.6 | 62 | 0.0014 |
| F2 pago de dividendos | 2022–24 | 161 | -6.0 | -1.0 | -7.2 | -25.7 | 52 | 0.7466 |
| F3 inventario de gas | 2016–21 | 300 | +5.5 | +4.3 | -7.9 | -47.6 | 52 | 0.3647 |
| F3 inventario de gas | 2022–24 | 150 | +13.7 | +14.1 | +0.3 | -67.9 | 51 | 0.3365 |
| F4 efectivo de fin de mes | 2016–21 | 72 | +24.2 | +18.8 | +21.1 | -7.4 | 53 | 0.0877 |
| F4 efectivo de fin de mes | 2022–24 | 36 | +29.4 | +29.3 | +26.5 | -16.6 | 50 | 0.1824 |
| F5 rebalanceo entre países | 2016–21 | 71 | +20.5 | +19.9 | +10.2 | -4.8 | 56 | 0.0785 |
| F5 rebalanceo entre países | 2022–24 | 36 | +5.8 | +2.8 | -4.5 | -23.7 | 53 | 0.3958 |
| F6 informe WASDE | 2016–21 | 71 | +5.7 | +5.9 | -6.3 | -21.8 | 52 | 0.3701 |
| F6 informe WASDE | 2022–24 | 36 | -32.0 | -32.5 | -44.0 | -57.3 | 42 | 0.9033 |

## Veredicto (Holm al 5 % sobre seis)

- F1 cobertura de divisas: **no pasa**
- F2 pago de dividendos: **faltan datos**
- F3 inventario de gas: **no pasa**
- F4 efectivo de fin de mes: **no pasa**
- F5 rebalanceo entre países: **no pasa**
- F6 informe WASDE: **no pasa**

## Exceso medio por año (descriptivo)

- F1 cobertura de divisas: 2016: +1 · 2017: +18 · 2018: -10 · 2019: +1 · 2020: +15 · 2021: -29 · 2022: -11 · 2023: -10 · 2024: +15
- F2 pago de dividendos: 2019: -51 · 2020: +31 · 2021: +24 · 2022: -19 · 2023: +4 · 2024: -1
- F3 inventario de gas: 2016: -35 · 2017: -35 · 2018: +26 · 2019: +6 · 2020: +70 · 2021: +3 · 2022: +32 · 2023: -2 · 2024: +11
- F4 efectivo de fin de mes: 2016: +47 · 2017: -4 · 2018: +81 · 2019: +37 · 2020: -78 · 2021: +62 · 2022: +36 · 2023: +46 · 2024: +6
- F5 rebalanceo entre países: 2016: +65 · 2017: +30 · 2018: +3 · 2019: -6 · 2020: +52 · 2021: -18 · 2022: +54 · 2023: -24 · 2024: -12
- F6 informe WASDE: 2016: +18 · 2017: -39 · 2018: -21 · 2019: -30 · 2020: +36 · 2021: +67 · 2022: -35 · 2023: -51 · 2024: -10

## Datos

- Sesiones con precio, 2016–24: CORN 100.0 %, EEM 100.0 %, EFA 100.0 %, FXA 100.0 %, FXB 100.0 %, FXC 100.0 %, FXE 100.0 %, FXF 100.0 %, FXY 100.0 %, SOYB 100.0 %, SPY 100.0 %, UNG 100.0 %, WEAT 100.0 %
- Dividendos: 1349 pagos; 0 % de 70 empresas con 3 o más cada año
