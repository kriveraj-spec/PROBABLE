# Laboratorio · tanda 1 · resultados y dictamen

Protocolo: [Laboratorio](Laboratorio.md), congelado con la etiqueta `LAB-1` antes de simular. 28.729 operaciones en diseño (2016–2021) y 15.096 en validación (2022–2024), en 10 ETF, con costos conservadores. Reproducir con `uv run python -m herramientas.laboratorio` (unos 2,5 minutos, un proceso por ETF).

## Dictamen (Claude, 8 dic 2026)

**Ninguna de las 24 estrategias supera el diseño.** La mejor (`intra_caida0.75_ninguno`) tiene un exceso de +0,005 % por operación con p ajustado 0,99. Por protocolo no hay supervivientes, nada pasa a validación y **la prueba final 2025–2026 sigue intacta**.

Lo que enseña, sin valor confirmatorio:

- **Comprar caídas sí gana dinero en bruto, pero no más que mantener el ETF.** Varias estrategias tienen rendimiento neto positivo (RSI(2) a 3 días: +0,16 % por operación en diseño, 55 % de aciertos), pero ese número es casi todo deriva alcista de 2016–2021. Frente a mantener el ETF la misma ventana, el exceso es cero o negativo.
- **Las caídas extremas (z < −2) siguen cayendo** al día siguiente en promedio: exceso de −0,36 % en diseño. Es lo contrario de la reversión.
- Los filtros de tendencia y volatilidad no cambian el cuadro.
- En validación, la RSI(2) a 3 días es la única con exceso positivo (+0,03 a +0,06 %), sin significancia (p ajustado ≥ 0,93). Es una nota para el futuro, no una señal.

## Qué sigue

Con G01 v1, G01 v2 y esta tanda, el patrón es claro: con barras de 15 minutos y ETF muy líquidos, las reglas técnicas simples no superan la deriva después de costos. Para la tanda 2 conviene cambiar el tipo de información, no ajustar umbrales: rotación entre ETF (fuerza relativa), señales de varios activos a la vez (por ejemplo, bonos frente a acciones) o el calendario (efectos de fin de mes y de días de anuncios).

## Tablas completas

### Diseño 2016–2021 (24 estrategias, 28729 operaciones)

| Estrategia | oper. | exceso % | r neto % | aciertos % | t | p bruto | p ajustado |
|---|---|---|---|---|---|---|---|
| intra_caida0.75_ninguno | 2265.0 | 0.005 | 0.015 | 52.6 | 0.13 | 0.433 | 0.987 |
| rsi2_10_d1_tendencia | 1480.0 | -0.001 | 0.063 | 55.1 | -0.02 | 0.520 | 0.994 |
| rev_z1.5_d3_vol_baja | 391.0 | -0.005 | 0.172 | 57.5 | -0.03 | 0.532 | 0.994 |
| rsi2_10_d3_ninguno | 1788.0 | -0.021 | 0.158 | 54.9 | -0.17 | 0.603 | 0.997 |
| rev_z2.0_d3_vol_baja | 219.0 | -0.045 | 0.134 | 56.6 | -0.21 | 0.603 | 0.997 |
| rsi2_10_d1_ninguno | 2337.0 | -0.015 | 0.044 | 54.5 | -0.27 | 0.617 | 0.999 |
| rev_z2.0_d1_vol_baja | 235.0 | -0.039 | 0.021 | 54.5 | -0.38 | 0.663 | 1.000 |
| rev_z1.5_d1_vol_baja | 442.0 | -0.041 | 0.019 | 54.5 | -0.53 | 0.719 | 1.000 |
| rev_z1.5_d3_tendencia | 510.0 | -0.102 | 0.090 | 56.7 | -0.57 | 0.738 | 1.000 |
| rev_z1.5_d3_ninguno | 779.0 | -0.120 | 0.059 | 56.0 | -0.60 | 0.745 | 1.000 |
| rsi2_10_d3_tendencia | 1159.0 | -0.057 | 0.135 | 54.7 | -0.63 | 0.752 | 1.000 |
| rsi2_10_d3_vol_baja | 901.0 | -0.063 | 0.112 | 54.7 | -0.70 | 0.771 | 1.000 |
| intra_caida0.75_vol_baja | 1240.0 | -0.023 | -0.015 | 52.8 | -0.71 | 0.761 | 1.000 |
| rsi2_10_d1_vol_baja | 1159.0 | -0.031 | 0.028 | 54.9 | -0.73 | 0.783 | 1.000 |
| rev_z1.5_d1_tendencia | 607.0 | -0.076 | -0.011 | 56.0 | -0.75 | 0.776 | 1.000 |
| rev_z2.0_d3_tendencia | 294.0 | -0.270 | -0.072 | 55.4 | -0.85 | 0.819 | 1.000 |
| intra_caida0.5_ninguno | 4089.0 | -0.027 | -0.018 | 51.3 | -0.94 | 0.847 | 1.000 |
| rev_z2.0_d3_ninguno | 446.0 | -0.352 | -0.170 | 54.5 | -1.09 | 0.867 | 1.000 |
| rev_z2.0_d1_tendencia | 331.0 | -0.178 | -0.110 | 53.2 | -1.16 | 0.880 | 1.000 |
| intra_caida0.75_tendencia | 1621.0 | -0.052 | -0.039 | 51.4 | -1.45 | 0.925 | 1.000 |
| rev_z1.5_d1_ninguno | 933.0 | -0.174 | -0.113 | 52.8 | -1.46 | 0.922 | 1.000 |
| intra_caida0.5_vol_baja | 2157.0 | -0.037 | -0.028 | 52.2 | -1.51 | 0.937 | 1.000 |
| rev_z2.0_d1_ninguno | 505.0 | -0.361 | -0.299 | 49.9 | -1.72 | 0.951 | 1.000 |
| intra_caida0.5_tendencia | 2841.0 | -0.072 | -0.058 | 51.6 | -2.74 | 0.999 | 1.000 |

**Pasan a validación (0):** ninguna

**Superan validación:** ninguna

### Todas las estrategias en validación (descriptivo, sin peso)

| Estrategia | oper. | exceso % | r neto % | aciertos % | t | p bruto | p ajustado |
|---|---|---|---|---|---|---|---|
| rsi2_10_d3_vol_baja | 532.0 | 0.056 | 0.154 | 52.3 | 0.40 | 0.362 | 0.934 |
| rsi2_10_d3_ninguno | 983.0 | 0.032 | 0.127 | 51.7 | 0.24 | 0.376 | 0.964 |
| rsi2_10_d3_tendencia | 576.0 | -0.025 | 0.093 | 53.0 | -0.21 | 0.590 | 0.994 |
| rsi2_10_d1_tendencia | 760.0 | -0.017 | 0.022 | 53.6 | -0.29 | 0.610 | 0.994 |
| rsi2_10_d1_vol_baja | 713.0 | -0.033 | -0.001 | 50.4 | -0.51 | 0.698 | 1.000 |
| intra_caida0.75_tendencia | 733.0 | -0.023 | -0.002 | 49.4 | -0.51 | 0.678 | 1.000 |
| rev_z2.0_d3_vol_baja | 113.0 | -0.139 | -0.052 | 51.3 | -0.52 | 0.684 | 1.000 |
| rsi2_10_d1_ninguno | 1347.0 | -0.044 | -0.013 | 51.7 | -0.58 | 0.752 | 1.000 |
| intra_caida0.5_tendencia | 1388.0 | -0.024 | -0.004 | 50.4 | -0.71 | 0.760 | 1.000 |
| rev_z1.5_d3_tendencia | 272.0 | -0.158 | -0.038 | 51.1 | -0.82 | 0.756 | 1.000 |
| rev_z1.5_d3_vol_baja | 233.0 | -0.164 | -0.068 | 51.1 | -0.83 | 0.788 | 1.000 |
| intra_caida0.75_ninguno | 1110.0 | -0.047 | -0.029 | 47.3 | -1.11 | 0.890 | 1.000 |
| rev_z2.0_d3_tendencia | 139.0 | -0.263 | -0.142 | 50.4 | -1.11 | 0.846 | 1.000 |
| rev_z1.5_d3_ninguno | 461.0 | -0.188 | -0.091 | 51.0 | -1.14 | 0.834 | 1.000 |
| rev_z2.0_d1_vol_baja | 123.0 | -0.169 | -0.140 | 54.5 | -1.20 | 0.894 | 1.000 |
| rev_z1.5_d1_ninguno | 541.0 | -0.113 | -0.081 | 50.3 | -1.34 | 0.910 | 1.000 |
| intra_caida0.75_vol_baja | 604.0 | -0.063 | -0.044 | 45.7 | -1.39 | 0.922 | 1.000 |
| intra_caida0.5_vol_baja | 1139.0 | -0.053 | -0.035 | 48.6 | -1.44 | 0.924 | 1.000 |
| rev_z1.5_d1_vol_baja | 268.0 | -0.144 | -0.113 | 48.5 | -1.53 | 0.924 | 1.000 |
| rev_z1.5_d1_tendencia | 311.0 | -0.166 | -0.126 | 52.1 | -1.58 | 0.940 | 1.000 |
| rev_z2.0_d1_ninguno | 248.0 | -0.164 | -0.132 | 52.4 | -1.62 | 0.952 | 1.000 |
| intra_caida0.5_ninguno | 2130.0 | -0.054 | -0.036 | 48.3 | -1.62 | 0.952 | 1.000 |
| rev_z2.0_d1_tendencia | 144.0 | -0.200 | -0.159 | 52.8 | -1.65 | 0.948 | 1.000 |
| rev_z2.0_d3_ninguno | 228.0 | -0.452 | -0.355 | 47.4 | -2.24 | 0.980 | 1.000 |

### Exceso medio por ETF en diseño (%)

```
activo                       DIA    GLD    IWM    QQQ    SPY    TLT    XLE    XLF    XLK    XLV
estrategia                                                                                     
intra_caida0.5_ninguno    -0.021 -0.021  0.007 -0.040 -0.029 -0.065  0.011 -0.025 -0.066 -0.031
intra_caida0.5_tendencia  -0.074 -0.018 -0.040 -0.092 -0.091 -0.111  0.029 -0.100 -0.122 -0.058
intra_caida0.5_vol_baja   -0.023  0.015 -0.037 -0.036 -0.014 -0.033  0.005 -0.088 -0.103 -0.058
intra_caida0.75_ninguno    0.072 -0.006  0.096 -0.065  0.015 -0.066  0.011  0.004 -0.059  0.038
intra_caida0.75_tendencia -0.022  0.022  0.047 -0.129 -0.073 -0.098  0.050 -0.135 -0.130 -0.012
intra_caida0.75_vol_baja   0.033  0.025 -0.015 -0.067 -0.008 -0.038  0.040 -0.116 -0.074 -0.028
rev_z1.5_d1_ninguno       -0.161 -0.130 -0.344  0.017 -0.147 -0.195 -0.212 -0.417  0.054 -0.242
rev_z1.5_d1_tendencia     -0.172 -0.151 -0.208  0.124 -0.114 -0.303  0.102 -0.319  0.192 -0.105
rev_z1.5_d1_vol_baja      -0.119 -0.052 -0.132  0.042  0.059 -0.242  0.156 -0.288  0.096 -0.066
rev_z1.5_d3_ninguno       -0.124 -0.332 -0.355  0.302 -0.150 -0.265 -0.299 -0.261  0.414 -0.110
rev_z1.5_d3_tendencia     -0.212 -0.749 -0.504  0.289  0.074 -0.319  0.212 -0.322  0.479 -0.253
rev_z1.5_d3_vol_baja      -0.144 -0.077 -0.249  0.155  0.091 -0.285  0.334 -0.344  0.242  0.027
rev_z2.0_d1_ninguno       -0.556 -0.192 -0.206 -0.255 -0.350 -0.323 -0.364 -0.833 -0.177 -0.411
rev_z2.0_d1_tendencia     -0.358 -0.239 -0.076 -0.122 -0.217 -0.405 -0.011 -0.354  0.101 -0.165
rev_z2.0_d1_vol_baja      -0.199 -0.078  0.302 -0.025  0.202 -0.326 -0.033 -0.278  0.079 -0.079
rev_z2.0_d3_ninguno       -0.541 -0.254 -0.297 -0.335 -0.150 -0.099 -0.916 -0.485 -0.188 -0.260
rev_z2.0_d3_tendencia     -0.423 -0.597 -0.437 -0.447  0.007 -0.118 -0.074 -0.221 -0.179 -0.234
rev_z2.0_d3_vol_baja      -0.334  0.025  0.576 -0.069  0.281 -0.226 -0.527 -0.187 -0.103  0.251
rsi2_10_d1_ninguno        -0.017 -0.086 -0.098  0.120  0.010  0.002 -0.051  0.003  0.073 -0.064
rsi2_10_d1_tendencia      -0.058 -0.146 -0.053  0.117  0.012  0.068 -0.113  0.080  0.107 -0.073
rsi2_10_d1_vol_baja        0.020 -0.039 -0.084 -0.006 -0.005  0.026 -0.084 -0.030 -0.092  0.012
rsi2_10_d3_ninguno        -0.027 -0.080 -0.089  0.156  0.019 -0.007 -0.153 -0.062  0.156 -0.075
rsi2_10_d3_tendencia      -0.091 -0.107 -0.114  0.093 -0.130  0.104 -0.167 -0.012  0.027 -0.185
rsi2_10_d3_vol_baja       -0.022 -0.166  0.016 -0.049 -0.063  0.012  0.050 -0.127 -0.141 -0.160
```
