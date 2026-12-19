# LAB-71 · resultados

Generado por `herramientas/lab71.py` con el protocolo de `investigacion/LAB71.md` (fusionado antes de la corrida).
478 subastas de notas a 2, 3, 5 y 7 años (fiscaldata.treasury.gov). Rendimientos diarios cierre a cierre (barras SIP ajustadas). Juicio 2022–2024 con Holm sobre 3; además 2016–2021 debe ir en la misma dirección.

| hipótesis | activo | tramo | días evento | evento (pb/día) | resto (pb/día) | diferencia esperada (pb) | sube % | p |
|---|---|---|---:|---:|---:|---:|---:|---:|
| H1 subastas cortas | IEF | 2016–21 | 921 | +0.08 | +3.05 | +2.98 | 49.4 | 0.050 |
| H1 subastas cortas | IEF | 2022–24 | 472 | -2.71 | +0.16 | +2.87 | 47.7 | 0.247 |
| H2 fin de mes bonos | TLT | 2016–21 | 216 | +13.83 | +0.65 | +13.18 | 59.3 | 0.009 |
| H2 fin de mes bonos | TLT | 2022–24 | 108 | +9.27 | -7.50 | +16.76 | 58.3 | 0.046 |
| H3 ciclo Fed pares | SPY | 2016–21 | 783 | +3.92 | +10.26 | -6.34 | 54.0 | 0.868 |
| H3 ciclo Fed pares | SPY | 2022–24 | 399 | +5.16 | +2.66 | +2.49 | 54.1 | 0.380 |

## Veredicto

- **H1 subastas cortas**: no pasa (p 2022–24 0.247, Holm no, 2016–21 +2.98 pb)
- **H2 fin de mes bonos**: no pasa (p 2022–24 0.046, Holm no, 2016–21 +13.18 pb)
- **H3 ciclo Fed pares**: no pasa (p 2022–24 0.380, Holm no, 2016–21 -6.34 pb)

## Descriptivo (no decide)

| marca | activo | 2016–21 dif (pb) | 2022–24 dif (pb) | p 2022–24 |
|---|---|---:|---:|---:|
| H1 subastas cortas | TLT | +4.76 | +3.38 | 0.341 |
| H2 fin de mes bonos | IEF | +7.65 | +11.84 | 0.011 |
| H3 sin víspera ni día Fed | SPY | -6.92 | -0.07 | 0.520 |
