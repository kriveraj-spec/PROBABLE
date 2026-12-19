# LAB-72 · resultados

Generado por `herramientas/lab72.py` con el protocolo de `investigacion/LAB72.md` (fusionado antes de la corrida).
Velas de 1 minuto SIP 2016–2024 de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD. Entrada en la apertura de la vela siguiente, salida al cierre de la vela k+h. Netos de spread y 1 pb de deslizamiento por lado. Media por operación en pb.

## Veredicto

- **H1 mejor regla (elegida en 2016–21): impulso_5m_sigue a 15 min** → 2022–24 -3.33 pb/operación (media diaria), p 1.000, 86364 operaciones: **no pasa**
- **H2 modelo de gradiente (horizonte 5 min, elegido en 2020–21; umbral |predicción| ≥ cuantil 99 %)** → 2022–24 -0.95 pb/operación, p 1.000, 21743 operaciones: **no pasa**

## Las 30 reglas × horizonte (descriptivo)

| regla | min | 2016–21 neto | bruto | operaciones | 2022–24 neto | bruto | operaciones |
|---|---:|---:|---:|---:|---:|---:|---:|
| impulso_5m_sigue | 15 | -7.04 | -0.14 | 164949 | -3.02 | -0.11 | 86364 |
| impulso_5m_sigue | 1 | -7.05 | -0.26 | 177483 | -3.13 | -0.23 | 94180 |
| ruptura_30m_sigue | 1 | -7.13 | -0.13 | 360160 | -3.10 | -0.21 | 211429 |
| envolvente_sigue | 1 | -7.16 | +0.22 | 118967 | -2.68 | +0.17 | 54223 |
| vela_extrema_revierte | 1 | -7.22 | -0.01 | 45424 | -2.81 | +0.10 | 20810 |
| vela_extrema_revierte | 15 | -7.23 | +0.12 | 41032 | -2.44 | +0.47 | 18229 |
| impulso_5m_sigue | 5 | -7.25 | -0.42 | 174079 | -3.24 | -0.33 | 91722 |
| rsi_extremo_revierte | 5 | -7.26 | +0.52 | 262244 | -2.75 | +0.22 | 138014 |
| envolvente_sigue | 5 | -7.33 | +0.06 | 117859 | -2.84 | +0.02 | 53769 |
| bollinger_fuera_revierte | 15 | -7.35 | +0.29 | 411608 | -2.45 | +0.50 | 206954 |
| bollinger_fuera_revierte | 5 | -7.36 | +0.24 | 427870 | -2.50 | +0.45 | 215990 |
| envolvente_sigue | 15 | -7.41 | -0.01 | 114642 | -3.24 | -0.38 | 52390 |
| vela_extrema_revierte | 5 | -7.43 | -0.20 | 44488 | -2.88 | +0.03 | 20258 |
| bollinger_fuera_revierte | 1 | -7.51 | +0.09 | 433710 | -2.81 | +0.14 | 219506 |
| ruptura_30m_sigue | 5 | -7.51 | -0.49 | 355260 | -3.48 | -0.59 | 208545 |
| rsi_extremo_revierte | 1 | -7.58 | +0.19 | 265834 | -2.83 | +0.14 | 139897 |
| ruptura_30m_sigue | 15 | -7.62 | -0.57 | 342431 | -3.48 | -0.59 | 200892 |
| cruce_vwap_sigue | 1 | -7.69 | +0.06 | 142074 | -2.62 | +0.30 | 66654 |
| cruce_ema_9_21_sigue | 1 | -7.85 | +0.00 | 199702 | -2.92 | +0.03 | 97854 |
| volumen_alto_sigue | 1 | -7.88 | -0.03 | 83491 | -2.91 | -0.14 | 25299 |
| cruce_vwap_sigue | 5 | -7.88 | -0.12 | 140554 | -2.69 | +0.23 | 66019 |
| martillo_estrella | 1 | -7.93 | +0.08 | 88436 | -2.91 | +0.10 | 41501 |
| cruce_vwap_sigue | 15 | -7.95 | -0.19 | 136727 | -2.69 | +0.23 | 64159 |
| cruce_ema_9_21_sigue | 5 | -7.97 | -0.12 | 197478 | -3.12 | -0.17 | 96701 |
| volumen_alto_sigue | 5 | -7.97 | -0.13 | 83182 | -3.18 | -0.41 | 25220 |
| cruce_ema_9_21_sigue | 15 | -7.99 | -0.12 | 190953 | -3.04 | -0.08 | 93250 |
| rsi_extremo_revierte | 15 | -8.07 | -0.28 | 254160 | -3.24 | -0.27 | 134059 |
| volumen_alto_sigue | 15 | -8.14 | -0.31 | 81870 | -3.62 | -0.85 | 24882 |
| martillo_estrella | 5 | -8.15 | -0.15 | 87522 | -2.98 | +0.02 | 41108 |
| martillo_estrella | 15 | -8.44 | -0.44 | 85166 | -3.58 | -0.58 | 39881 |

## Modelo por horizonte (descriptivo)

| min | umbral (σ) | 2020–21 neto | bruto | 2022–24 neto | bruto | operaciones |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.210 | -3.08 | +0.54 | -2.79 | +0.14 | 22005 |
| 5 | 0.272 | -0.78 | +2.94 | -1.69 | +1.23 | 21743 |
| 15 | 0.543 | -1.08 | +2.60 | -1.76 | +1.15 | 19636 |
