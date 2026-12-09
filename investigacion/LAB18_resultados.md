# LAB-18 · resultados

Generado por `herramientas/lab18.py` con el protocolo de la etiqueta `LAB-18`.

## Diseño (1991–2009)

| | Sharpe | a igual riesgo anual % | caída máx % | t | p bruto | p ajustado |
|---|---|---|---|---|---|---|
| TAMANO | 0.486 | 7.374 | -50.268 | 0.670 | 0.260 | 0.402 |
| TENDENCIA | 0.521 | 7.908 | -48.010 | 1.159 | 0.118 | 0.207 |
| AGENTE | 0.543 | 8.249 | -51.870 | 1.123 | 0.129 | 0.217 |
| MERCADO | 0.425 | 6.459 | -54.116 | — | — | — |

Pasan el diseño: ninguna.

La validación no se abre: ninguna variante pasó el diseño.
## Lectura (Claude)

- **Ninguna variante pasa.** Las tres mejoran el Sharpe del mercado: 0,49, 0,52 y 0,54, frente a 0,43. Pero en 19 años la mejora no se distingue del azar (mejor t 1,16, p ajustado 0,21).
- **Las caídas máximas medidas a igual riesgo** son parecidas a las del mercado (−48 a −52 %). Escalar al mismo riesgo vuelve a apalancar la cuenta.
- **Decisión para el agente en vivo:** la cuenta del agente usa `TAMANO`, que demostró controlar pérdidas (PR #54), y no una combinación sin evidencia. La combinación `AGENTE` queda anotada como candidata. Si la vigilancia de la tendencia (LAB-14) madura, se volverá a proponer con datos nuevos, no con estos.
- Se agrega la regla L13.
