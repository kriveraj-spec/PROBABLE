# LAB-16 · resultados (lote automático «riesgo_bajo»)

Generado por `herramientas/lote.py` con el protocolo de la etiqueta `LAB-16`.

## Diseño (1995–2009): 15 mejores de 64 por t

| | neto anual % | costo anual % | Sharpe | corr. mercado | caída máx % | t | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|
| bajavol250_r20_vol_acciones | 5.635 | 0.037 | 0.416 | 0.918 | -49.110 | 0.893 | 0.186 | 0.599 | 0.599 |
| bajavol250_r20_igual_acciones | 5.690 | 0.026 | 0.409 | 0.923 | -49.946 | 0.841 | 0.203 | 0.619 | 0.619 |
| bajavol250_r5_igual_acciones | 5.452 | 0.045 | 0.394 | 0.924 | -49.852 | 0.718 | 0.240 | 0.676 | 0.676 |
| bajavol250_r5_vol_acciones | 5.280 | 0.064 | 0.392 | 0.919 | -49.293 | 0.689 | 0.247 | 0.688 | 0.688 |
| bajavol60_r20_vol_acciones | 5.196 | 0.070 | 0.388 | 0.908 | -49.156 | 0.608 | 0.271 | 0.722 | 0.722 |
| bajabeta250_r20_vol_acciones | 4.877 | 0.036 | 0.403 | 0.836 | -48.494 | 0.577 | 0.281 | 0.734 | 0.734 |
| bajabeta250_r20_igual_acciones | 5.093 | 0.020 | 0.408 | 0.812 | -49.225 | 0.575 | 0.281 | 0.734 | 0.734 |
| bajabeta250_r5_igual_acciones | 5.061 | 0.038 | 0.408 | 0.808 | -50.093 | 0.567 | 0.283 | 0.737 | 0.737 |
| bajavol60_r20_igual_acciones | 5.187 | 0.065 | 0.379 | 0.911 | -49.752 | 0.536 | 0.298 | 0.748 | 0.748 |
| bajabeta250_r5_vol_acciones | 4.591 | 0.065 | 0.382 | 0.833 | -49.612 | 0.434 | 0.330 | 0.788 | 0.788 |
| bajavol250_r20_vol_todos | 1.980 | 0.036 | 0.396 | 0.679 | -22.062 | 0.408 | 0.326 | 0.801 | 0.801 |
| bajavol250_r20_igual_todos | 2.842 | 0.017 | 0.364 | 0.802 | -32.558 | 0.310 | 0.369 | 0.845 | 0.845 |
| bajabeta60_r5_igual_acciones | 4.471 | 0.132 | 0.361 | 0.814 | -49.595 | 0.284 | 0.384 | 0.851 | 0.851 |
| bajavol250_r5_vol_todos | 1.786 | 0.060 | 0.364 | 0.676 | -23.044 | 0.244 | 0.394 | 0.863 | 0.863 |
| bajabeta60_r5_vol_acciones | 4.247 | 0.149 | 0.352 | 0.840 | -48.345 | 0.242 | 0.389 | 0.863 | 0.863 |

Pasan el diseño: ninguna.

### Promedios por dimensión (descriptivo)

Por familia:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| bajabeta | 0.298 | -0.005 | 2.981 | 0.064 |
| bajabetax | -0.342 | -1.658 | -2.682 | 0.068 |
| bajavol | 0.347 | 0.274 | 3.548 | 0.062 |
| bajavolx | -0.274 | -1.560 | -1.812 | 0.066 |

Por rebalanceo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| 5 | -0.006 | -0.800 | 0.411 | 0.084 |
| 20 | 0.020 | -0.675 | 0.607 | 0.046 |

Por ponderacion:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| igual | -0.027 | -0.778 | 0.068 | 0.057 |
| vol | 0.040 | -0.696 | 0.950 | 0.073 |

Por universo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| acciones | 0.072 | -0.520 | 1.600 | 0.071 |
| todos | -0.058 | -0.955 | -0.583 | 0.059 |

La validación no se abre: ninguna regla pasó el diseño.

## Lectura (Claude)

- **Ninguna de las 64 reglas pasa.** La mejor tiene t 0,89 y p ajustado 0,60.
- **Comprar las industrias tranquilas** (`bajavol250`) tuvo un Sharpe de 0,41, frente a 0,32 del mercado, con correlación 0,92 con él. Es casi el mismo mercado con un poco menos de riesgo, y la diferencia no se distingue del azar en 15 años.
- **Las versiones largo-corto pierden** (`bajabetax`, t −1,7). Vender las industrias de beta alta en 1995–2009 incluyó vender tecnología en la burbuja y en la recuperación de 2003.
- **Conclusión:** entre industrias y mercados, el bajo riesgo no gana con claridad a igual riesgo. Es coherente con la literatura: la anomalía es mucho más fuerte entre acciones individuales, que PROBABLE no tiene con datos gratuitos y limpios. Familia cerrada a este nivel de agregación.
