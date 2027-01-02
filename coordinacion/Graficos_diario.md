# Análisis de gráficos diario: lo que imagina cada estrategia y si acertó

Actualizado: 2027-01-01 22:31 NY. Generado por `herramientas/graficos_diario.py`. Solo análisis en sombra (no manda órdenes). 24 estrategias de gráficos en velas diarias sobre 79 activos; cada cierre anota «sube / baja / nada» y lo califica a 1 y 5 sesiones. El «jurado» junta a las estrategias pesándolas por su acierto ya calificado.

## Lo que imagina para la próxima sesión (cierre del 2026-12-31)

| activo | dicen sube | dicen baja | mayoría | jurado | estrategias que dicen sube | estrategias que dicen baja |
|---|---|---|---|---|---|---|
| SPY | 6 | 7 | BAJA | BAJA | medias_10_30, macd, ichimoku_tenkan_kijun, supertrend, reversion_5, sar_parabolico | medias_50_200, precio_media_200, ichimoku_nube, heikin_ashi, estocastico, gann_cuadrado9… |
| QQQ | 5 | 6 | BAJA | BAJA | medias_10_30, macd, ichimoku_tenkan_kijun, reversion_5, sar_parabolico | medias_50_200, precio_media_200, heikin_ashi, supertrend, gann_cuadrado9, impulso_20 |
| IWM | 3 | 9 | BAJA | BAJA | macd, reversion_5, sar_parabolico | medias_50_200, precio_media_200, medias_10_30, rsi_tendencia, ichimoku_nube, ichimoku_tenkan_kijun… |
| DIA | 7 | 6 | SUBE | BAJA | medias_50_200, medias_10_30, macd, ichimoku_tenkan_kijun, supertrend, reversion_5… | precio_media_200, rsi_tendencia, ichimoku_nube, heikin_ashi, gann_cuadrado9, impulso_20 |
| TLT | 4 | 15 | BAJA | BAJA | rsi_reversion, bollinger_reversion, estocastico, reversion_5 | medias_50_200, precio_media_200, medias_10_30, macd, rsi_tendencia, bollinger_ruptura… |
| GLD | 3 | 11 | BAJA | BAJA | estocastico, gann_cuadrado9, reversion_5 | medias_50_200, precio_media_200, medias_10_30, macd, rsi_tendencia, ichimoku_nube… |
| USO | 8 | 5 | SUBE | SUBE | medias_50_200, precio_media_200, macd, supertrend, gann_cuadrado9, hueco… | medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, impulso_20, sar_parabolico |
| XLK | 5 | 6 | BAJA | BAJA | medias_10_30, macd, ichimoku_tenkan_kijun, reversion_5, sar_parabolico | medias_50_200, precio_media_200, ichimoku_nube, heikin_ashi, supertrend, impulso_20 |
| XLE | 10 | 4 | SUBE | BAJA | medias_50_200, precio_media_200, medias_10_30, macd, rsi_tendencia, ichimoku_tenkan_kijun… | ichimoku_nube, estocastico, impulso_20, reversion_5 |
| NVDA | 4 | 10 | BAJA | BAJA | macd, ichimoku_tenkan_kijun, reversion_5, sar_parabolico | medias_50_200, precio_media_200, medias_10_30, rsi_tendencia, ichimoku_nube, heikin_ashi… |
| AAPL | 5 | 7 | BAJA | SUBE | medias_50_200, precio_media_200, macd, reversion_5, sar_parabolico | medias_10_30, rsi_tendencia, ichimoku_nube, ichimoku_tenkan_kijun, heikin_ashi, supertrend… |
| MSFT | 5 | 7 | BAJA | BAJA | medias_50_200, precio_media_200, macd, reversion_5, sar_parabolico | medias_10_30, ichimoku_nube, ichimoku_tenkan_kijun, heikin_ashi, supertrend, estocastico… |
| FCX | 12 | 4 | SUBE | SUBE | medias_10_30, macd, rsi_tendencia, bollinger_ruptura, donchian_20, ichimoku_tenkan_kijun… | medias_50_200, precio_media_200, bollinger_reversion, reversion_5 |

En los 79 activos: la mayoría dice SUBE en 36, BAJA en 41; el jurado SUBE en 30, BAJA en 49.

## Marcador en vivo a 1 sesión (desde el 2026-12-22)

| estrategia | señales | acierto % | «siempre sube» en esos días % | pb por señal |
|---|---|---|---|---|
| velas_envolvente | 34 | 64.7 | 35.3 | +32.6 |
| estocastico | 180 | 64.4 | 34.4 | +21.4 |
| fibonacci | 36 | 63.9 | 50.0 | +21.7 |
| bollinger_ruptura | 23 | 60.9 | 65.2 | +28.4 |
| donchian_20 | 54 | 59.3 | 51.9 | +19.7 |
| gann_cuadrado9 | 100 | 54.0 | 46.0 | +0.1 |
| precio_media_200 | 474 | 53.4 | 44.1 | +3.1 |
| medias_50_200 | 474 | 53.2 | 44.1 | +3.7 |
| heikin_ashi | 365 | 53.2 | 47.7 | +12.2 |
| impulso_20 | 473 | 52.4 | 44.0 | -1.9 |
| ichimoku_nube | 420 | 51.0 | 45.2 | -2.9 |
| volumen_ruptura | 2 | 50.0 | 100.0 | +455.2 |
| adx_dmi | 112 | 49.1 | 50.9 | -19.1 |
| ichimoku_tenkan_kijun | 474 | 48.1 | 44.1 | -7.7 |
| consenso | 435 | 47.6 | 45.5 | -7.8 |
| rsi_reversion | 19 | 47.4 | 57.9 | -8.7 |
| hueco | 54 | 46.3 | 55.6 | -23.6 |
| medias_10_30 | 474 | 46.0 | 44.1 | -14.9 |
| reversion_5 | 473 | 45.7 | 44.2 | -12.0 |
| supertrend | 474 | 45.1 | 44.1 | -14.8 |
| rsi_tendencia | 224 | 45.1 | 45.5 | -16.9 |
| soporte_resistencia | 91 | 45.1 | 41.8 | -12.7 |
| siempre_sube | 474 | 44.1 | 44.1 | -6.4 |
| sar_parabolico | 474 | 42.2 | 44.1 | -3.9 |
| bollinger_reversion | 23 | 39.1 | 65.2 | -28.4 |
| macd | 474 | 38.8 | 44.1 | -11.5 |
| jurado | 316 | 38.6 | 21.5 | -20.2 |

Con pocas señales el acierto salta mucho: hacen falta cientos para separar habilidad de suerte.

## Marcador en vivo a 5 sesiónes (desde el 2026-12-22)

| estrategia | señales | acierto % | «siempre sube» en esos días % | pb por señal |
|---|---|---|---|---|
| precio_media_200 | 158 | 62.0 | 37.3 | +58.9 |
| fibonacci | 13 | 61.5 | 38.5 | +220.3 |
| medias_50_200 | 158 | 61.4 | 37.3 | +57.3 |
| reversion_5 | 158 | 57.0 | 37.3 | +16.4 |
| medias_10_30 | 158 | 57.0 | 37.3 | +13.0 |
| adx_dmi | 44 | 56.8 | 52.3 | +25.6 |
| ichimoku_nube | 143 | 55.9 | 38.5 | +21.8 |
| bollinger_reversion | 11 | 54.5 | 45.5 | +38.6 |
| consenso | 147 | 53.7 | 38.8 | -6.6 |
| supertrend | 158 | 51.9 | 37.3 | -9.5 |
| heikin_ashi | 132 | 51.5 | 38.6 | +11.3 |
| hueco | 24 | 50.0 | 50.0 | -44.1 |
| estocastico | 42 | 50.0 | 35.7 | -1.4 |
| sar_parabolico | 158 | 49.4 | 37.3 | -24.6 |
| impulso_20 | 158 | 48.7 | 37.3 | -26.4 |
| soporte_resistencia | 29 | 48.3 | 37.9 | +6.6 |
| ichimoku_tenkan_kijun | 158 | 47.5 | 37.3 | -30.3 |
| macd | 158 | 45.6 | 37.3 | -8.5 |
| bollinger_ruptura | 11 | 45.5 | 45.5 | -38.6 |
| rsi_tendencia | 73 | 42.5 | 43.8 | -31.6 |
| donchian_20 | 18 | 38.9 | 38.9 | -68.8 |
| siempre_sube | 158 | 37.3 | 37.3 | -66.4 |
| gann_cuadrado9 | 36 | 36.1 | 27.8 | -125.1 |
| velas_envolvente | 12 | 25.0 | 41.7 | -128.3 |
| rsi_reversion | 6 | 16.7 | 50.0 | -160.0 |

Con pocas señales el acierto salta mucho: hacen falta cientos para separar habilidad de suerte.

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

