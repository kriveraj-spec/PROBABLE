# LAB-85 · indicadores de TradingView con las reglas de la guía (resultados)

16 activos en velas de 15 minutos y 79 en diario, 2016–2024 (2025+ sellado). «Guía» = stop y riesgo de 0,5 %; «solo stop» y «sin reglas» usan 1 vez la cuenta. Todo neto de costos, sin préstamo de cortos.

Cifras de la repetición con el tamaño corregido. El primer veredicto también fue NO PASA; las dos corridas están en el [protocolo](LAB85.md).

## Veredicto: NO PASA

- **H1** (chandelier · diario, elegida con 2016–21): +0.03 pb/día en 2022–24 (p 0.416); sobre «siempre comprado» +0.14 (p 0.244, β -0.03). no pasa.
- **H2** (el stop mejora la señal): Sharpe -0.07, p 0.822; mejora en 6 de 12. no pasa.
- **H3** (arriesgar 0,5 % la mejora): Sharpe -0.11, p 0.898; mejora en 5 de 12. no pasa.
- Referencia «siempre comprado» 2022–24: Sharpe 0.72 en los activos de 15 min y 0.57 en los diarios.

## Los 12 candidatos

| señal | Sharpe guía 16–21 | Sharpe guía 22–24 | pb/día guía 22–24 | peor caída % | Sharpe solo stop 22–24 | Sharpe sin reglas 22–24 | operaciones 22–24 | acierto % | pb por operación |
|---|---|---|---|---|---|---|---|---|---|
| supertrend · 15 min | -0.53 | +0.21 | +0.38 | -9.0 | +0.13 | +0.14 | 9,015 | 35.6 | +0.8 |
| ut_bot · 15 min | -3.47 | -2.56 | -9.98 | -78.0 | -2.36 | -2.09 | 36,355 | 29.5 | -3.6 |
| chandelier · 15 min | -0.99 | -0.07 | -0.19 | -13.9 | -0.08 | -0.09 | 12,396 | 28.7 | -0.4 |
| squeeze · 15 min | -0.33 | +0.04 | +0.07 | -11.3 | -0.25 | -0.07 | 6,477 | 30.2 | -1.9 |
| wavetrend · 15 min | -0.61 | -1.23 | -2.71 | -23.0 | -0.75 | -0.18 | 6,962 | 16.6 | -4.2 |
| hull · 15 min | -0.49 | -0.63 | -1.52 | -17.4 | -0.78 | -0.69 | 13,860 | 31.2 | -3.6 |
| supertrend · diario | -0.08 | -0.01 | -0.00 | -0.8 | +0.08 | +0.06 | 1,955 | 38.9 | +12.2 |
| ut_bot · diario | -0.17 | +0.05 | +0.03 | -3.6 | +0.13 | -0.04 | 8,187 | 32.9 | +1.4 |
| chandelier · diario | +0.08 | +0.09 | +0.03 | -1.1 | +0.10 | +0.04 | 2,480 | 31.9 | +13.3 |
| squeeze · diario | -0.04 | -0.97 | -0.18 | -1.5 | -0.75 | -0.84 | 1,260 | 32.3 | -94.2 |
| wavetrend · diario | -0.16 | +0.14 | +0.05 | -1.6 | +0.02 | +0.17 | 1,493 | 18.5 | -8.7 |
| hull · diario | -0.09 | +0.05 | +0.02 | -0.8 | +0.14 | +0.13 | 2,811 | 36.5 | +14.2 |

## Las 24 estrategias diarias de PROBABLE con las mismas reglas (descriptivo)

El stop cambia el Sharpe en +0.01 (mejora 14 de 24) y el tamaño por riesgo en -0.17 (mejora 4 de 24).

| señal | Sharpe guía 16–21 | Sharpe guía 22–24 | pb/día guía 22–24 | peor caída % | Sharpe solo stop 22–24 | Sharpe sin reglas 22–24 | operaciones 22–24 | acierto % | pb por operación |
|---|---|---|---|---|---|---|---|---|---|
| medias_50_200 | +0.39 | +0.19 | +0.05 | -1.3 | +0.37 | +0.32 | 359 | 19.5 | +287.4 |
| precio_media_200 | +0.32 | +0.08 | +0.03 | -1.9 | +0.27 | +0.31 | 2,112 | 22.1 | +55.4 |
| medias_10_30 | -0.01 | -0.11 | -0.03 | -0.9 | -0.10 | -0.12 | 2,239 | 36.6 | -9.6 |
| macd | -0.09 | +0.40 | +0.15 | -1.1 | +0.32 | +0.34 | 4,597 | 35.9 | +14.4 |
| rsi_reversion | -0.38 | -0.90 | -0.07 | -0.7 | +0.39 | +0.02 | 346 | 8.7 | +28.3 |
| rsi_tendencia | -0.04 | +0.00 | +0.00 | -0.7 | +0.16 | +0.14 | 2,516 | 33.6 | +18.1 |
| bollinger_reversion | -0.16 | -0.63 | -0.09 | -1.3 | +0.09 | +0.19 | 903 | 11.8 | +4.2 |
| bollinger_ruptura | -0.08 | -0.29 | -0.06 | -0.8 | -0.08 | -0.26 | 1,284 | 36.9 | -13.9 |
| donchian_20 | +0.04 | +0.08 | +0.02 | -0.6 | +0.13 | +0.10 | 1,997 | 39.0 | +15.3 |
| ichimoku_nube | +0.14 | -0.14 | -0.04 | -1.6 | -0.08 | -0.07 | 1,511 | 27.9 | -6.6 |
| ichimoku_tenkan_kijun | +0.01 | -0.28 | -0.08 | -1.0 | -0.17 | -0.23 | 2,582 | 36.6 | -10.9 |
| heikin_ashi | -0.13 | +0.14 | +0.06 | -1.7 | +0.00 | -0.10 | 8,918 | 37.4 | -0.8 |
| supertrend | -0.05 | -0.07 | -0.02 | -0.7 | +0.07 | +0.06 | 1,955 | 38.7 | +11.7 |
| adx_dmi | +0.07 | -0.18 | -0.03 | -0.6 | +0.04 | +0.19 | 1,155 | 33.4 | +3.7 |
| estocastico | -0.21 | -0.71 | -0.17 | -1.9 | -0.28 | -0.15 | 1,821 | 16.1 | -5.6 |
| soporte_resistencia | -0.45 | -0.46 | -0.08 | -1.2 | +0.21 | -0.18 | 1,427 | 15.8 | +5.0 |
| fibonacci | +0.27 | -0.75 | -0.16 | -1.5 | -0.67 | +0.17 | 230 | 8.7 | -31.5 |
| gann_cuadrado9 | -0.10 | +0.07 | +0.02 | -1.2 | -0.06 | -0.12 | 9,456 | 32.9 | -1.6 |
| velas_envolvente | -0.22 | -0.91 | -0.18 | -1.7 | -0.82 | -0.68 | 2,228 | 31.7 | -35.9 |
| hueco | +0.28 | +0.87 | +0.34 | -1.1 | +0.54 | +0.61 | 6,453 | 37.7 | +14.7 |
| impulso_20 | -0.18 | -0.27 | -0.10 | -1.5 | +0.14 | +0.15 | 5,335 | 34.7 | +6.5 |
| reversion_5 | -0.64 | -0.16 | -0.06 | -1.3 | +0.23 | -0.11 | 10,754 | 46.9 | +2.9 |
| volumen_ruptura | +0.03 | -0.43 | -0.08 | -0.9 | -0.10 | -0.21 | 2,442 | 34.4 | -5.3 |
| sar_parabolico | +0.09 | -0.02 | -0.01 | -1.5 | +0.01 | -0.01 | 5,301 | 38.8 | +1.4 |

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
