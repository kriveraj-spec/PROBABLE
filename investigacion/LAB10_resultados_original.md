# LAB-10 · resultados de la primera corrida (con el hueco de datos de 2020-04; se conserva como registro)

Generado por `herramientas/lab10.py` con el protocolo de la etiqueta `LAB-10`.

## Diseño (1994-01 a 2009-12)

| | meses | neto anual % | Sharpe | caída máx % | peor mes % | t (Sharpe > acciones) | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|
| SOLO_ACCIONES | 192.000 | 5.191 | 0.326 | -54.201 | -17.206 | — | — | — | — |
| RP_IGUAL | 192.000 | 4.948 | 0.864 | -19.729 | -10.026 | 2.567 | 0.007 | 0.013 | 0.013 |
| RP_TENDENCIA | 192.000 | 4.782 | 1.092 | -6.476 | -4.560 | 2.572 | 0.009 | 0.013 | 0.013 |
| RP_VOLOBJ | 191.000 | 8.786 | 0.879 | -30.615 | -13.684 | 2.398 | 0.009 | 0.018 | 0.018 |

Pasan el diseño (p ajustado < 0,05, exceso neto > 0 y caída menor que solo acciones): RP_IGUAL, RP_TENDENCIA, RP_VOLOBJ.

### Primas por separado en el diseño (descriptivo)

| | anual % | Sharpe | peor mes % | caída máx % |
|---|---|---|---|---|
| ACCIONES | 5.191 | 0.326 | -17.206 | -54.201 |
| PLAZO | 2.710 | 0.351 | -7.244 | -15.077 |
| CARRY | 4.420 | 0.617 | -10.519 | -27.997 |
| VOLATILIDAD | 1.940 | 0.864 | -5.353 | -10.147 |

Correlaciones en el diseño:

| | ACCIONES | PLAZO | CARRY | VOLATILIDAD |
|---|---|---|---|---|
| ACCIONES | 1.000 | -0.124 | 0.256 | 0.524 |
| PLAZO | -0.124 | 1.000 | -0.061 | -0.082 |
| CARRY | 0.256 | -0.061 | 1.000 | 0.442 |
| VOLATILIDAD | 0.524 | -0.082 | 0.442 | 1.000 |

## Validación (2010-01 a 2024-12), umbral p < 0.0167

| | meses | neto anual % | Sharpe | caída máx % | peor mes % | t (Sharpe > acciones) | p bruto | p ajustado | p SPA | pasa |
|---|---|---|---|---|---|---|---|---|---|---|
| SOLO_ACCIONES | 180.000 | 13.026 | 0.861 | -25.252 | -13.403 | — | — | — | — | None |
| RP_IGUAL | 143.000 | 3.842 | 0.781 | -7.801 | -6.632 | -0.413 | 0.676 | 0.810 | 1.000 | no |
| RP_TENDENCIA | 143.000 | 1.750 | 0.458 | -8.217 | -4.858 | -1.913 | 0.966 | 0.993 | 1.000 | no |
| RP_VOLOBJ | 131.000 | 6.450 | 0.686 | -15.435 | -13.264 | -0.628 | 0.745 | 0.864 | 1.000 | no |
