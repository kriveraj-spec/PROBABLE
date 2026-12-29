# PROBABLE practica: predicciones en muchos activos y plazos

Actualizado 29-12 14:30 Lima. Son predicciones para aprender: no abren operaciones ni usan dinero.

Lleva 6,610 predicciones escritas y 1,727 ya calificadas en 3 sesiones.

## Comparación fijada al emitir

Cada sesión de emisión pesa igual. Solo se incluyen días con todas sus tandas calificadas para ese plazo y con referencia registrada. Se excluyen resultados ausentes y empates de precio. La referencia dice que sube o usa la mayoría anterior frente al grupo (sí en empate). Brier menor es mejor. Dar siempre 50 % obtiene 0,25. Un pronóstico de 50 % no suma acierto.

| pregunta | plazo | sesiones | acierto | referencia | diferencia (pp) | Brier |
|---|---|---:|---:|---:|---:|---:|
| sube | 1 hora | 1 | 47.25% | 45.79% | +1.47 | 0.25269 |
| gana | 1 hora | 1 | 45.42% | 48.72% | -3.30 | 0.25059 |
| sube | cierre | 1 | 49.08% | 49.08% | +0.00 | 0.25230 |
| gana | cierre | 1 | 52.38% | 38.83% | +13.55 | 0.24877 |

## Acierto acumulado por predicción (incluye el histórico)

| pregunta | plazo | calificadas | sesiones | acierto |
|---|---|---:|---:|---:|
| ¿sube o baja? | 1 hora | 378 | 2 | 51.9 % |
| ¿sube o baja? | cierre | 379 | 2 | 52.0 % |
| ¿sube o baja? | 1 día | 106 | 1 | 59.4 % |
| ¿le gana a su grupo? | 1 hora | 379 | 2 | 43.5 % |
| ¿le gana a su grupo? | cierre | 379 | 2 | 50.4 % |
| ¿le gana a su grupo? | 1 día | 106 | 1 | 54.7 % |

Con menos de unas 60 sesiones esto todavía es ruido: los activos de un mismo día se mueven juntos y cuentan casi como una sola prueba.

## Por activo

| activo | calificadas | acierto |
|---|---:|---:|
| LOW | 10 | 80 % |
| XOM | 18 | 72 % |
| MRK | 18 | 72 % |
| BMY | 18 | 72 % |
| COP | 18 | 72 % |
| F | 18 | 72 % |
| TMO | 10 | 70 % |
| TXN | 18 | 67 % |
| UPS | 18 | 67 % |
| GM | 18 | 67 % |
| AMD | 18 | 67 % |
| TSLA | 18 | 67 % |
| XLB | 18 | 67 % |
| NEE | 14 | 64 % |
| MDLZ | 14 | 64 % |
| KO | 18 | 61 % |
| PM | 18 | 61 % |
| BLK | 18 | 61 % |
| NVDA | 18 | 61 % |
| AAPL | 18 | 61 % |
| QQQ | 18 | 61 % |
| XLV | 18 | 61 % |
| XLI | 18 | 61 % |
| GILD | 10 | 60 % |
| MO | 17 | 59 % |
| MS | 14 | 57 % |
| QCOM | 14 | 57 % |
| USO | 14 | 57 % |
| GOOGL | 18 | 56 % |
| JNJ | 18 | 56 % |
| GE | 18 | 56 % |
| JPM | 18 | 56 % |
| DIS | 18 | 56 % |
| INTC | 18 | 56 % |
| C | 18 | 56 % |
| NKE | 18 | 56 % |
| TGT | 18 | 56 % |
| CAT | 18 | 56 % |
| OXY | 18 | 56 % |
| XLE | 18 | 56 % |
| XLK | 18 | 56 % |
| XLP | 18 | 56 % |
| XLY | 18 | 56 % |
| SLV | 18 | 56 % |
| AMZN | 18 | 50 % |
| WFC | 18 | 50 % |
| PG | 14 | 50 % |
| CVX | 18 | 50 % |
| BAC | 14 | 50 % |
| UNH | 18 | 50 % |
| BA | 14 | 50 % |
| HON | 10 | 50 % |
| UNP | 18 | 50 % |
| MCD | 14 | 50 % |
| SBUX | 14 | 50 % |
| ABBV | 10 | 50 % |
| GS | 10 | 50 % |
| AIG | 10 | 50 % |
| ADBE | 18 | 50 % |
| CRM | 18 | 50 % |
| LMT | 10 | 50 % |
| ACN | 10 | 50 % |
| CL | 18 | 50 % |
| SPG | 6 | 50 % |
| FCX | 18 | 50 % |
| SCCO | 14 | 50 % |
| DIA | 10 | 50 % |
| XLF | 14 | 50 % |
| GLD | 14 | 50 % |
| T | 18 | 44 % |
| ORCL | 18 | 44 % |
| CMCSA | 18 | 44 % |
| WMT | 18 | 44 % |
| SLB | 18 | 44 % |
| USB | 18 | 44 % |
| AXP | 18 | 44 % |
| EOG | 18 | 44 % |
| AVGO | 18 | 44 % |
| SPY | 18 | 44 % |
| IWM | 18 | 44 % |
| XLU | 18 | 44 % |
| EFA | 18 | 44 % |
| SMH | 18 | 44 % |
| HD | 14 | 43 % |
| TLT | 14 | 43 % |
| MMM | 10 | 40 % |
| COST | 10 | 40 % |
| V | 18 | 39 % |
| LLY | 18 | 39 % |
| ABT | 18 | 39 % |
| SO | 18 | 39 % |
| MA | 18 | 39 % |
| MSFT | 18 | 39 % |
| NFLX | 18 | 39 % |
| EEM | 18 | 39 % |
| PFE | 18 | 33 % |
| PEP | 18 | 33 % |
| CVS | 18 | 33 % |
| DUK | 18 | 33 % |
| AMGN | 14 | 29 % |
| MDT | 14 | 29 % |
| VZ | 18 | 28 % |
| IEF | 18 | 28 % |
| META | 18 | 22 % |
| CSCO | 18 | 11 % |
| IBM | 14 | 7 % |

## Por herramienta

Cada una predice sola cuando ve algo. La última columna usa como referencia retrospectiva siempre sube o la mayoría observada al final frente al grupo. Solo es descriptiva.

| herramienta | calificadas | acierto | diferencia (puntos) |
|---|---:|---:|---:|
| diario · rsi_reversion | 84 | 76 % | +23.8 |
| diario · bollinger_reversion | 114 | 68 % | +14.9 |
| 30 min · wavetrend | 168 | 64 % | +14.3 |
| diario · soporte_resistencia | 284 | 58 % | +4.9 |
| diario · estocastico | 474 | 57 % | +4.0 |
| 30 min · ut_bot | 576 | 58 % | +2.4 |
| 30 min · velas_envolvente | 134 | 53 % | +1.5 |
| 30 min · figura linea_tendencia | 326 | 62 % | +0.9 |
| diario · hull | 328 | 55 % | +0.6 |
| 30 min · soporte_resistencia | 1,561 | 55 % | +0.6 |
| 30 min · estocastico | 906 | 55 % | +0.2 |
| diario · chandelier | 394 | 59 % | +0.0 |
| 30 min · figura soporte_resistencia | 182 | 65 % | +0.0 |
| 30 min · figura bandera | 156 | 62 % | +0.0 |
| 30 min · heikin_ashi | 1,446 | 54 % | -0.4 |
| última hora | 1,723 | 53 % | -0.8 |
| diario · fibonacci | 160 | 57 % | -1.2 |
| diario · reversion_5 | 1,719 | 52 % | -1.9 |
| hueco | 1,711 | 52 % | -2.0 |
| diario · figura canal | 160 | 52 % | -2.5 |
| 30 min · gann_cuadrado9 | 74 | 54 % | -2.7 |
| última hora vs grupo | 1,709 | 51 % | -2.8 |
| 30 min · bollinger_ruptura | 448 | 58 % | -2.9 |
| 5 días vs grupo | 1,727 | 51 % | -3.2 |
| diario · heikin_ashi | 1,531 | 51 % | -3.4 |
| diario · sar_parabolico | 1,727 | 51 % | -3.4 |
| 30 min · figura fibonacci | 58 | 47 % | -3.4 |
| diario · figura linea_tendencia | 336 | 51 % | -3.6 |
| SPY hoy | 1,727 | 50 % | -3.6 |
| 30 min · donchian_20 | 684 | 55 % | -3.7 |
| 30 min · squeeze | 212 | 55 % | -3.8 |
| 30 min · rsi_reversion | 610 | 52 % | -3.9 |
| día | 1,719 | 50 % | -4.0 |
| diario · figura fibonacci | 213 | 49 % | -4.2 |
| 30 min · sar_parabolico | 1,727 | 49 % | -4.6 |
| diario · macd | 1,727 | 49 % | -5.2 |
| día vs grupo | 1,713 | 49 % | -5.2 |
| día vs grupo en la tarde | 1,369 | 49 % | -5.4 |
| 30 min · medias_50_200 | 1,727 | 49 % | -5.5 |
| 30 min · macd | 1,727 | 49 % | -5.5 |
| diario · figura doble_suelo_techo | 18 | 50 % | -5.6 |
| tendencias a favor | 1,364 | 49 % | -5.7 |
| 30 min · chandelier | 132 | 53 % | -6.1 |
| 30 min · reversion_5 | 1,711 | 48 % | -6.2 |
| 30 min · medias_10_30 | 1,727 | 48 % | -6.3 |
| diario · medias_50_200 | 1,727 | 48 % | -6.4 |
| 30 min · precio_media_200 | 1,727 | 48 % | -6.5 |
| lugar en 20 días | 1,713 | 47 % | -6.5 |
| 30 min · ichimoku_nube | 1,635 | 48 % | -6.6 |
| ayer | 1,721 | 47 % | -6.9 |
| 20 días | 1,715 | 47 % | -6.9 |
| diario · gann_cuadrado9 | 385 | 44 % | -7.0 |
| 5 días | 1,727 | 47 % | -7.2 |
| diario · impulso_20 | 1,727 | 47 % | -7.3 |
| 30 min · impulso_20 | 1,723 | 47 % | -7.3 |
| 30 min · rsi_tendencia | 1,460 | 47 % | -7.5 |
| 30 min · ichimoku_tenkan_kijun | 1,697 | 46 % | -7.5 |
| 20 días vs grupo | 1,723 | 46 % | -7.8 |
| diario · supertrend | 1,727 | 46 % | -7.9 |
| 30 min · adx_dmi | 1,233 | 46 % | -7.9 |
| diario · medias_10_30 | 1,727 | 46 % | -8.3 |
| diario · precio_media_200 | 1,727 | 45 % | -8.9 |
| diario · squeeze | 320 | 43 % | -9.4 |
| diario · ichimoku_tenkan_kijun | 1,717 | 44 % | -9.6 |
| 30 min · supertrend | 1,727 | 44 % | -9.6 |
| diario · hueco | 300 | 45 % | -10.0 |
| diario · wavetrend | 48 | 56 % | -10.4 |
| diario · rsi_tendencia | 826 | 43 % | -10.9 |
| diario · ut_bot | 344 | 45 % | -11.0 |
| ayer vs grupo | 1,709 | 43 % | -11.4 |
| diario · ichimoku_nube | 1,435 | 42 % | -11.8 |
| 30 min · figura canal | 228 | 48 % | -14.0 |
| diario · donchian_20 | 250 | 36 % | -18.8 |
| 30 min · bollinger_reversion | 448 | 42 % | -19.0 |
| diario · adx_dmi | 374 | 36 % | -19.0 |
| diario · figura soporte_resistencia | 66 | 30 % | -19.7 |
| diario · bollinger_ruptura | 114 | 32 % | -20.2 |
| 30 min · figura doble_suelo_techo | 38 | 42 % | -23.7 |
| diario · velas_envolvente | 72 | 29 % | -25.0 |
| 30 min · hull | 164 | 45 % | -25.6 |
| 30 min · fibonacci | 42 | 38 % | -26.2 |

## Pronósticos pendientes de la última tanda (2026-12-29, 14:30)

| activo | plazo | dice | probabilidad |
|---|---|---|---:|
| UPS | 5 días | sube | 58 % |
| MO | 5 días | sube | 58 % |
| ABBV | 5 días | sube | 58 % |
| SBUX | 5 días | sube | 57 % |
| XLV | 5 días | sube | 57 % |
| HON | 5 días | sube | 57 % |
| AAPL | 5 días | sube | 57 % |
| UNH | 5 días | sube | 57 % |
| SO | 5 días | sube | 57 % |
| TMO | 5 días | sube | 57 % |
| UNP | 5 días | sube | 57 % |
| COST | 5 días | sube | 57 % |
