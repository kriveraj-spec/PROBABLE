# LAB-TR1 · resultados: ¿los indicadores saben cuál activo es mejor?

Protocolo: `investigacion/LAB_TR1.md`. Generado por `herramientas/labtr1.py`.

**NO PASA.** Exceso semanal de las 5 industrias elegidas sobre tener las 49 por igual.

| regla | tramo | semanas | sin costo, pb | con costo, pb | error | semanas ganadas | p |
|---|---|---|---|---|---|---|---|
| 16 lecturas juntas | 1975–2024 | 2,608 | +11.29 | +6.39 | 2.93 | 53.1 % | 0.0183 |
| 16 lecturas juntas | 1975–1999 | 1,304 | +14.84 | +10.54 | 3.42 | 53.5 % | 0.0033 |
| 16 lecturas juntas | 2000–2009 | 522 | +8.22 | +3.05 | 9.06 | 52.5 % | 0.37078 |
| 16 lecturas juntas | 2010–2024 | 782 | +7.43 | +1.70 | 5.14 | 52.8 % | 0.37073 |
| solo la subida de 12 meses | 1975–2024 | 2,608 | +11.90 | +10.45 | 3.56 | 55.0 % | 0.0015 |
| solo la subida de 12 meses | 1975–1999 | 1,304 | +13.42 | +12.01 | 4.02 | 54.9 % | 0.0015 |
| solo la subida de 12 meses | 2000–2009 | 522 | +9.48 | +7.98 | 11.28 | 57.7 % | 0.23994 |
| solo la subida de 12 meses | 2010–2024 | 782 | +10.99 | +9.48 | 6.28 | 53.5 % | 0.04705 |

## ¿Juntar todo le gana a la lectura más simple? (con costo)

- 1975–2024: -4.06 pb por semana, error 2.83, p 0.94095.
- 1975–1999: -1.48 pb por semana, error 3.30, p 0.67632.
- 2000–2009: -4.93 pb por semana, error 8.83, p 0.73071.
- 2010–2024: -7.78 pb por semana, error 4.88, p 0.9508.

## Cuánto pesa cada lectura al final (pb por semana entre la peor y la mejor industria)

- subida_12m_sin_ultimo_mes: +13.0
- subida_5: -11.0
- lugar_en_rango_20: +9.4
- sobre_media_10: -8.7
- sobre_media_50: +7.3
- subida_60: -5.3
- rsi_14: +5.2
- calma: -4.3
- subida_20: +3.3
- macd: -2.9
- lugar_en_rango_250: +2.9
- bollinger_20: +2.6
- media_50_200: +2.3
- calma_nueva: +2.0
- subida_120: +1.7
- sobre_media_200: -0.5
