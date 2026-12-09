# LAB-17 · resultados

Generado por `herramientas/lab17.py` con el protocolo de la etiqueta `LAB-17`.

## Diseño (1937–1975)

| | Sharpe | a igual riesgo anual % | caída máx % | t | p bruto | p ajustado |
|---|---|---|---|---|---|---|
| VAR | 0.343 | 5.551 | -67.630 | -1.228 | 0.884 | 0.944 |
| VOL | 0.392 | 6.345 | -63.722 | -0.935 | 0.816 | 0.895 |
| TERCIL | 0.463 | 7.481 | -54.013 | 0.041 | 0.487 | 0.600 |
| MERCADO | 0.460 | 7.440 | -55.374 | — | — | — |

Pasan el diseño: ninguna.

La validación no se abre: ninguna variante pasó el diseño.
## Lectura (Claude)

- **Ninguna variante pasa.** La gestión por varianza (`VAR`, la de Moreira y Muir) rinde **menos** que el mercado a igual riesgo (t −1,2), y por volatilidad (`VOL`) también (t −0,9). La de terciles empata (t 0,04).
- **Por qué, aunque la volatilidad sí anticipa el riesgo:** reducir la exposición tras un mes agitado también recorta las fuertes subidas que suelen seguir a las caídas. Lo que se gana en riesgo se pierde en rendimiento, y a igual riesgo no queda ventaja. Coincide con la crítica de Cederburg, O'Doherty, Wang y Yan (2020), que no encuentran ventaja fuera de muestra con implementaciones en tiempo real.
- **Para el cerebro:** el riesgo se dimensiona con el simulador para **controlar las pérdidas** (decisión de tamaño), no para **ganar más**. Se agrega la regla L12.
