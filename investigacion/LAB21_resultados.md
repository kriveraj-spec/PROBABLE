# LAB-21 · resultados

Generado por `herramientas/lab21.py` con el protocolo de la etiqueta `LAB-21`.

Meses: 659; caídas de más de 5 %: 66.

| modelo | Brier total | 1970–1994 | 1995–2009 | 2010–2024 |
|---|---:|---:|---:|---:|
| sim | 0.08573 | 0.07603 | 0.10053 | 0.08709 |
| log | 0.08677 | 0.07717 | 0.10214 | 0.08739 |
| promedio | 0.08613 | 0.07651 | 0.10111 | 0.08720 |
| ponderado | 0.08591 | 0.07632 | 0.10070 | 0.08709 |
| frecuencia | 0.09045 | 0.08009 | 0.10754 | 0.09063 |

- **H1, promedio frente a simulador:** diferencia 0.000405, IC 95 % -0.000279 a 0.001046, p = 0.8360 → **no pasa**.
- Peso final del simulador en la ponderación en línea (descriptivo): 1.00.
- Correlación entre los dos modelos: 0.92.

## Lectura (Claude)

- **No pasa.** El promedio es algo **peor** que el simulador solo (0,08613 frente a 0,08573), en los tres subperiodos.
- **Por qué:** los dos modelos están correlacionados en 0,92. Usan la misma información (la volatilidad del mes) y por eso se equivocan en los mismos meses. El promedio solo diluye al mejor.
- La ponderación en línea lo aprende sola: termina dándole un peso de 1,00 al simulador.
- **Decisión:** el simulador sigue como única P(caída) mensual. La logística queda como control de que el simulador no se degrade, no como señal adicional.
- **Lección:** combinar solo sirve si los modelos usan información distinta. La próxima mejora de riesgo necesita una fuente nueva (crédito, curva, opciones), no otro modelo sobre la misma volatilidad.
