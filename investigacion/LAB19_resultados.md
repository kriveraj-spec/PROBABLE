# LAB-19 · resultados

Generado por `herramientas/lab19.py` con el protocolo de la etiqueta `LAB-19`.

## Diseño (2008–2015)

| | Sharpe | a igual riesgo anual % | caída máx % | t | p bruto | p ajustado |
|---|---|---|---|---|---|---|
| CURVA | 0.539 | 9.024 | -35.281 | 0.325 | 0.337 | 0.671 |
| REBOTE | 0.426 | 7.137 | -47.317 | -1.093 | 0.864 | 1.000 |
| GRADUAL | 0.420 | 7.023 | -30.709 | -0.272 | 0.571 | 0.938 |
| MERCADO | 0.477 | 7.981 | -46.286 | — | — | — |

Pasan el diseño: ninguna.

La validación no se abre: ninguna variante pasó el diseño.
## Lectura (Claude)

- **Ninguna variante pasa.**
  - Salir del mercado con la curva invertida (`CURVA`) da casi lo mismo que el mercado a igual riesgo (t 0,33), aunque reduce la caída máxima a −35 % frente a −46 %.
  - Apostar al rebote tras el pánico (`REBOTE`) pierde (t −1,1).
- La estructura del VIX es otra forma de medir el riesgo: ayuda a evitar parte de las caídas, pero no gana más a igual riesgo. Coincide con L12 y L13.
- **Para el agente:** la estructura del VIX no se usa para decidir. Puede aparecer como contexto en el informe diario. Familia cerrada a horizonte diario con este periodo. Se agrega la regla L14.
