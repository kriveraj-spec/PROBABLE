# LAB-T2 · resultados

Generado por `herramientas/labt2.py` con el protocolo de `investigacion/LAB_T2.md` (fusionado antes de la corrida).
Fuentes: H.4.1 RESPPA_N.WW («Assets: Total Assets: Total assets: Wednesday level Assets: Total Assets: Total assets: Wednesday le») en lugar de WALCL; H.4.1 RESPPLLDT_N.WW («Liabilities and Capital: Liabilities: Deposits with F.R. Banks, other than reserve balances: U.S. Tr») en lugar de WDTGAL; H.4.1 RESPPLLR_N.WW («Liabilities and Capital: Liabilities: Reverse repurchase agreements: Wednesday level Liabilities and») en lugar de RRPONTSYD.
Semanas de 5 sesiones desde la primera sesión tras cada H.4.1, 2016–2024, promedio de SPY, QQQ, IWM, DIA. Holm sobre 2.

| hipótesis | semanas tras subida | media tras subida (pb) | media tras bajada (pb) | diferencia (pb) | sube | p | ¿pasa? | 2016–19 | 2020–21 | 2022–24 |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| H1 liquidez neta | 258 | +7.6 | -4.8 | +12.4 | 55 % | 0.3064 | no | +41.5 | -17.3 | -22.7 |
| H2 activos de la Fed | 238 | -28.1 | +28.9 | -56.9 | 52 % | 0.9913 | no | -72.3 | -95.5 | -31.2 |

Descriptivo TLT (diferencia tras subida − tras bajada): liquidez neta -7.6 pb, activos +14.2 pb.

## Lectura (Claude, 13-dic)

- **No pasa ninguna.** La liquidez neta da +12,4 pb a favor pero con p 0,31 y signos opuestos por bloques (+41,5 en 2016–19; −17,3 y −22,7 después). Los activos de la Fed van **al revés** (−56,9 pb, p 0,99): la Fed compra en las crisis (marzo de 2020), justo antes de semanas malas.
- FRED no respondió a la nube; los datos salieron del paquete H.4.1 de la propia Reserva Federal (series indicadas arriba, nivel del miércoles).
- Lección L46 para el cerebro: la liquidez semanal de la Fed no dice hacia dónde va la semana siguiente. La frase de Druckenmiller puede valer a meses o como contexto, no como señal de días. No se suma a `senales_validadas.json`.
