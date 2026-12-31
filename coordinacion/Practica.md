# PROBABLE practica: predicciones en muchos activos y plazos

Actualizado 31-12 16:00 Lima. Son predicciones para aprender: no abren operaciones ni usan dinero.

Lleva 12,370 predicciones escritas y 7,576 ya calificadas en 5 sesiones.

## Comparación fijada al emitir

Cada sesión de emisión pesa igual. Solo se incluyen días con todas sus tandas calificadas para ese plazo y con referencia registrada. Se excluyen resultados ausentes y empates de precio. La referencia dice que sube o usa la mayoría anterior frente al grupo (sí en empate). Brier menor es mejor. Dar siempre 50 % obtiene 0,25. Un pronóstico de 50 % no suma acierto.

| pregunta | plazo | sesiones | acierto | referencia | diferencia (pp) | Brier |
|---|---|---:|---:|---:|---:|---:|
| sube | 1 hora | 4 | 44.20% | 44.59% | -0.38 | 0.25200 |
| gana | 1 hora | 4 | 51.00% | 48.58% | +2.42 | 0.24963 |
| sube | cierre | 4 | 50.63% | 51.41% | -0.78 | 0.25078 |
| gana | cierre | 4 | 53.80% | 45.18% | +8.62 | 0.24899 |
| sube | 1 día | 3 | 20.87% | 19.68% | +1.19 | 0.26280 |
| gana | 1 día | 3 | 56.15% | 47.00% | +9.15 | 0.24862 |
| sube | 3 días | 1 | 16.48% | 14.65% | +1.83 | 0.27707 |
| gana | 3 días | 1 | 55.31% | 42.49% | +12.82 | 0.24829 |

## Acierto acumulado por predicción (incluye el histórico)

| pregunta | plazo | calificadas | sesiones | acierto |
|---|---|---:|---:|---:|
| ¿sube o baja? | 1 hora | 1,230 | 5 | 45.8 % |
| ¿sube o baja? | cierre | 1,232 | 5 | 51.5 % |
| ¿sube o baja? | 1 día | 940 | 4 | 25.1 % |
| ¿sube o baja? | 3 días | 379 | 2 | 23.2 % |
| ¿le gana a su grupo? | 1 hora | 1,237 | 5 | 50.0 % |
| ¿le gana a su grupo? | cierre | 1,237 | 5 | 53.0 % |
| ¿le gana a su grupo? | 1 día | 942 | 4 | 56.1 % |
| ¿le gana a su grupo? | 3 días | 379 | 2 | 54.9 % |

Con menos de unas 60 sesiones esto todavía es ruido: los activos de un mismo día se mueven juntos y cuentan casi como una sola prueba.

## Por activo

| activo | calificadas | acierto |
|---|---:|---:|
| USO | 56 | 66 % |
| TMO | 52 | 63 % |
| TSLA | 80 | 61 % |
| QCOM | 68 | 57 % |
| MDT | 66 | 56 % |
| SMH | 74 | 55 % |
| UPS | 76 | 55 % |
| SLV | 80 | 55 % |
| MO | 79 | 54 % |
| BMY | 79 | 54 % |
| MRK | 74 | 54 % |
| PM | 52 | 54 % |
| ACN | 52 | 54 % |
| AMZN | 80 | 54 % |
| XOM | 80 | 54 % |
| OXY | 80 | 54 % |
| GM | 80 | 54 % |
| NVDA | 80 | 54 % |
| XLE | 80 | 54 % |
| COST | 60 | 53 % |
| ABT | 79 | 53 % |
| WMT | 80 | 52 % |
| COP | 80 | 52 % |
| XLK | 80 | 52 % |
| MCD | 56 | 52 % |
| JNJ | 68 | 51 % |
| CVX | 80 | 51 % |
| AMD | 80 | 51 % |
| FCX | 80 | 51 % |
| QQQ | 80 | 51 % |
| INTC | 80 | 50 % |
| CSCO | 80 | 50 % |
| CMCSA | 80 | 50 % |
| NEE | 72 | 50 % |
| SPG | 42 | 50 % |
| ADBE | 80 | 49 % |
| DIS | 68 | 49 % |
| PG | 62 | 48 % |
| GS | 60 | 48 % |
| DIA | 52 | 48 % |
| SCCO | 44 | 48 % |
| GOOGL | 80 | 48 % |
| WFC | 80 | 48 % |
| PFE | 80 | 48 % |
| CRM | 80 | 48 % |
| AAPL | 80 | 48 % |
| MSFT | 80 | 48 % |
| BA | 72 | 47 % |
| TLT | 72 | 47 % |
| KO | 80 | 46 % |
| SLB | 80 | 46 % |
| XLV | 80 | 46 % |
| XLI | 80 | 46 % |
| AIG | 52 | 46 % |
| MDLZ | 65 | 46 % |
| VZ | 74 | 46 % |
| XLY | 74 | 46 % |
| IEF | 48 | 46 % |
| TGT | 68 | 46 % |
| USB | 79 | 46 % |
| XLB | 79 | 46 % |
| F | 73 | 45 % |
| DUK | 80 | 45 % |
| AXP | 76 | 45 % |
| XLF | 65 | 45 % |
| NKE | 74 | 45 % |
| MS | 72 | 44 % |
| LOW | 54 | 44 % |
| ORCL | 79 | 44 % |
| EOG | 68 | 44 % |
| GE | 80 | 44 % |
| T | 80 | 44 % |
| C | 80 | 44 % |
| V | 80 | 44 % |
| SO | 80 | 44 % |
| BLK | 58 | 43 % |
| TXN | 80 | 42 % |
| EEM | 80 | 42 % |
| AMGN | 62 | 42 % |
| CL | 74 | 42 % |
| XLP | 74 | 42 % |
| JPM | 79 | 42 % |
| XLU | 79 | 42 % |
| HON | 36 | 42 % |
| SBUX | 65 | 42 % |
| CAT | 58 | 41 % |
| PEP | 80 | 41 % |
| LLY | 80 | 41 % |
| SPY | 80 | 41 % |
| ABBV | 64 | 41 % |
| LMT | 42 | 40 % |
| GILD | 52 | 40 % |
| NFLX | 80 | 40 % |
| AVGO | 80 | 40 % |
| IWM | 80 | 40 % |
| GLD | 61 | 39 % |
| BAC | 72 | 39 % |
| UNH | 80 | 38 % |
| UNP | 74 | 36 % |
| HD | 72 | 36 % |
| MA | 76 | 36 % |
| IBM | 44 | 34 % |
| EFA | 80 | 34 % |
| CVS | 79 | 33 % |
| MMM | 40 | 30 % |
| META | 80 | 26 % |

## Por herramienta

Cada una predice sola cuando ve algo. La última columna usa como referencia retrospectiva siempre sube o la mayoría observada al final frente al grupo. Solo es descriptiva.

| herramienta | calificadas | acierto | diferencia (puntos) |
|---|---:|---:|---:|
| diario · bollinger_reversion | 220 | 74 % | +27.3 |
| 30 min · figura fibonacci | 328 | 60 % | +18.3 |
| 30 min · wavetrend | 799 | 63 % | +12.3 |
| 30 min · gann_cuadrado9 | 305 | 56 % | +10.2 |
| diario · estocastico | 2,912 | 55 % | +10.0 |
| diario · figura fibonacci | 777 | 56 % | +9.7 |
| diario · soporte_resistencia | 1,157 | 54 % | +9.6 |
| 30 min · figura soporte_resistencia | 481 | 60 % | +9.6 |
| 30 min · figura linea_tendencia | 1,297 | 57 % | +8.8 |
| diario · rsi_reversion | 326 | 56 % | +8.6 |
| 30 min · ut_bot | 2,320 | 55 % | +8.0 |
| 30 min · figura bandera | 469 | 57 % | +7.9 |
| 30 min · chandelier | 824 | 51 % | +7.8 |
| diario · medias_50_200 | 7,576 | 53 % | +7.8 |
| 30 min · squeeze | 803 | 57 % | +7.6 |
| diario · reversion_5 | 7,560 | 53 % | +7.5 |
| diario · adx_dmi | 1,519 | 53 % | +7.4 |
| 30 min · soporte_resistencia | 7,040 | 53 % | +7.2 |
| 30 min · donchian_20 | 2,701 | 53 % | +6.8 |
| 30 min · rsi_reversion | 2,198 | 54 % | +6.7 |
| 5 días vs grupo | 7,558 | 52 % | +6.6 |
| diario · precio_media_200 | 7,576 | 52 % | +6.4 |
| diario · supertrend | 7,576 | 52 % | +6.1 |
| diario · figura canal | 651 | 53 % | +6.0 |
| 30 min · heikin_ashi | 6,174 | 52 % | +5.7 |
| última hora | 7,520 | 51 % | +5.6 |
| 20 días | 7,530 | 51 % | +5.6 |
| diario · fibonacci | 695 | 64 % | +5.5 |
| 20 días vs grupo | 7,562 | 51 % | +5.1 |
| SPY hoy | 7,576 | 51 % | +4.9 |
| diario · medias_10_30 | 7,576 | 51 % | +4.9 |
| 30 min · velas_envolvente | 607 | 49 % | +4.8 |
| diario · ichimoku_nube | 6,334 | 50 % | +4.7 |
| 30 min · macd | 7,576 | 50 % | +4.7 |
| 30 min · reversion_5 | 7,522 | 50 % | +4.7 |
| día | 7,522 | 50 % | +4.6 |
| 30 min · medias_10_30 | 7,576 | 50 % | +4.4 |
| tendencias a favor | 5,764 | 50 % | +4.4 |
| 30 min · impulso_20 | 7,568 | 50 % | +4.3 |
| hueco | 7,450 | 50 % | +4.3 |
| diario · ichimoku_tenkan_kijun | 7,536 | 50 % | +4.2 |
| día vs grupo | 7,508 | 50 % | +4.1 |
| 30 min · ichimoku_tenkan_kijun | 7,376 | 50 % | +4.0 |
| 30 min · bollinger_ruptura | 1,325 | 53 % | +3.8 |
| diario · impulso_20 | 7,564 | 49 % | +3.7 |
| 30 min · sar_parabolico | 7,576 | 49 % | +3.7 |
| 30 min · estocastico | 4,069 | 51 % | +3.6 |
| última hora vs grupo | 7,496 | 49 % | +3.1 |
| 30 min · supertrend | 7,576 | 49 % | +3.0 |
| día vs grupo en la tarde | 5,344 | 49 % | +2.9 |
| ayer vs grupo | 7,452 | 49 % | +2.8 |
| ayer | 7,532 | 48 % | +2.6 |
| diario · chandelier | 1,314 | 52 % | +2.4 |
| 30 min · figura doble_suelo_techo | 160 | 49 % | +1.9 |
| diario · figura linea_tendencia | 1,603 | 47 % | +1.9 |
| 5 días | 7,566 | 47 % | +1.7 |
| 30 min · rsi_tendencia | 6,073 | 48 % | +1.6 |
| diario · hull | 1,810 | 48 % | +1.5 |
| diario · rsi_tendencia | 3,645 | 47 % | +1.5 |
| diario · sar_parabolico | 7,576 | 47 % | +1.4 |
| 30 min · ichimoku_nube | 6,562 | 47 % | +1.2 |
| 30 min · medias_50_200 | 7,576 | 47 % | +1.1 |
| 30 min · figura canal | 982 | 50 % | +0.8 |
| lugar en 20 días | 7,522 | 46 % | +0.6 |
| diario · heikin_ashi | 6,086 | 46 % | +0.4 |
| 30 min · fibonacci | 478 | 43 % | +0.2 |
| diario · macd | 7,576 | 46 % | +0.2 |
| diario · velas_envolvente | 519 | 47 % | -0.2 |
| 30 min · precio_media_200 | 7,576 | 45 % | -0.3 |
| diario · squeeze | 1,258 | 45 % | -0.4 |
| 30 min · hull | 717 | 48 % | -1.3 |
| 30 min · adx_dmi | 4,881 | 46 % | -1.3 |
| diario · gann_cuadrado9 | 1,632 | 44 % | -2.1 |
| diario · ut_bot | 1,189 | 46 % | -2.3 |
| 30 min · bollinger_reversion | 1,325 | 47 % | -2.6 |
| diario · hueco | 910 | 44 % | -2.7 |
| diario · figura doble_suelo_techo | 80 | 44 % | -3.8 |
| diario · wavetrend | 226 | 46 % | -5.8 |
| diario · donchian_20 | 815 | 40 % | -6.7 |
| diario · figura soporte_resistencia | 266 | 33 % | -13.2 |
| diario · figura bandera | 60 | 33 % | -20.0 |
| diario · bollinger_ruptura | 220 | 26 % | -20.9 |

## Pronósticos pendientes de la última tanda (2026-12-31, 14:30)

| activo | plazo | dice | probabilidad |
|---|---|---|---:|
| ACN | 5 días | sube | 58 % |
| COST | 5 días | sube | 56 % |
| AAPL | 5 días | sube | 56 % |
| XOM | 5 días | sube | 56 % |
| MMM | 5 días | sube | 56 % |
| MSFT | 5 días | sube | 56 % |
| UNP | 5 días | sube | 56 % |
| XLY | 5 días | sube | 56 % |
| SBUX | 5 días | sube | 56 % |
| WMT | 5 días | sube | 56 % |
| ACN | 3 días | sube | 56 % |
| MDT | 5 días | sube | 56 % |
