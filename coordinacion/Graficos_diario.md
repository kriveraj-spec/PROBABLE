# Análisis de gráficos diario: lo que imagina cada estrategia y si acertó

Actualizado: 2026-12-25 22:02 NY. Generado por `herramientas/graficos_diario.py`. Solo análisis en sombra (no manda órdenes). 24 estrategias de gráficos en velas diarias sobre 79 activos; cada cierre anota «sube / baja / nada» y lo califica a 1 y 5 sesiones. El «jurado» junta a las estrategias pesándolas por su acierto ya calificado.

## Lo que imagina para la próxima sesión (cierre del 2026-12-24)

| activo | dicen sube | dicen baja | mayoría | jurado | estrategias que dicen sube | estrategias que dicen baja |
|---|---|---|---|---|---|---|
| SPY | 10 | 5 | SUBE | SUBE | medias_50_200, precio_media_200, macd, rsi_tendencia, donchian_20, ichimoku_tenkan_kijun… | medias_10_30, ichimoku_nube, estocastico, soporte_resistencia, reversion_5 |
| QQQ | 8 | 7 | SUBE | SUBE | medias_10_30, macd, rsi_tendencia, donchian_20, ichimoku_tenkan_kijun, heikin_ashi… | medias_50_200, precio_media_200, ichimoku_nube, supertrend, estocastico, soporte_resistencia… |
| IWM | 4 | 7 | BAJA | SUBE | macd, heikin_ashi, impulso_20, sar_parabolico | medias_50_200, precio_media_200, medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, supertrend… |
| DIA | 6 | 5 | SUBE | SUBE | medias_50_200, macd, heikin_ashi, supertrend, impulso_20, sar_parabolico | precio_media_200, medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, reversion_5 |
| TLT | 6 | 7 | BAJA | BAJA | medias_10_30, ichimoku_tenkan_kijun, supertrend, estocastico, soporte_resistencia, reversion_5 | medias_50_200, precio_media_200, macd, rsi_tendencia, heikin_ashi, impulso_20… |
| GLD | 6 | 6 | nada claro | SUBE | macd, ichimoku_tenkan_kijun, supertrend, estocastico, impulso_20, reversion_5 | medias_50_200, precio_media_200, medias_10_30, rsi_tendencia, ichimoku_nube, sar_parabolico |
| USO | 4 | 6 | BAJA | BAJA | medias_50_200, precio_media_200, macd, supertrend | medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, heikin_ashi, impulso_20, sar_parabolico |
| XLK | 6 | 6 | nada claro | SUBE | medias_10_30, macd, ichimoku_tenkan_kijun, heikin_ashi, impulso_20, sar_parabolico | medias_50_200, precio_media_200, ichimoku_nube, supertrend, estocastico, reversion_5 |
| XLE | 8 | 4 | SUBE | SUBE | medias_50_200, precio_media_200, macd, heikin_ashi, supertrend, fibonacci… | medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, reversion_5 |
| NVDA | 3 | 9 | BAJA | SUBE | macd, heikin_ashi, sar_parabolico | medias_50_200, precio_media_200, medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, supertrend… |
| AAPL | 5 | 5 | nada claro | SUBE | medias_50_200, precio_media_200, macd, heikin_ashi, sar_parabolico | medias_10_30, ichimoku_tenkan_kijun, supertrend, impulso_20, reversion_5 |
| MSFT | 7 | 6 | SUBE | SUBE | medias_50_200, precio_media_200, macd, heikin_ashi, gann_cuadrado9, hueco… | medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, supertrend, impulso_20, reversion_5 |
| FCX | 4 | 7 | BAJA | SUBE | macd, heikin_ashi, impulso_20, sar_parabolico | medias_50_200, precio_media_200, medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, supertrend… |

En los 79 activos: la mayoría dice SUBE en 33, BAJA en 36; el jurado SUBE en 73, BAJA en 6.

## Marcador en vivo a 1 sesión (desde el 2026-12-22)

| estrategia | señales | acierto % | «siempre sube» en esos días % | pb por señal |
|---|---|---|---|---|
| bollinger_ruptura | 11 | 100.0 | 100.0 | +113.1 |
| donchian_20 | 18 | 100.0 | 100.0 | +103.7 |
| siempre_sube | 158 | 89.2 | 89.2 | +67.4 |
| heikin_ashi | 132 | 84.8 | 89.4 | +60.0 |
| fibonacci | 13 | 76.9 | 84.6 | +42.0 |
| hueco | 24 | 66.7 | 91.7 | +0.5 |
| macd | 158 | 61.4 | 89.2 | +26.0 |
| velas_envolvente | 12 | 58.3 | 75.0 | +4.4 |
| gann_cuadrado9 | 36 | 58.3 | 83.3 | -21.9 |
| sar_parabolico | 158 | 57.6 | 89.2 | +21.0 |
| impulso_20 | 158 | 55.1 | 89.2 | +8.8 |
| rsi_tendencia | 73 | 54.8 | 91.8 | +14.1 |
| medias_50_200 | 158 | 51.3 | 89.2 | -3.4 |
| precio_media_200 | 158 | 48.1 | 89.2 | -5.7 |
| supertrend | 158 | 39.2 | 89.2 | -18.6 |
| ichimoku_tenkan_kijun | 158 | 36.1 | 89.2 | -14.0 |
| ichimoku_nube | 143 | 35.7 | 88.1 | -22.4 |
| consenso | 147 | 35.4 | 91.2 | -21.9 |
| rsi_reversion | 6 | 33.3 | 100.0 | -38.2 |
| estocastico | 42 | 28.6 | 95.2 | -52.2 |
| adx_dmi | 44 | 27.3 | 90.9 | -44.2 |
| medias_10_30 | 158 | 26.6 | 89.2 | -30.8 |
| reversion_5 | 158 | 15.8 | 89.2 | -61.0 |
| soporte_resistencia | 29 | 3.4 | 89.7 | -82.2 |
| bollinger_reversion | 11 | 0.0 | 100.0 | -113.1 |

Con pocas señales el acierto salta mucho: hacen falta cientos para separar habilidad de suerte.

## Marcador en vivo a 5 sesiónes (desde el 2026-12-22)

Aún nada calificado.

## Referencia: replay ciego 2016–2024 (LAB-78)

Jurado elegido con 2016–21, verificado en 2022–24 sin ver el futuro: 1,651 apuestas, acierto 46.15 % frente a 49.18 % de «siempre sube» en los mismos días; neto -17.96 pb por apuesta. No pasó la prueba pre-registrada.

| estrategia | acierto 2016–21 % | acierto 2022–24 % | siempre sube 2022–24 % |
|---|---|---|---|
| medias_50_200 | 51.25 | 50.95 | 51.14 |
| precio_media_200 | 51.18 | 50.95 | 51.14 |
| medias_10_30 | 50.26 | 49.98 | 51.14 |
| macd | 49.06 | 50.03 | 51.14 |
| rsi_reversion | 48.61 | 50.11 | 53.16 |
| rsi_tendencia | 49.96 | 50.60 | 51.26 |
| bollinger_reversion | 51.44 | 48.23 | 51.08 |
| bollinger_ruptura | 47.70 | 51.24 | 51.08 |
| donchian_20 | 49.40 | 50.58 | 50.54 |
| ichimoku_nube | 50.70 | 50.38 | 51.08 |
| ichimoku_tenkan_kijun | 50.12 | 49.94 | 51.12 |
| heikin_ashi | 49.48 | 49.93 | 51.34 |
| supertrend | 49.71 | 50.10 | 51.14 |
| adx_dmi | 49.72 | 50.36 | 52.24 |
| estocastico | 48.97 | 49.12 | 51.34 |
| soporte_resistencia | 48.35 | 48.68 | 51.44 |
| fibonacci | 51.15 | 50.38 | 50.40 |
| gann_cuadrado9 | 47.18 | 50.67 | 50.26 |
| velas_envolvente | 48.05 | 47.13 | 52.11 |
| hueco | 46.81 | 52.33 | 49.58 |
| impulso_20 | 49.81 | 50.25 | 51.12 |
| reversion_5 | 49.86 | 49.24 | 51.16 |
| volumen_ruptura | 47.84 | 48.44 | 50.61 |
| sar_parabolico | 49.52 | 50.22 | 51.14 |

