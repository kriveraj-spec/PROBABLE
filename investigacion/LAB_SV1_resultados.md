# LAB-SV1 · Salirse sin miedo y volver a entrar (resultados)

Protocolo: [LAB_SV1.md](LAB_SV1.md). Generado por `herramientas/labsv1.py`.

Escogió la regla con 126,504 operaciones de 2016–2021 y la examinó en 62,920 de 2022–2024. Regla: sale con 1 señales o menos si va perdiendo, vuelve con 4 o más.

| 2022–2024, frente a | pb por operación | p |
|---|---:|---:|
| seguir el plan | -1.70 | 0.9985 |
| salir y volver a ciegas | +0.26 | 0.3458 |
| salir igual y no volver | -1.95 | 0.9972 |

Mitades frente al plan: -0.74 y -1.32 pb. Volvió a entrar en 22 % de las operaciones (0.25 vueltas por operación) y eso costó 1.54 pb por operación. **No pasa.**

## Las 8 reglas en 2016–2021

| regla | con vueltas | sin volver | vueltas |
|---|---:|---:|---:|
| sale con 1 señales o menos si va perdiendo, vuelve con 4 o más | -2.02 | -0.67 | 0.26 |
| sale con 1 señales o menos, vuelve con 4 o más | -2.49 | -0.52 | 0.35 |
| sale con 2 señales o menos si va perdiendo, vuelve con 4 o más | -2.90 | -0.18 | 0.50 |
| sale con 2 señales o menos, vuelve con 4 o más | -3.70 | +0.36 | 0.77 |
| sale con 1 señales o menos si va perdiendo, vuelve con 4 o más, también después de su freno | -6.08 | -0.67 | 0.90 |
| sale con 2 señales o menos si va perdiendo, vuelve con 4 o más, también después de su freno | -6.19 | -0.18 | 1.06 |
| sale con 1 señales o menos, vuelve con 4 o más, también después de su freno | -6.38 | -0.52 | 0.97 |
| sale con 2 señales o menos, vuelve con 4 o más, también después de su freno | -6.63 | +0.36 | 1.27 |

En pb por operación frente al plan, con costos. Los activos son los de hoy, los que sobrevivieron. Es simulación.
