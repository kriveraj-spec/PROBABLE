# LAB-75 · resultados

Generado por `herramientas/lab75.py` con el protocolo de `investigacion/LAB75.md` (fusionado antes de la corrida).

| prueba | tramo | ventanas | media neta (pb) | gana % | p |
|---|---|---:|---:|---:|---:|
| T1 roll USO (corto) | 2016–21 | 72 | +30.1 | 42 | 0.340 |
| T1 roll USO (corto) | 2022–24 | 36 | -136.3 | 33 | 0.986 |
| T2 roll UNG (corto) | 2016–21 | 72 | -76.1 | 43 | 0.831 |
| T2 roll UNG (corto) | 2022–24 | 36 | -206.8 | 44 | 0.899 |
| T3 rebalanceo en 4 pares | 2016–21 | 71 | +49.5 | 59 | 0.030 |
| T3 rebalanceo en 4 pares | 2022–24 | 36 | +67.9 | 72 | 0.004 |

Holm sobre 3 (α 0,05; exige además el mismo signo en 2016–21):

- T1 roll USO (corto): **no pasa**
- T2 roll UNG (corto): **no pasa**
- T3 rebalanceo en 4 pares: **PASA**

Por par (descriptivo, 2022–24):

- EFA−TLT: 36 meses, +100.2 pb, gana 67 %, p 0.001
- IWM−TLT: 36 meses, +96.0 pb, gana 69 %, p 0.010
- QQQ−TLT: 36 meses, +54.7 pb, gana 67 %, p 0.111
- SPY−IEF: 36 meses, +20.6 pb, gana 53 %, p 0.250

## Cuenta simulada en dólares (descriptivo, retrospectivo; solo base + rebalanceo, sin Fed ni subastas)

¼ de Kelly estimado con 2016–21: pata de 100% del capital.

| cuenta | tramo | capital inicial | final | caída máx. |
|---|---|---:|---:|---:|
| SPY comprado y mantenido | 2016–21 | 12,000 | 31,341.64 | 33.8% |
| SPY comprado y mantenido | 2022–24 | 12,000 | 15,472.36 | 24.5% |
| US$ 12.000 con margen: base + rebalanceo | 2016–21 | 12,000 | 30,268.29 | 30.9% |
| US$ 12.000 con margen: base + rebalanceo | 2022–24 | 12,000 | 17,252.58 | 15.0% |
| US$ 12.000 con margen + freno por racha | 2016–21 | 12,000 | 28,256.57 | 33.8% |
| US$ 12.000 con margen + freno por racha | 2022–24 | 12,000 | 17,131.11 | 16.1% |
| US$ 12.000 con margen, ¼ de Kelly (pata 100%) | 2016–21 | 100 | 334.54 | 28.4% |
| US$ 12.000 con margen, ¼ de Kelly (pata 100%) | 2022–24 | 100 | 177.15 | 13.9% |
| US$ 100 sin margen ni cortos | 2016–21 | 100 | 244.00 | 30.9% |
| US$ 100 sin margen ni cortos | 2022–24 | 100 | 137.37 | 15.9% |

Nota (20-dic, tras la corrida): la fila «¼ de Kelly» se imprimió con capital inicial 100 por un error de etiqueta (el nombre contiene «100»). Léase como múltiplo: ×3,35 en 2016–21 y ×1,77 en 2022–24 (SPY ×2,61 y ×1,29). Ese ¼ de Kelly topado en 100 % por pata implica mucho apalancamiento; no se adopta. El freno por racha resta en ambos tramos: no se adopta.
