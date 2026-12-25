# LAB-MM1 · resultados

Generado por `herramientas/labmm1.py` con el protocolo de `investigacion/LAB_MM1.md` (subido antes de la corrida). En pb por evento, después de costos. «Exceso» es igual al neto salvo en M3, donde además resta la subida media de la moneda. «Error» es el error típico agrupado por mes.

| prueba | tramo | eventos | neto | exceso | error | con costo doble | sin el mejor 10 % | peor | gana % | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 países de noche | 2016–21 | 568 | -2.1 | -2.1 | 1.8 | -10.8 | -14.2 | -390 | 46 | 0.8683 |
| M1 países de noche | 2022–24 | 417 | -3.9 | -3.9 | 3.3 | -12.6 | -16.5 | -377 | 45 | 0.8774 |
| M2 prima de volatilidad | 2016–21 | 273 | -14.9 | -14.9 | 7.5 | -22.6 | -34.0 | -916 | 47 | 0.9799 |
| M2 prima de volatilidad | 2022–24 | 153 | +6.2 | +6.2 | 10.1 | -2.7 | -20.8 | -646 | 51 | 0.2720 |
| M3 tendencia en cripto | 2016–21 | 275 | +227.1 | +66.3 | 62.8 | +60.1 | -166.5 | -3108 | 45 | 0.1496 |
| M3 tendencia en cripto | 2022–24 | 157 | +52.9 | +32.9 | 41.8 | +26.2 | -90.0 | -2014 | 33 | 0.2175 |
| M4 petróleo y gas tras el inventario | 2016–21 | 567 | -12.0 | -12.0 | 5.9 | -21.2 | -43.0 | -764 | 46 | 0.9817 |
| M4 petróleo y gas tras el inventario | 2022–24 | 280 | +5.6 | +5.6 | 13.0 | -3.7 | -33.2 | -600 | 54 | 0.3474 |
| M5 parejas parecidas | 2016–21 | 1749 | -10.9 | -10.9 | 5.2 | -24.4 | -69.2 | -2147 | 46 | 0.9826 |
| M5 parejas parecidas | 2022–24 | 883 | +6.8 | +6.8 | 8.1 | -6.7 | -43.9 | -1488 | 50 | 0.2060 |

## Veredicto (Holm al 5 % sobre 5)

- M1 países de noche: **no pasa**
- M2 prima de volatilidad: **no pasa**
- M3 tendencia en cripto: **no pasa**
- M4 petróleo y gas tras el inventario: **no pasa**
- M5 parejas parecidas: **no pasa**

## Exceso medio por año (descriptivo)

- M1 países de noche: 2016: -8 · 2017: -4 · 2018: -1 · 2019: -5 · 2020: +2 · 2021: -1 · 2022: -5 · 2023: -11 · 2024: +8
- M2 prima de volatilidad: 2016: +9 · 2017: -1 · 2018: -43 · 2019: -10 · 2020: -30 · 2021: -16 · 2022: +47 · 2023: +12 · 2024: -39
- M3 tendencia en cripto: 2016: -67 · 2017: +516 · 2018: -185 · 2019: -126 · 2020: +94 · 2021: +59 · 2022: -3 · 2023: +44 · 2024: +58
- M4 petróleo y gas tras el inventario: 2016: -11 · 2017: -16 · 2018: -4 · 2019: -15 · 2020: -23 · 2021: -4 · 2022: +21 · 2023: -4 · 2024: -1
- M5 parejas parecidas: 2016: -5 · 2017: -4 · 2018: -20 · 2019: +3 · 2020: -24 · 2021: -14 · 2022: -12 · 2023: +15 · 2024: +19

## Datos y detalle (descriptivo)

- Diarias: 2264 sesiones; símbolos con menos del 99 %: {'GDXJ': 0.9637809187279152}
- M4, la misma regla en días sin informe, antes de costos (pb): USO +2.2, UNG -2.7
- M5: 10 de 24 parejas ganan en 2022–24: WMT/TGT +143, PG/CL +74, GLD/SLV +41, COP/EOG +40, MRK/PFE +28, SLB/HAL +28, GDX/GDXJ +17, UPS/FDX +14, EWA/EWC +12, JPM/BAC +3, GS/MS -1, EWI/EWP -2, FCX/SCCO -4, FXI/MCHI -5, T/VZ -9, EWT/EWY -10, EWG/EWQ -12, XOM/CVX -13, LMT/NOC -13, USO/BNO -18, HD/LOW -29, UNP/CSX -32, KO/PEP -35, V/MA -47
