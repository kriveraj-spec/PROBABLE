# PROBABLE practica: predicciones en muchos activos y plazos

Actualizado 31-12 12:30 Lima. Son predicciones para aprender: no abren operaciones ni usan dinero.

Lleva 11,360 predicciones escritas y 5,290 ya calificadas en 5 sesiones.

## Comparación fijada al emitir

Cada sesión de emisión pesa igual. Solo se incluyen días con todas sus tandas calificadas para ese plazo y con referencia registrada. Se excluyen resultados ausentes y empates de precio. La referencia dice que sube o usa la mayoría anterior frente al grupo (sí en empate). Brier menor es mejor. Dar siempre 50 % obtiene 0,25. Un pronóstico de 50 % no suma acierto.

| pregunta | plazo | sesiones | acierto | referencia | diferencia (pp) | Brier |
|---|---|---:|---:|---:|---:|---:|
| sube | 1 hora | 3 | 46.69% | 45.73% | +0.97 | 0.25161 |
| gana | 1 hora | 3 | 51.73% | 49.64% | +2.09 | 0.24950 |
| sube | cierre | 3 | 47.55% | 45.53% | +2.02 | 0.25171 |
| gana | cierre | 3 | 55.35% | 43.97% | +11.38 | 0.24887 |
| sube | 1 día | 2 | 25.08% | 24.18% | +0.90 | 0.26135 |
| gana | 1 día | 2 | 56.47% | 50.04% | +6.42 | 0.24853 |

## Acierto acumulado por predicción (incluye el histórico)

| pregunta | plazo | calificadas | sesiones | acierto |
|---|---|---:|---:|---:|
| ¿sube o baja? | 1 hora | 936 | 4 | 48.6 % |
| ¿sube o baja? | cierre | 938 | 4 | 48.8 % |
| ¿sube o baja? | 1 día | 659 | 3 | 30.5 % |
| ¿sube o baja? | 3 días | 106 | 1 | 40.6 % |
| ¿le gana a su grupo? | 1 hora | 942 | 4 | 50.3 % |
| ¿le gana a su grupo? | cierre | 942 | 4 | 54.2 % |
| ¿le gana a su grupo? | 1 día | 661 | 3 | 56.3 % |
| ¿le gana a su grupo? | 3 días | 106 | 1 | 53.8 % |

Con menos de unas 60 sesiones esto todavía es ruido: los activos de un mismo día se mueven juntos y cuentan casi como una sola prueba.

## Por activo

| activo | calificadas | acierto |
|---|---:|---:|
| TMO | 34 | 68 % |
| MRK | 50 | 64 % |
| MDT | 44 | 64 % |
| JNJ | 46 | 63 % |
| TSLA | 56 | 62 % |
| MO | 55 | 62 % |
| BMY | 55 | 62 % |
| UPS | 56 | 61 % |
| SPG | 32 | 59 % |
| COST | 44 | 59 % |
| KO | 56 | 59 % |
| ADBE | 56 | 57 % |
| ACN | 32 | 56 % |
| SMH | 52 | 56 % |
| CRM | 56 | 55 % |
| GM | 56 | 55 % |
| QQQ | 56 | 55 % |
| PM | 38 | 55 % |
| USO | 38 | 55 % |
| ABT | 55 | 55 % |
| PG | 46 | 54 % |
| DIS | 46 | 54 % |
| QCOM | 50 | 54 % |
| NEE | 50 | 54 % |
| XLY | 52 | 54 % |
| AMZN | 56 | 54 % |
| INTC | 56 | 54 % |
| COP | 56 | 54 % |
| OXY | 56 | 54 % |
| AMD | 56 | 54 % |
| MDLZ | 45 | 53 % |
| F | 49 | 53 % |
| BA | 50 | 52 % |
| GOOGL | 56 | 52 % |
| CSCO | 56 | 52 % |
| C | 56 | 52 % |
| V | 56 | 52 % |
| WMT | 56 | 52 % |
| NVDA | 56 | 52 % |
| AAPL | 56 | 52 % |
| XLK | 56 | 52 % |
| GILD | 34 | 50 % |
| CMCSA | 56 | 50 % |
| SLB | 56 | 50 % |
| MCD | 40 | 50 % |
| LLY | 56 | 50 % |
| TXN | 56 | 50 % |
| DUK | 56 | 50 % |
| XLF | 45 | 49 % |
| XOM | 56 | 48 % |
| PFE | 56 | 48 % |
| FCX | 56 | 48 % |
| XLV | 56 | 48 % |
| XLI | 56 | 48 % |
| XLB | 56 | 48 % |
| SLV | 56 | 48 % |
| EOG | 46 | 48 % |
| AMGN | 44 | 48 % |
| GS | 44 | 48 % |
| LOW | 40 | 48 % |
| IEF | 36 | 47 % |
| AIG | 32 | 47 % |
| GE | 56 | 46 % |
| WFC | 56 | 46 % |
| CVX | 56 | 46 % |
| LMT | 28 | 46 % |
| MSFT | 56 | 46 % |
| XLE | 56 | 46 % |
| NKE | 52 | 46 % |
| MS | 50 | 46 % |
| TLT | 50 | 46 % |
| MMM | 24 | 46 % |
| HON | 24 | 46 % |
| BLK | 40 | 45 % |
| T | 56 | 45 % |
| CVS | 56 | 45 % |
| SO | 56 | 45 % |
| SPY | 56 | 45 % |
| VZ | 52 | 44 % |
| XLP | 52 | 44 % |
| TGT | 48 | 44 % |
| JPM | 55 | 44 % |
| USB | 55 | 44 % |
| ABBV | 44 | 43 % |
| AVGO | 56 | 43 % |
| UNP | 52 | 42 % |
| GLD | 45 | 42 % |
| CL | 50 | 42 % |
| ORCL | 55 | 42 % |
| DIA | 36 | 42 % |
| AXP | 56 | 41 % |
| MA | 56 | 41 % |
| EEM | 56 | 41 % |
| BAC | 50 | 40 % |
| XLU | 55 | 40 % |
| IWM | 56 | 39 % |
| PEP | 56 | 38 % |
| UNH | 56 | 38 % |
| CAT | 40 | 38 % |
| SBUX | 43 | 37 % |
| HD | 50 | 36 % |
| EFA | 56 | 36 % |
| NFLX | 56 | 34 % |
| IBM | 30 | 33 % |
| SCCO | 30 | 33 % |
| META | 56 | 23 % |

## Por herramienta

Cada una predice sola cuando ve algo. La última columna usa como referencia retrospectiva siempre sube o la mayoría observada al final frente al grupo. Solo es descriptiva.

| herramienta | calificadas | acierto | diferencia (puntos) |
|---|---:|---:|---:|
| diario · bollinger_reversion | 166 | 70 % | +19.9 |
| 30 min · figura fibonacci | 268 | 61 % | +16.4 |
| 30 min · wavetrend | 408 | 63 % | +15.2 |
| 30 min · velas_envolvente | 427 | 55 % | +10.1 |
| diario · estocastico | 1,920 | 54 % | +8.8 |
| 30 min · figura bandera | 369 | 60 % | +8.1 |
| diario · medias_50_200 | 5,290 | 55 % | +7.5 |
| 30 min · figura soporte_resistencia | 391 | 60 % | +7.4 |
| 5 días vs grupo | 5,274 | 53 % | +6.0 |
| diario · precio_media_200 | 5,290 | 53 % | +5.9 |
| diario · figura fibonacci | 551 | 53 % | +5.6 |
| 30 min · rsi_reversion | 1,272 | 55 % | +5.5 |
| 30 min · gann_cuadrado9 | 223 | 54 % | +5.4 |
| 30 min · chandelier | 610 | 51 % | +5.2 |
| 30 min · ut_bot | 1,688 | 55 % | +5.2 |
| 30 min · soporte_resistencia | 4,892 | 53 % | +5.2 |
| 30 min · squeeze | 643 | 56 % | +5.1 |
| diario · soporte_resistencia | 861 | 52 % | +5.1 |
| diario · rsi_reversion | 238 | 57 % | +5.0 |
| diario · adx_dmi | 1,084 | 52 % | +5.0 |
| 30 min · reversion_5 | 5,252 | 51 % | +4.1 |
| diario · reversion_5 | 5,278 | 51 % | +4.1 |
| 30 min · estocastico | 2,603 | 52 % | +4.0 |
| diario · figura canal | 449 | 51 % | +4.0 |
| 30 min · figura linea_tendencia | 1,023 | 56 % | +3.9 |
| 30 min · medias_10_30 | 5,290 | 51 % | +3.8 |
| SPY hoy | 5,290 | 51 % | +3.8 |
| 30 min · impulso_20 | 5,284 | 51 % | +3.7 |
| día | 5,262 | 51 % | +3.6 |
| diario · ichimoku_nube | 4,486 | 51 % | +3.5 |
| 20 días | 5,260 | 51 % | +3.5 |
| última hora | 5,252 | 51 % | +3.4 |
| tendencias a favor | 4,022 | 51 % | +3.3 |
| 30 min · ichimoku_tenkan_kijun | 5,188 | 50 % | +3.3 |
| diario · fibonacci | 451 | 63 % | +3.1 |
| diario · supertrend | 5,290 | 50 % | +2.9 |
| 20 días vs grupo | 5,278 | 50 % | +2.8 |
| día vs grupo | 5,252 | 50 % | +2.5 |
| diario · medias_10_30 | 5,290 | 50 % | +2.4 |
| 5 días | 5,286 | 50 % | +2.4 |
| diario · rsi_tendencia | 2,516 | 49 % | +2.3 |
| 30 min · heikin_ashi | 4,298 | 50 % | +2.3 |
| 30 min · supertrend | 5,290 | 49 % | +2.1 |
| última hora vs grupo | 5,236 | 49 % | +1.8 |
| 30 min · donchian_20 | 1,837 | 51 % | +1.7 |
| hueco | 5,196 | 49 % | +1.7 |
| diario · hull | 1,218 | 49 % | +1.6 |
| diario · sar_parabolico | 5,290 | 49 % | +1.6 |
| ayer | 5,252 | 49 % | +1.6 |
| diario · figura linea_tendencia | 1,205 | 48 % | +1.5 |
| diario · ichimoku_tenkan_kijun | 5,256 | 49 % | +1.4 |
| 30 min · macd | 5,290 | 48 % | +1.2 |
| diario · heikin_ashi | 4,510 | 50 % | +1.2 |
| diario · chandelier | 1,036 | 56 % | +1.2 |
| diario · impulso_20 | 5,290 | 48 % | +1.1 |
| diario · squeeze | 968 | 48 % | +0.8 |
| 30 min · ichimoku_nube | 4,610 | 49 % | +0.8 |
| 30 min · medias_50_200 | 5,290 | 48 % | +0.6 |
| 30 min · rsi_tendencia | 4,081 | 48 % | +0.5 |
| lugar en 20 días | 5,250 | 47 % | +0.4 |
| 30 min · sar_parabolico | 5,290 | 47 % | +0.2 |
| 30 min · precio_media_200 | 5,290 | 47 % | -0.0 |
| ayer vs grupo | 5,202 | 47 % | -0.1 |
| día vs grupo en la tarde | 3,822 | 48 % | -0.2 |
| diario · macd | 5,290 | 46 % | -0.7 |
| 30 min · fibonacci | 344 | 46 % | -0.9 |
| 30 min · figura canal | 752 | 51 % | -1.1 |
| diario · ut_bot | 814 | 49 % | -1.1 |
| 30 min · adx_dmi | 3,306 | 47 % | -2.2 |
| diario · velas_envolvente | 291 | 43 % | -2.4 |
| diario · gann_cuadrado9 | 1,032 | 44 % | -2.4 |
| diario · hueco | 694 | 45 % | -2.7 |
| diario · figura doble_suelo_techo | 56 | 45 % | -3.6 |
| 30 min · bollinger_ruptura | 1,035 | 51 % | -3.8 |
| 30 min · hull | 593 | 47 % | -4.9 |
| 30 min · figura doble_suelo_techo | 122 | 45 % | -4.9 |
| 30 min · bollinger_reversion | 1,035 | 49 % | -5.4 |
| diario · donchian_20 | 573 | 42 % | -6.3 |
| diario · figura soporte_resistencia | 202 | 39 % | -7.4 |
| diario · wavetrend | 156 | 46 % | -7.7 |
| diario · bollinger_ruptura | 166 | 30 % | -21.1 |
| diario · figura bandera | 30 | 20 % | -30.0 |

## Pronósticos pendientes de la última tanda (2026-12-31, 12:30)

| activo | plazo | dice | probabilidad |
|---|---|---|---:|
| ACN | 5 días | sube | 58 % |
| SCCO | 5 días | sube | 58 % |
| XOM | 5 días | sube | 57 % |
| AAPL | 5 días | sube | 56 % |
| TSLA | 5 días | sube | 56 % |
| MMM | 5 días | sube | 56 % |
| MSFT | 5 días | sube | 56 % |
| MDT | 5 días | sube | 56 % |
| SLV | 5 días | sube | 56 % |
| BLK | 5 días | sube | 55 % |
| WMT | 5 días | sube | 55 % |
| UNP | 5 días | sube | 55 % |
