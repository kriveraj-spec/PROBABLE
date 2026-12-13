# LAB-49 · resultados

Generado por `herramientas/lab49.py` con el protocolo de `investigacion/LAB49.md` (fusionado antes de la corrida).
136364 decisiones (16 activos × 5 franjas, 2016–2024). Todas las medidas en decisiones de 2022–2024.

## Corrida principal (arranca en 2018 sin saber nada, aprende cada día)

| modo | apuestas | acierto | neto (pb) | sobre la deriva (pb) | p (sobre la deriva) |
|---|---:|---:|---:|---:|---:|
| forzado logístico | 46520 | 51.42 % | -4.00 | -1.11 | 0.8802 |
| forzado expertos (Hedge) | 46520 | 51.86 % | -2.89 | +0.00 | 1.0000 |
| con abstención (logístico, margen 0,02) | 28820 | 51.63 % | -4.00 | +0.09 | 0.4603 |
| moneda | 46520 | 49.50 % | -3.57 | -0.68 | 0.7703 |
| siempre sube | 46520 | 51.86 % | -2.89 | +0.00 | 1.0000 |

Holm sobre los dos modos forzados: forzado logístico: no pasa; forzado expertos (Hedge): no pasa.

### Forzado logístico por franja de confianza

| confianza | decisiones | acierto | neto (pb) | sobre la deriva (pb) |
|---|---:|---:|---:|---:|
| < 52 % | 17700 | 51.07 % | -4.01 | -3.07 |
| 52–55 % | 21649 | 52.36 % | -3.29 | -0.25 |
| 55–60 % | 6861 | 49.22 % | -6.38 | +0.62 |
| ≥ 60 % | 310 | 53.87 % | -0.17 | +11.72 |

## 5000 simulaciones (arranque 2018–2021 al azar, ritmo al azar, 8 de 16 activos al azar)

Mediana (5 % a 95 %) de cada simulación:

| modo | acierto | neto (pb) | sobre la deriva (pb) |
|---|---:|---:|---:|
| forzado logístico | 51.05 % (49.76 % a 52.16 %) | -3.91 (-5.00 a -2.92) | -0.99 (-2.05 a -0.18) |
| forzado expertos | 51.46 % (50.51 % a 52.34 %) | -3.22 (-4.35 a -2.41) | -0.21 (-1.37 a +0.21) |
| con abstención | 51.38 % (49.82 % a 52.90 %) | -3.87 (-5.17 a -2.60) | -0.57 (-2.17 a +0.42) |
| moneda | 49.38 % (48.81 % a 49.96 %) | -4.10 (-5.06 a -3.23) | -1.20 (-2.14 a -0.40) |

Simulaciones en que el forzado logístico supera a la deriva: 1.5 %; el de expertos: 9.6 %; la moneda: 0.7 %.
Por ritmo de aprendizaje (mediana sobre la deriva, logístico): 0.003: -0.60 pb; 0.01: -0.92 pb; 0.03: -1.00 pb; 0.1: -1.63 pb.
