# LAB-15 · resultados (lote automático «reversion»)

Generado por `herramientas/lote.py` con el protocolo de la etiqueta `LAB-15`.

## Diseño (1995–2009): 15 mejores de 108 por t

| | neto anual % | costo anual % | Sharpe | corr. mercado | caída máx % | t | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|
| revx5_r5_igual_todos | 2.174 | 1.015 | 0.408 | 0.163 | -10.137 | 0.303 | 0.367 | 0.953 | 0.927 |
| revx5_r5_igual_acciones | 1.784 | 0.888 | 0.387 | 0.109 | -11.041 | 0.231 | 0.409 | 0.962 | 0.938 |
| revx1_r5_vol_acciones | 1.155 | 0.932 | 0.312 | -0.047 | -5.878 | -0.007 | 0.522 | 0.984 | 1.000 |
| revx1_r5_igual_acciones | 1.389 | 0.922 | 0.295 | 0.022 | -8.567 | -0.052 | 0.526 | 0.987 | 1.000 |
| revx5_r1_vol_acciones | 1.007 | 1.904 | 0.279 | 0.102 | -18.043 | -0.092 | 0.533 | 0.988 | 1.000 |
| revx5_r5_vol_acciones | 0.852 | 0.897 | 0.245 | 0.058 | -10.737 | -0.208 | 0.588 | 0.993 | 1.000 |
| revx1_r5_igual_todos | 1.233 | 1.034 | 0.223 | 0.081 | -11.015 | -0.250 | 0.599 | 0.994 | 1.000 |
| revx5_r20_vol_macro | 0.603 | 0.423 | 0.219 | 0.040 | -8.531 | -0.304 | 0.593 | 0.995 | 1.000 |
| revx20_r20_vol_macro | 0.591 | 0.440 | 0.220 | 0.108 | -8.958 | -0.319 | 0.619 | 0.996 | 1.000 |
| revx5_r1_igual_acciones | 0.853 | 1.859 | 0.180 | 0.172 | -17.567 | -0.396 | 0.657 | 0.997 | 1.000 |
| rev5_r5_igual_acciones | 2.272 | 0.886 | 0.173 | 0.179 | -28.412 | -0.463 | 0.677 | 0.998 | 1.000 |
| revx5_r5_vol_todos | 0.541 | 1.167 | 0.163 | 0.149 | -9.103 | -0.483 | 0.683 | 0.998 | 1.000 |
| rev5_r5_igual_todos | 1.768 | 0.985 | 0.158 | 0.183 | -25.808 | -0.508 | 0.695 | 0.998 | 1.000 |
| revx20_r20_igual_macro | 0.923 | 0.431 | 0.168 | 0.121 | -20.248 | -0.509 | 0.694 | 0.998 | 1.000 |
| revx5_r20_igual_macro | 0.747 | 0.396 | 0.139 | 0.052 | -16.518 | -0.596 | 0.713 | 0.999 | 1.000 |

Pasan el diseño: ninguna.

### Promedios por dimensión (descriptivo)

Por familia:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| rev | -0.480 | -2.689 | -3.787 | 1.444 |
| revx | -0.271 | -1.890 | -1.076 | 1.595 |

Por rebalanceo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| 1 | -0.738 | -3.420 | -4.699 | 3.285 |
| 5 | -0.164 | -1.601 | -1.005 | 0.978 |
| 20 | -0.227 | -1.847 | -1.590 | 0.295 |

Por ponderacion:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| igual | -0.267 | -1.953 | -2.245 | 1.477 |
| vol | -0.485 | -2.625 | -2.618 | 1.561 |

Por universo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| acciones | -0.224 | -1.797 | -2.413 | 1.140 |
| macro | -0.559 | -2.838 | -2.358 | 2.057 |
| todos | -0.345 | -2.233 | -2.523 | 1.360 |

La validación no se abre: ninguna regla pasó el diseño.

## Lectura (Claude)

- **Ninguna de las 108 reglas pasa.** La mejor tiene t 0,30 y p ajustado 0,95. La reversión diaria pierde frente al mercado a igual riesgo: en promedio t −2,7 la de cada activo y t −1,9 la relativa entre activos.
- **Los costos la matan:** operar a diario cuesta 3,3 % al año y deja un neto medio de −4,7 %. Ni rebalanceando cada 5 días hay ventaja bruta suficiente.
- Es la conclusión opuesta a la de la tendencia (LAB-13), y es coherente con ella: en estos 65 mercados, a semanas y meses domina la persistencia, no la reversión. Esto confirma la regla L5 (operar a diario se come la ventaja) y cierra la familia de reversión diaria.
- Fue el primer lote del laboratorio automático. Corrió de punta a punta (pre-registro, diseño, cerebro, decisiones) sin pasos a mano.
