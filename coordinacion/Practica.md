# PROBABLE practica: predicciones en muchos activos y plazos

Actualizado 30-12 14:30 Lima. Son predicciones para aprender: no abren operaciones ni usan dinero.

Lleva 9,420 predicciones escritas y 3,393 ya calificadas en 4 sesiones.

## Comparación fijada al emitir

Cada sesión de emisión pesa igual. Solo se incluyen días con todas sus tandas calificadas para ese plazo y con referencia registrada. Se excluyen resultados ausentes y empates de precio. La referencia dice que sube o usa la mayoría anterior frente al grupo (sí en empate). Brier menor es mejor. Dar siempre 50 % obtiene 0,25. Un pronóstico de 50 % no suma acierto.

| pregunta | plazo | sesiones | acierto | referencia | diferencia (pp) | Brier |
|---|---|---:|---:|---:|---:|---:|
| sube | 1 hora | 2 | 51.22% | 51.39% | -0.16 | 0.25066 |
| gana | 1 hora | 2 | 50.02% | 47.59% | +2.43 | 0.24982 |
| sube | cierre | 2 | 56.92% | 56.38% | +0.54 | 0.24807 |
| gana | cierre | 2 | 54.56% | 41.93% | +12.63 | 0.24856 |
| sube | 1 día | 1 | 32.72% | 32.35% | +0.37 | 0.25776 |
| gana | 1 día | 1 | 49.82% | 47.25% | +2.56 | 0.25002 |

## Acierto acumulado por predicción (incluye el histórico)

| pregunta | plazo | calificadas | sesiones | acierto |
|---|---|---:|---:|---:|
| ¿sube o baja? | 1 hora | 657 | 3 | 53.3 % |
| ¿sube o baja? | cierre | 657 | 3 | 57.4 % |
| ¿sube o baja? | 1 día | 378 | 2 | 40.2 % |
| ¿le gana a su grupo? | 1 hora | 661 | 3 | 48.3 % |
| ¿le gana a su grupo? | cierre | 661 | 3 | 53.1 % |
| ¿le gana a su grupo? | 1 día | 379 | 2 | 51.2 % |

Con menos de unas 60 sesiones esto todavía es ruido: los activos de un mismo día se mueven juntos y cuentan casi como una sola prueba.

## Por activo

| activo | calificadas | acierto |
|---|---:|---:|
| SPG | 14 | 79 % |
| TMO | 20 | 75 % |
| UPS | 36 | 72 % |
| MRK | 32 | 72 % |
| F | 31 | 68 % |
| LOW | 24 | 67 % |
| COP | 36 | 67 % |
| MO | 35 | 66 % |
| BMY | 35 | 66 % |
| XOM | 36 | 64 % |
| JNJ | 32 | 62 % |
| MDLZ | 29 | 62 % |
| KO | 36 | 61 % |
| V | 36 | 61 % |
| AMD | 36 | 61 % |
| PG | 30 | 60 % |
| QCOM | 30 | 60 % |
| PM | 32 | 59 % |
| XLF | 29 | 59 % |
| WMT | 36 | 58 % |
| ADBE | 36 | 58 % |
| COST | 24 | 58 % |
| OXY | 36 | 58 % |
| AAPL | 36 | 58 % |
| TSLA | 36 | 58 % |
| BLK | 28 | 57 % |
| NEE | 30 | 57 % |
| WFC | 36 | 56 % |
| INTC | 36 | 56 % |
| C | 36 | 56 % |
| TXN | 36 | 56 % |
| QQQ | 36 | 56 % |
| XLE | 36 | 56 % |
| XLK | 36 | 56 % |
| XLV | 36 | 56 % |
| XLP | 36 | 56 % |
| XLY | 36 | 56 % |
| XLB | 36 | 56 % |
| GILD | 20 | 55 % |
| MDT | 26 | 54 % |
| DIS | 32 | 53 % |
| EOG | 32 | 53 % |
| CL | 32 | 53 % |
| AMZN | 36 | 53 % |
| GM | 36 | 53 % |
| NVDA | 36 | 53 % |
| SPY | 36 | 53 % |
| XLI | 36 | 53 % |
| GOOGL | 36 | 50 % |
| CVX | 36 | 50 % |
| AMGN | 26 | 50 % |
| CMCSA | 36 | 50 % |
| MMM | 16 | 50 % |
| SLB | 36 | 50 % |
| BA | 30 | 50 % |
| HON | 16 | 50 % |
| MCD | 26 | 50 % |
| SBUX | 26 | 50 % |
| NKE | 36 | 50 % |
| ABBV | 24 | 50 % |
| AXP | 36 | 50 % |
| AIG | 16 | 50 % |
| CRM | 36 | 50 % |
| TGT | 36 | 50 % |
| DUK | 36 | 50 % |
| SO | 36 | 50 % |
| ACN | 16 | 50 % |
| MA | 36 | 50 % |
| XLU | 36 | 50 % |
| EEM | 36 | 50 % |
| TLT | 30 | 50 % |
| SMH | 36 | 50 % |
| T | 36 | 47 % |
| CSCO | 36 | 47 % |
| LLY | 36 | 47 % |
| USB | 36 | 47 % |
| AVGO | 36 | 47 % |
| FCX | 36 | 47 % |
| HD | 30 | 47 % |
| CAT | 28 | 46 % |
| DIA | 24 | 46 % |
| JPM | 35 | 46 % |
| ABT | 35 | 46 % |
| USO | 22 | 45 % |
| GE | 36 | 44 % |
| PFE | 36 | 44 % |
| VZ | 36 | 44 % |
| UNP | 36 | 44 % |
| CVS | 36 | 44 % |
| SLV | 36 | 44 % |
| LMT | 16 | 44 % |
| BAC | 30 | 43 % |
| MS | 30 | 43 % |
| PEP | 36 | 42 % |
| GS | 24 | 42 % |
| MSFT | 36 | 42 % |
| EFA | 36 | 42 % |
| IEF | 28 | 39 % |
| IWM | 36 | 39 % |
| SCCO | 22 | 36 % |
| UNH | 36 | 36 % |
| ORCL | 35 | 31 % |
| NFLX | 36 | 28 % |
| GLD | 29 | 28 % |
| IBM | 22 | 27 % |
| META | 36 | 19 % |

## Por herramienta

Cada una predice sola cuando ve algo. La última columna usa como referencia retrospectiva siempre sube o la mayoría observada al final frente al grupo. Solo es descriptiva.

| herramienta | calificadas | acierto | diferencia (puntos) |
|---|---:|---:|---:|
| diario · bollinger_reversion | 156 | 70 % | +19.2 |
| 30 min · wavetrend | 292 | 64 % | +15.1 |
| diario · rsi_reversion | 162 | 62 % | +9.9 |
| 30 min · figura fibonacci | 176 | 58 % | +7.4 |
| 30 min · estocastico | 1,507 | 58 % | +4.6 |
| 30 min · figura bandera | 239 | 61 % | +4.6 |
| 30 min · rsi_reversion | 841 | 55 % | +3.3 |
| diario · medias_50_200 | 3,393 | 54 % | +2.2 |
| 5 días vs grupo | 3,385 | 54 % | +2.2 |
| diario · fibonacci | 301 | 65 % | +2.0 |
| diario · figura linea_tendencia | 768 | 53 % | +1.6 |
| diario · hull | 711 | 56 % | +1.4 |
| 30 min · velas_envolvente | 299 | 52 % | +1.3 |
| 30 min · figura soporte_resistencia | 235 | 61 % | +1.3 |
| 30 min · reversion_5 | 3,365 | 53 % | +0.9 |
| diario · heikin_ashi | 2,947 | 53 % | +0.7 |
| 30 min · soporte_resistencia | 3,075 | 53 % | +0.6 |
| diario · estocastico | 1,093 | 52 % | +0.5 |
| diario · precio_media_200 | 3,393 | 52 % | +0.4 |
| 5 días | 3,393 | 52 % | +0.3 |
| diario · chandelier | 740 | 60 % | +0.0 |
| diario · sar_parabolico | 3,393 | 52 % | -0.1 |
| 30 min · ut_bot | 1,126 | 54 % | -0.2 |
| última hora | 3,371 | 51 % | -1.1 |
| diario · soporte_resistencia | 571 | 50 % | -1.8 |
| 30 min · ichimoku_nube | 3,117 | 50 % | -1.8 |
| 30 min · medias_10_30 | 3,393 | 50 % | -2.0 |
| tendencias a favor | 2,579 | 50 % | -2.1 |
| última hora vs grupo | 3,361 | 50 % | -2.1 |
| diario · ut_bot | 596 | 49 % | -2.2 |
| diario · figura canal | 309 | 49 % | -2.3 |
| 30 min · medias_50_200 | 3,393 | 49 % | -2.3 |
| 30 min · ichimoku_tenkan_kijun | 3,347 | 49 % | -2.3 |
| 20 días | 3,375 | 49 % | -2.4 |
| 20 días vs grupo | 3,383 | 49 % | -2.4 |
| diario · reversion_5 | 3,381 | 49 % | -2.6 |
| diario · macd | 3,393 | 49 % | -2.7 |
| 30 min · impulso_20 | 3,387 | 49 % | -2.9 |
| 30 min · heikin_ashi | 2,706 | 49 % | -3.0 |
| día | 3,373 | 49 % | -3.1 |
| 30 min · supertrend | 3,393 | 49 % | -3.2 |
| lugar en 20 días | 3,375 | 48 % | -3.2 |
| 30 min · precio_media_200 | 3,393 | 48 % | -3.3 |
| diario · rsi_tendencia | 1,621 | 48 % | -3.5 |
| día vs grupo | 3,371 | 48 % | -3.6 |
| diario · squeeze | 642 | 48 % | -3.6 |
| 30 min · donchian_20 | 1,015 | 50 % | -3.9 |
| diario · ichimoku_nube | 2,863 | 48 % | -4.0 |
| hueco | 3,351 | 48 % | -4.1 |
| diario · supertrend | 3,393 | 47 % | -4.2 |
| ayer | 3,375 | 48 % | -4.3 |
| 30 min · figura linea_tendencia | 652 | 55 % | -4.6 |
| día vs grupo en la tarde | 2,494 | 49 % | -4.7 |
| diario · impulso_20 | 3,393 | 47 % | -4.7 |
| diario · figura fibonacci | 377 | 47 % | -5.3 |
| 30 min · adx_dmi | 2,255 | 47 % | -5.4 |
| SPY hoy | 3,393 | 46 % | -5.5 |
| diario · figura doble_suelo_techo | 36 | 53 % | -5.6 |
| diario · medias_10_30 | 3,393 | 46 % | -5.6 |
| 30 min · rsi_tendencia | 2,604 | 46 % | -5.9 |
| diario · adx_dmi | 713 | 47 % | -6.0 |
| ayer vs grupo | 3,357 | 46 % | -6.1 |
| diario · hueco | 526 | 44 % | -6.3 |
| diario · ichimoku_tenkan_kijun | 3,373 | 45 % | -6.5 |
| 30 min · sar_parabolico | 3,393 | 45 % | -6.6 |
| diario · gann_cuadrado9 | 654 | 43 % | -6.7 |
| 30 min · macd | 3,393 | 45 % | -7.1 |
| 30 min · gann_cuadrado9 | 147 | 47 % | -8.2 |
| 30 min · squeeze | 367 | 51 % | -8.4 |
| 30 min · figura canal | 474 | 50 % | -8.9 |
| 30 min · bollinger_ruptura | 609 | 51 % | -9.7 |
| diario · figura soporte_resistencia | 134 | 43 % | -9.7 |
| 30 min · bollinger_reversion | 609 | 49 % | -12.2 |
| 30 min · chandelier | 324 | 44 % | -12.3 |
| diario · donchian_20 | 427 | 41 % | -12.4 |
| diario · wavetrend | 102 | 44 % | -13.7 |
| 30 min · fibonacci | 134 | 47 % | -14.2 |
| 30 min · hull | 377 | 44 % | -15.1 |
| 30 min · figura doble_suelo_techo | 70 | 41 % | -15.7 |
| diario · bollinger_ruptura | 156 | 30 % | -20.5 |
| diario · velas_envolvente | 114 | 32 % | -21.9 |
| diario · figura bandera | 12 | 17 % | -33.3 |

## Pronósticos pendientes de la última tanda (2026-12-30, 14:30)

| activo | plazo | dice | probabilidad |
|---|---|---|---:|
| MO | 5 días | sube | 58 % |
| MMM | 5 días | sube | 57 % |
| SBUX | 5 días | sube | 57 % |
| XLY | 5 días | sube | 57 % |
| ACN | 5 días | sube | 56 % |
| PEP | 5 días | sube | 56 % |
| TSLA | 5 días | sube | 56 % |
| XLV | 5 días | sube | 56 % |
| ABBV | 5 días | sube | 56 % |
| KO | 5 días | sube | 56 % |
| MSFT | 5 días | sube | 56 % |
| MMM | 3 días | sube | 56 % |
