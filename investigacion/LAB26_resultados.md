# LAB-26 · resultados

Generado por `herramientas/lab26.py` con el protocolo de la etiqueta `LAB-26`.

| activo | periodo | días | acierto del signo | corr(r1, r2) | bruto (pb/día) | neto (pb/día) |
|---|---|---:|---:|---:|---:|---:|
| SPY | 2016–2021 | 1510 | 47.0 % | +0.086 | -0.49 | -2.84 |
| SPY | 2022–2024 | 753 | 50.0 % | -0.041 | -0.07 | -2.43 |
| QQQ | 2016–2021 | 1510 | 51.0 % | +0.134 | +0.80 | -1.75 |
| QQQ | 2022–2024 | 753 | 48.8 % | -0.017 | -1.46 | -4.02 |
| IWM | 2016–2021 | 1499 | 48.1 % | +0.060 | -0.74 | -3.36 |
| IWM | 2022–2024 | 749 | 49.8 % | -0.079 | -1.69 | -4.32 |
| DIA | 2016–2021 | 1493 | 45.3 % | +0.100 | -1.40 | -3.97 |
| DIA | 2022–2024 | 745 | 50.3 % | -0.059 | -0.86 | -3.45 |

- **H1 (SPY 2022–2024, neto):** media -2.43 pb/día, IC 95 % -4.35 a +0.10, p = 0.9673 → **no pasa**.
- **Adopción:** no.

## Lectura

- **Resultado:** no hay impulso intradía aprovechable. En 2022–2024 el signo acierta exactamente 50 % y la correlación incluso se invierte.
- **La correlación positiva de 2016–2021:** viene de unos pocos días extremos, como marzo de 2020. El signo acierta menos de la mitad, así que como regla diaria tampoco servía.
- **Por qué tiene sentido:** es coherente con que el efecto publicado en 2018 se debilitó al conocerse.
- **Costos:** tras pagar 2,4 pb por día, la regla pierde en los 4 índices.
- **Qué hace el agente:** no usa la señal. A corto plazo, la dirección sigue sin ventaja comprobada.
