# LAB-R8 · resultados: el calendario de energía en años que su autor no miró

Generado por `herramientas/labr8.py` con el protocolo de `investigacion/LAB_R8.md` (subido antes de la corrida). En pb por mes operado, con costos. «Exceso» resta además lo que da ese producto un mes cualquiera.

| idea | años | casos | exceso | neto | gana | p |
|---|---|---:|---:|---:|---:|---:|
| G1 calendario de energía | hasta 2000 | 59 | -172 | -76 | 44.1 % | 0.8292 |
| G1 calendario de energía | 2001–2011 | 72 | +113 | +119 | 56.9 % | 0.2244 |
| G1 calendario de energía | **hasta 2011, decide** | 131 | -15 | +31 | 51.1 % | 0.5473 |
| G1 calendario de energía | 2012–2024, ya visto por el autor | 85 | +462 | +485 | 67.1 % | 0.0001 |
| G2 calendario con filtro del VIX | hasta 2000 | 20 | -391 | -241 | 45.0 % | 0.8435 |
| G2 calendario con filtro del VIX | 2001–2011 | 35 | +396 | +395 | 60.0 % | 0.0483 |
| G2 calendario con filtro del VIX | **hasta 2011, decide** | 55 | +109 | +164 | 54.5 % | 0.2962 |
| G2 calendario con filtro del VIX | 2012–2024, ya visto por el autor | 43 | +601 | +628 | 69.8 % | 0.0005 |

## Veredicto (Holm al 5 % sobre dos)

- G1 calendario de energía: **no pasa**
- G2 calendario con filtro del VIX: **no pasa**

## G1 mes por mes, neto (pb; solo describe)

| mes y producto | casos hasta 2011 | hasta 2011 | 2012–2024 |
|---|---:|---:|---:|
| 02 gasolina | 17 | +280 | +361 |
| 04 gas | 18 | -89 | +533 |
| 05 gasolina | 16 | +221 | +311 |
| 06 petroleo | 27 | +44 | +271 |
| 08 gas | 18 | -423 | +509 |
| 11 petroleo | 21 | +251 | +377 |
| 12 gas | 14 | -105 | +1040 |

## Datos

- Futuros de NYMEX, primer y segundo contrato, diarios (EIA); VIX diario (Cboe)
