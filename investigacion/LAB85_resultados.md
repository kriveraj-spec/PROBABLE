# LAB-85 · indicadores de TradingView con las reglas de la guía (resultados)

16 activos en velas de 15 minutos y 79 en diario, 2016–2024 (2025+ sellado). «Guía» = stop y riesgo de 0,5 %; «solo stop» y «sin reglas» usan 1 vez la cuenta. Todo neto de costos, sin préstamo de cortos.

## Veredicto: NO PASA

- **H1** (chandelier · diario, elegida con 2016–21): +0.04 pb/día en 2022–24 (p 0.417); sobre «siempre comprado» +0.18 (p 0.223, β -0.04). no pasa.
- **H2** (el stop mejora la señal): Sharpe -0.07, p 0.822; mejora en 6 de 12. no pasa.
- **H3** (arriesgar 0,5 % la mejora): Sharpe -0.10, p 0.861; mejora en 5 de 12. no pasa.
- Referencia «siempre comprado» 2022–24: Sharpe 0.72 en los activos de 15 min y 0.57 en los diarios.

## Los 12 candidatos

| señal | Sharpe guía 16–21 | Sharpe guía 22–24 | pb/día guía 22–24 | peor caída % | Sharpe solo stop 22–24 | Sharpe sin reglas 22–24 | operaciones 22–24 | acierto % | pb por operación |
|---|---|---|---|---|---|---|---|---|---|
| supertrend · 15 min | -0.50 | +0.15 | +0.28 | -9.4 | +0.13 | +0.14 | 9,015 | 35.6 | +0.8 |
| ut_bot · 15 min | -3.40 | -2.54 | -10.03 | -78.6 | -2.36 | -2.09 | 36,355 | 29.5 | -3.6 |
| chandelier · 15 min | -1.00 | -0.08 | -0.21 | -14.4 | -0.08 | -0.09 | 12,396 | 28.7 | -0.4 |
| squeeze · 15 min | -0.36 | +0.08 | +0.14 | -11.1 | -0.25 | -0.07 | 6,477 | 30.2 | -1.9 |
| wavetrend · 15 min | -0.59 | -1.15 | -2.54 | -22.0 | -0.75 | -0.18 | 6,962 | 16.6 | -4.2 |
| hull · 15 min | -0.49 | -0.67 | -1.65 | -18.6 | -0.78 | -0.69 | 13,860 | 31.2 | -3.6 |
| supertrend · diario | -0.08 | +0.04 | +0.01 | -0.8 | +0.08 | +0.06 | 1,955 | 38.9 | +12.2 |
| ut_bot · diario | -0.08 | +0.10 | +0.07 | -3.6 | +0.13 | -0.04 | 8,187 | 32.9 | +1.4 |
| chandelier · diario | +0.17 | +0.09 | +0.04 | -1.3 | +0.10 | +0.04 | 2,480 | 31.9 | +13.3 |
| squeeze · diario | -0.04 | -0.96 | -0.19 | -1.7 | -0.75 | -0.84 | 1,260 | 32.3 | -94.2 |
| wavetrend · diario | -0.12 | +0.16 | +0.06 | -1.7 | +0.02 | +0.17 | 1,493 | 18.5 | -8.7 |
| hull · diario | -0.10 | +0.11 | +0.03 | -0.7 | +0.14 | +0.13 | 2,811 | 36.5 | +14.2 |

## Las 24 estrategias diarias de PROBABLE con las mismas reglas (descriptivo)

El stop cambia el Sharpe en +0.01 (mejora 14 de 24) y el tamaño por riesgo en -0.06 (mejora 5 de 24).

| señal | Sharpe guía 16–21 | Sharpe guía 22–24 | pb/día guía 22–24 | peor caída % | Sharpe solo stop 22–24 | Sharpe sin reglas 22–24 | operaciones 22–24 | acierto % | pb por operación |
|---|---|---|---|---|---|---|---|---|---|
| medias_50_200 | +0.36 | +0.16 | +0.04 | -0.9 | +0.37 | +0.32 | 359 | 19.5 | +287.4 |
| precio_media_200 | +0.25 | +0.19 | +0.08 | -2.0 | +0.27 | +0.31 | 2,112 | 22.1 | +55.4 |
| medias_10_30 | +0.09 | -0.14 | -0.04 | -1.0 | -0.10 | -0.12 | 2,239 | 36.6 | -9.6 |
| macd | -0.01 | +0.49 | +0.19 | -1.0 | +0.32 | +0.34 | 4,597 | 35.9 | +14.4 |
| rsi_reversion | -0.34 | +0.00 | +0.00 | -1.0 | +0.39 | +0.02 | 346 | 8.7 | +28.3 |
| rsi_tendencia | -0.03 | +0.03 | +0.01 | -0.8 | +0.16 | +0.14 | 2,516 | 33.6 | +18.1 |
| bollinger_reversion | -0.20 | -0.08 | -0.02 | -1.6 | +0.09 | +0.19 | 903 | 11.8 | +4.2 |
| bollinger_ruptura | -0.08 | -0.27 | -0.05 | -0.7 | -0.08 | -0.26 | 1,284 | 36.9 | -13.9 |
| donchian_20 | +0.04 | +0.02 | +0.01 | -0.6 | +0.13 | +0.10 | 1,997 | 39.0 | +15.3 |
| ichimoku_nube | +0.21 | -0.15 | -0.04 | -1.6 | -0.08 | -0.07 | 1,511 | 27.9 | -6.6 |
| ichimoku_tenkan_kijun | +0.09 | -0.32 | -0.10 | -1.2 | -0.17 | -0.23 | 2,582 | 36.6 | -10.9 |
| heikin_ashi | -0.22 | +0.29 | +0.13 | -1.6 | +0.00 | -0.10 | 8,918 | 37.4 | -0.8 |
| supertrend | -0.04 | -0.01 | -0.00 | -0.7 | +0.07 | +0.06 | 1,955 | 38.7 | +11.7 |
| adx_dmi | +0.11 | -0.22 | -0.04 | -0.6 | +0.04 | +0.19 | 1,155 | 33.4 | +3.7 |
| estocastico | -0.18 | -0.53 | -0.19 | -2.2 | -0.28 | -0.15 | 1,821 | 16.1 | -5.6 |
| soporte_resistencia | -0.35 | +0.02 | +0.01 | -2.0 | +0.21 | -0.18 | 1,427 | 15.8 | +5.0 |
| fibonacci | +0.04 | -0.09 | -0.03 | -1.6 | -0.67 | +0.17 | 230 | 8.7 | -31.5 |
| gann_cuadrado9 | -0.05 | +0.25 | +0.09 | -1.2 | -0.06 | -0.12 | 9,456 | 32.9 | -1.6 |
| velas_envolvente | -0.30 | -0.99 | -0.19 | -1.7 | -0.82 | -0.68 | 2,228 | 31.7 | -35.9 |
| hueco | +0.40 | +0.93 | +0.35 | -1.2 | +0.54 | +0.61 | 6,453 | 37.7 | +14.7 |
| impulso_20 | -0.09 | -0.25 | -0.10 | -1.6 | +0.14 | +0.15 | 5,335 | 34.7 | +6.5 |
| reversion_5 | -0.54 | -0.26 | -0.11 | -1.6 | +0.23 | -0.11 | 10,754 | 46.9 | +2.9 |
| volumen_ruptura | +0.11 | -0.33 | -0.06 | -0.7 | -0.10 | -0.21 | 2,442 | 34.4 | -5.3 |
| sar_parabolico | +0.10 | +0.01 | +0.00 | -1.4 | +0.01 | -0.01 | 5,301 | 38.8 | +1.4 |

## Las señales de eventos de PROBABLE con el stop de 10 sesiones (descriptivo)

| señal | tramo | eventos | sin stop pb | con stop pb | peor evento sin stop % | peor con stop % | eventos que lo tocan |
|---|---|---|---|---|---|---|---|
| Rebalanceo SPY−TLT | 2016–21 | 71 | +58.5 | +22.3 | -6.4 | -8.2 | 46 |
| Rebalanceo SPY−TLT | 2022–24 | 36 | +83.2 | +57.6 | -5.3 | -3.5 | 26 |
| Rebalanceo, 4 pares | 2016–21 | 71 | +49.5 | +22.3 | -4.9 | -4.4 | 65 |
| Rebalanceo, 4 pares | 2022–24 | 36 | +67.9 | +36.4 | -3.0 | -3.0 | 34 |
| TLT antes de subastas | 2016–21 | 116 | +12.2 | -13.1 | -5.8 | -8.2 | 58 |
| TLT antes de subastas | 2022–24 | 51 | +69.1 | +52.3 | -5.0 | -4.1 | 19 |
| Víspera de la Fed | 2016–21 | 47 | +10.8 | +9.9 | -1.4 | -1.5 | 5 |
| Víspera de la Fed | 2022–24 | 24 | +40.6 | +37.7 | -0.9 | -0.9 | 2 |
