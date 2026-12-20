# LAB-76 (FLUJOS-01) · resultados

Generado por `herramientas/lab76.py` con el protocolo de Codex `investigacion/FLUJOS_01_PRE.md` y la adenda `investigacion/FLUJOS_01_ADENDA.md` (fusionados antes de la corrida). Media por evento en pb; p por permutación de signos por mes; Holm al 5 % sobre las seis p de juicio.

| prueba | cobertura | tramo | eventos | bruto | neto | neto con coste doble | gana % | p |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 1 ETF apalancados (continuación SPY) | 100% | 2016–21 | 704 | +1.4 | -1.0 | -3.3 | 42 | 0.6361 |
| 1 ETF apalancados (continuación SPY) | 100% | 2022–24 | 367 | -0.1 | -2.5 | -4.8 | 47 | 0.9346 |
| 2 S&P 500 trimestral (SPY − IWM) | 100% | 2016–21 | 23 | -0.7 | -5.7 | -10.7 | 39 | 0.8663 |
| 2 S&P 500 trimestral (SPY − IWM) | 100% | 2022–24 | 12 | +6.8 | +1.8 | -3.2 | 50 | 0.3892 |
| 3 Russell de junio (largo IWM, corto SPY) | 100% | 2016–21 | 6 | -10.5 | -15.5 | -20.5 | 33 | 0.8125 |
| 3 Russell de junio (largo IWM, corto SPY) | 100% | 2022–24 | 3 | +15.7 | +10.7 | +5.7 | 67 | 0.3750 |
| 4 traspaso de futuros VX | 96% | 2016–21 | 70 | +83.5 | +22.9 | -37.8 | 53 | 0.2227 |
| 4 traspaso de futuros VX | 96% | 2022–24 | 32 | +32.4 | -24.8 | -82.0 | 53 | 0.7424 |
| 5 pensiones trimestrales (SPY − TLT) | 100% | 2016–21 | 23 | -11.4 | -18.6 | -25.8 | 48 | 0.6404 |
| 5 pensiones trimestrales (SPY − TLT) | 100% | 2022–24 | 12 | -26.7 | -33.9 | -41.0 | 50 | 0.6892 |
| 6 reembolso trimestral del Tesoro (corto TLT) | 0% | 2016–21 | 0 | +nan | +nan | +nan | nan | 1.0000 |
| 6 reembolso trimestral del Tesoro (corto TLT) | 0% | 2022–24 | 0 | +nan | +nan | +nan | nan | 1.0000 |

- 1 ETF apalancados (continuación SPY): **no pasa**
- 2 S&P 500 trimestral (SPY − IWM): **no pasa**
- 3 Russell de junio (largo IWM, corto SPY): **no pasa**
- 4 traspaso de futuros VX: **no pasa**
- 5 pensiones trimestrales (SPY − TLT): **no pasa**
- 6 reembolso trimestral del Tesoro (corto TLT): **no pasa**

## Auditoría adversaria de las señales que ya pasaron (diagnóstico, no cambia veredictos)

Juicio 2022–24. Neto, neto con coste doble, neto sin el 10 % de eventos más ganadores y p por permutación de signos por mes; luego la media neta por año (pb).

| señal | eventos 2022–24 | neto | coste doble | sin el mejor 10 % | p permutación | por año |
|---|---:|---:|---:|---:|---:|---|
| Víspera de la Fed (LAB-44) | 24 | +40.6 | +38.1 | +22.4 | 0.009 | 2016: -3 · 2017: +5 · 2018: +28 · 2019: -11 · 2020: +57 · 2021: -6 · 2022: +84 · 2023: +11 · 2024: +27 |
| TLT antes de subastas (LAB-50) | 51 | +70.3 | +67.5 | +20.8 | 0.048 | 2016: +30 · 2017: -27 · 2018: +37 · 2019: -1 · 2020: -1 · 2021: +38 · 2022: +139 · 2023: -26 · 2024: +97 |
| Rebalanceo SPY−TLT (LAB-74) | 36 | +83.2 | +78.0 | +39.3 | 0.015 | 2016: +12 · 2017: +86 · 2018: +169 · 2019: -26 · 2020: +71 · 2021: +37 · 2022: +127 · 2023: +0 · 2024: +122 |
| Rebalanceo 4 pares (LAB-75) | 36 | +67.9 | +60.9 | +31.1 | 0.006 | 2016: +54 · 2017: +39 · 2018: +133 · 2019: -21 · 2020: +65 · 2021: +28 · 2022: +91 · 2023: +28 · 2024: +85 |
