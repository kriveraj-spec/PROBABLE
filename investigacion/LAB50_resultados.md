# LAB-50 · resultados

Generado por `herramientas/lab50.py` con el protocolo de `investigacion/LAB50.md` (fusionado antes de la corrida).
359 subastas a 10, 20 y 30 años (fiscaldata.treasury.gov), 2016–2024. Holm sobre las 2 hipótesis de TLT.

| activo | ventana | días | media ventana (pb) | resto (pb) | diferencia esperada (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| TLT | los 5 días que terminan en la subasta (cierre del día de la subasta incluido) | 1132 | -4.7 | +4.7 | +9.5 | 50 % | 0.0101 | sí | +8.2 | +11.3 | +9.1 |
| TLT | los 3 días siguientes a la subasta | 770 | -2.1 | +1.1 | -3.2 | 50 % | 0.7711 | no | -0.1 | +16.1 | -18.8 |
| SPY | los 5 días que terminan en la subasta (cierre del día de la subasta incluido) | 1132 | +6.3 | +5.7 | -0.5 | 56 % | 0.5455 | descriptivo | -5.0 | +6.4 | +0.8 |
| SPY | los 3 días siguientes a la subasta | 770 | +3.3 | +7.4 | -4.1 | 54 % | 0.7868 | descriptivo | -1.4 | -1.4 | -9.3 |

Diferencia esperada positiva = el bono baja antes y sube después, como predice la hipótesis. SPY es solo descriptivo.
