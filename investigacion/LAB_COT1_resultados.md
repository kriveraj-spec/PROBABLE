# LAB-COT1 · resultados: el índice COT de los comerciales («smart money»)

Generado por `herramientas/labcot1.py` con el protocolo de `investigacion/LAB_COT1.md` (subido antes de la corrida). Diseño = 13 mercados, 1993–2015. Juicio = 21 ETF, 2016–2024. 2025+ sellado. Neto de costos; cada mercado apunta a 10 % de volatilidad y la cartera es su promedio.

## Veredicto: NO PASA

- **H1** (índice de 52 semanas, el mejor de 1993–2015): diseño Sharpe -0.14, p 0.7582 (no pasa con Holm sobre 3); 2016–2024 Sharpe +0.19, p 0.2777 (no pasa).
- **H2** (mejor que la misma regla solo con el precio, 2016–2024): el control da Sharpe -0.64; diferencia con p 0.0182. PASA. Alpaca no da precios SIP antes de 2016 y el control necesita 52 semanas de arranque: la comparación usa solo las 2,012 sesiones que tienen los dos.

## Comerciales: comprar en 80 o más, vender en 20 o menos

| regla | pb por día | % al año | Sharpe | p | sesiones |
|---|---:|---:|---:|---:|---:|
| diseño 26 | -0.19 | -0.49 | -0.19 | 0.8297 | 5,833 |
| diseño 52 | -0.13 | -0.32 | -0.14 | 0.7582 | 5,833 |
| diseño 156 | -0.17 | -0.43 | -0.22 | 0.8570 | 5,568 |
| juicio 26 | +0.02 | +0.05 | +0.02 | 0.4770 | 2,264 |
| juicio 52 | +0.14 | +0.36 | +0.19 | 0.2777 | 2,264 |
| juicio 156 | +0.04 | +0.09 | +0.06 | 0.4323 | 2,264 |

## La misma regla solo con el precio (control)

| regla | pb por día | % al año | Sharpe | p | sesiones |
|---|---:|---:|---:|---:|---:|
| diseño 26 | -0.78 | -1.97 | -0.66 | 0.9990 | 5,833 |
| diseño 52 | -0.92 | -2.31 | -0.80 | 0.9998 | 5,833 |
| diseño 156 | -0.66 | -1.66 | -0.63 | 0.9990 | 5,333 |
| juicio 26 | -0.68 | -1.72 | -0.61 | 0.9775 | 2,138 |
| juicio 52 | -0.71 | -1.78 | -0.64 | 0.9792 | 2,012 |
| juicio 156 | -0.57 | -1.44 | -0.62 | 0.9615 | 1,459 |

## Otros grupos leídos al revés, 26 semanas (descriptivo)

| regla | pb por día | % al año | Sharpe | p | sesiones |
|---|---:|---:|---:|---:|---:|
| diseño especuladores | -0.24 | -0.62 | -0.25 | 0.8848 | 5,833 |
| diseño pequeños | -0.09 | -0.22 | -0.09 | 0.6835 | 5,833 |
| diseño siempre comprado | +0.56 | +1.42 | +0.35 | 0.0625 | 5,833 |
| juicio especuladores | +0.23 | +0.59 | +0.33 | 0.1420 | 2,264 |
| juicio pequeños | -0.20 | -0.49 | -0.27 | 0.8175 | 2,264 |
| juicio siempre comprado | +0.81 | +2.04 | +0.47 | 0.0760 | 2,264 |

## Por mercado, 52 semanas (descriptivo)

- diseño: BOLSA +0.21 · CALEFACCION +0.20 · MXN +0.16 · GBP +0.04 · CHF +0.03 · BONO10 -0.02 · PETROLEO -0.09 · AUD -0.11 · JPY -0.13 · CAD -0.14 · GAS -0.15 · BONO2 -0.43 · EUR -0.59 (Sharpe)
- juicio: WEAT +0.84 · FXC +0.82 · UNG +0.38 · FXF +0.36 · FXA +0.34 · QQQ +0.31 · FXY +0.23 · USO +0.20 · SLV +0.17 · SHY +0.10 · IWM +0.04 · FXB +0.00 · DIA -0.03 · GLD -0.03 · CPER -0.20 · CORN -0.21 · SOYB -0.25 · TLT -0.34 · SPY -0.39 · FXE -0.42 · IEF -0.65 (Sharpe)
