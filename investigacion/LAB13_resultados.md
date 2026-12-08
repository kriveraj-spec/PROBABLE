# LAB-13 · resultados

Generado por `herramientas/lab13.py` con el protocolo de la etiqueta `LAB-13`.

## Diseño (1995–2009): 15 mejores de 198 por t

Mercado de EE. UU. en el diseño: 6.45 % anual, Sharpe 0.32.

| | neto anual % | costo anual % | Sharpe | corr. mercado | caída máx % | t | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|
| mom250_r20_vol_macro | 2.732 | 0.087 | 0.682 | -0.228 | -9.730 | 0.957 | 0.171 | 0.563 | 0.563 |
| mom250_r5_vol_macro | 2.480 | 0.165 | 0.626 | -0.234 | -9.039 | 0.809 | 0.208 | 0.629 | 0.629 |
| mom20_r5_vol_todos | 4.933 | 0.479 | 0.620 | -0.339 | -17.267 | 0.796 | 0.211 | 0.632 | 0.632 |
| ruptura55_r5_vol_todos | 5.000 | 0.320 | 0.622 | -0.305 | -20.009 | 0.795 | 0.204 | 0.632 | 0.632 |
| cruce10-50_r1_vol_todos | 5.090 | 0.324 | 0.623 | -0.328 | -18.184 | 0.790 | 0.210 | 0.633 | 0.633 |
| mom250_r1_vol_macro | 2.409 | 0.339 | 0.609 | -0.234 | -9.542 | 0.764 | 0.225 | 0.644 | 0.644 |
| cruce50-200_r5_vol_macro | 2.248 | 0.112 | 0.598 | -0.183 | -9.128 | 0.750 | 0.226 | 0.653 | 0.653 |
| cruce50-200_r1_vol_macro | 2.230 | 0.155 | 0.592 | -0.187 | -9.045 | 0.737 | 0.231 | 0.658 | 0.658 |
| mom120_r20_vol_todos | 4.766 | 0.099 | 0.579 | -0.254 | -19.975 | 0.714 | 0.232 | 0.668 | 0.668 |
| ruptura250_r20_vol_macro | 2.186 | 0.101 | 0.582 | -0.214 | -10.552 | 0.699 | 0.242 | 0.673 | 0.673 |
| ruptura250_r5_vol_macro | 2.191 | 0.178 | 0.578 | -0.218 | -9.055 | 0.685 | 0.243 | 0.681 | 0.681 |
| ruptura55_r5_vol_acciones | 7.209 | 0.257 | 0.571 | -0.316 | -29.545 | 0.679 | 0.242 | 0.682 | 0.682 |
| cruce10-50_r1_vol_acciones | 7.245 | 0.259 | 0.562 | -0.338 | -28.038 | 0.649 | 0.250 | 0.691 | 0.691 |
| mom20_r5_vol_acciones | 6.881 | 0.379 | 0.553 | -0.345 | -27.020 | 0.635 | 0.265 | 0.697 | 0.697 |
| mom120_r5_vol_todos | 4.554 | 0.193 | 0.553 | -0.280 | -16.560 | 0.629 | 0.256 | 0.700 | 0.700 |

Pasan el diseño (p ajustado < 0,05 y neto > 0): ninguna.

### Promedios por dimensión (descriptivo)

Por familia:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| cruce | 0.382 | 0.179 | 3.616 | 0.162 |
| mom | 0.320 | 0.006 | 3.136 | 0.435 |
| ruptura | 0.322 | 0.014 | 3.225 | 0.419 |

Por rebalanceo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| 1 | 0.290 | -0.076 | 2.962 | 0.603 |
| 5 | 0.370 | 0.143 | 3.624 | 0.304 |
| 20 | 0.352 | 0.099 | 3.288 | 0.161 |

Por ponderacion:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| igual | 0.275 | -0.113 | 3.238 | 0.343 |
| vol | 0.399 | 0.223 | 3.345 | 0.368 |

Por universo:

| | Sharpe | t | neto anual % | costo anual % |
|---|---|---|---|---|
| acciones | 0.366 | 0.136 | 4.797 | 0.275 |
| macro | 0.235 | -0.223 | 1.119 | 0.468 |
| todos | 0.411 | 0.253 | 3.958 | 0.325 |

La validación no se abre: ninguna regla pasó el diseño.

## Lectura (Claude)

- **Ninguna de las 198 reglas le gana al mercado a igual riesgo en 1995–2009.**
  - La mejor tiene t 0,96 y p ajustado 0,56.
  - Las reglas de tendencia tienen un Sharpe de 0,55–0,68 frente a 0,32 del mercado, pero con 15 años y 198 reglas esa diferencia no se distingue del azar.
- **El hallazgo útil es otro: la tendencia se mueve al revés del mercado.**
  - Su correlación con el mercado es de −0,2 a −0,35 en todas las mejores reglas, y su caída máxima es de −9 % a −20 %.
  - Como complemento del mercado, y no como reemplazo, podría subir el Sharpe del conjunto. Esa es una **hipótesis nueva**, que se pre-registraría aparte con `etiquetar`. No se concluye nada de ella aquí.
- **Patrones por dimensión (descriptivo, no contrastado):**
  - ponderar por volatilidad es mejor que ponderar igual (Sharpe medio 0,40 frente a 0,28);
  - rebalancear cada 5 o 20 días es mejor que a diario, por los costos;
  - el universo amplio es mejor que solo macro;
  - los cruces de medias son ligeramente mejores que el momentum y las rupturas.
- Coincide con LAB-8: la tendencia simple sola no basta para la meta de "ganar más que el mercado".
