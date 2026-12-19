# LAB-67 · impulso intradía con zona de ruido (resultados)

Datos: 16 activos, velas SIP de 15 minutos; reglas del artículo fijadas antes; 2022–2024 juzga, 2016–2021 descriptivo (2025+ sellado). Posición unitaria, sin apalancamiento, neto de costos (ida y vuelta de la regla N por operación). Nunca duerme con posición.

## Veredicto: NO PASA

- **H1** (SPY 2022–24, neto diario > 0): +2.23 pb/día, p 0.042, Sharpe 0.81 → pasa.
- **H2** (cartera de 16 activos, igual peso): -3.10 pb/día, p 0.999, Sharpe -1.58 → no pasa.

## Por activo (artículo)

| activo | operaciones | bruto 16–21 pb/día | neto 16–21 pb/día | bruto 22–24 pb/día | neto 22–24 pb/día | Sharpe neto 22–24 |
|---|---|---|---|---|---|---|
| AAPL | 2066 | +2.71 | -2.68 | +0.42 | -5.32 | -1.19 |
| CPER | 434 | +2.24 | -3.20 | +3.36 | -1.78 | -0.59 |
| DIA | 2070 | -0.13 | -2.44 | -0.38 | -2.99 | -1.16 |
| FCX | 2093 | -8.76 | -14.36 | -6.43 | -12.08 | -2.06 |
| GLD | 1969 | -0.40 | -2.69 | +1.84 | -0.60 | -0.32 |
| IWM | 2274 | -0.18 | -2.83 | -1.63 | -4.38 | -1.22 |
| MSFT | 2082 | +1.42 | -4.04 | +0.41 | -5.38 | -1.27 |
| NVDA | 2023 | +7.41 | +2.16 | +6.89 | +1.16 | 0.14 |
| QQQ | 1995 | +4.23 | +2.00 | +6.78 | +4.44 | 1.29 |
| SCCO | 2092 | -1.92 | -7.55 | -6.85 | -12.45 | -2.42 |
| SPY | 2050 | +1.93 | -0.18 | +4.46 | +2.23 | 0.81 |
| TLT | 2077 | +0.29 | -2.36 | +1.94 | -0.61 | -0.27 |
| XLE | 2151 | -0.09 | -3.49 | -0.75 | -3.91 | -1.06 |
| XLF | 2067 | +0.55 | -4.10 | -1.05 | -5.99 | -2.11 |
| XLK | 1988 | +2.44 | -0.28 | +6.78 | +3.95 | 1.07 |
| XLV | 2193 | +1.11 | -1.70 | -2.83 | -5.92 | -2.44 |

## Variantes (descriptivo, cartera igual peso)

| variante | neto 16–21 pb/día | neto 22–24 pb/día | SPY neto 22–24 pb/día |
|---|---|---|---|
| artículo (×1, stop VWAP) | -2.84 | -3.10 | +2.23 |
| zona ×1,5, stop VWAP | -1.69 | -1.74 | +2.00 |
| zona ×1, stop solo borde | -2.29 | -2.77 | +2.44 |

## Por año (artículo)

| año | SPY pb/día | cartera pb/día |
|---|---|---|
| 2016 | -4.54 | -4.41 |
| 2017 | -2.86 | -3.32 |
| 2018 | +6.54 | +1.49 |
| 2019 | -1.30 | -3.76 |
| 2020 | -1.43 | -4.39 |
| 2021 | +2.38 | -2.71 |
| 2022 | +4.04 | -3.36 |
| 2023 | +2.80 | -2.34 |
| 2024 | -0.15 | -3.59 |

Lectura: el artículo reporta Sharpe ≈ 1,3 en SPY 2007–2024 con apalancamiento por volatilidad. Aquí se mide sin apalancar (el signo no cambia) y con costos de PROBABLE. Si el bruto es positivo y el neto no, la señal existe pero no paga los costos.
