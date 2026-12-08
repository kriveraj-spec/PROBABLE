# LAB-8 · resultados

Generado por `herramientas/lab8.py` con el protocolo de la etiqueta `LAB-8`.

## Diseño (1975-01 a 2009-12)

| | meses | neto anual % | costo anual % | Sharpe | caída máx % | alfa anual % | beta pasiva | t | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TSMOM_1 | 420.000 | 3.056 | 1.211 | 0.620 | -10.608 | 3.150 | -0.081 | 3.777 | 0.000 | 0.001 | 0.001 |
| TSMOM_3 | 420.000 | 3.483 | 0.661 | 0.672 | -15.381 | 3.658 | -0.150 | 3.891 | 0.000 | 0.000 | 0.000 |
| TSMOM_6 | 420.000 | 3.505 | 0.425 | 0.671 | -13.352 | 3.634 | -0.112 | 3.981 | 0.000 | 0.000 | 0.000 |
| TSMOM_12 | 420.000 | 3.835 | 0.281 | 0.734 | -11.750 | 3.963 | -0.111 | 4.362 | 0.000 | 0.000 | 0.000 |
| TSMOM_COMB | 420.000 | 3.559 | 0.556 | 0.835 | -7.740 | 3.691 | -0.113 | 5.036 | 0.000 | 0.000 | 0.000 |
| TSMOM_12_IGUAL | 420.000 | 3.331 | 0.233 | 0.534 | -25.254 | 3.490 | -0.137 | 2.958 | 0.001 | 0.005 | 0.005 |

Pasan el diseño (p ajustado < 0,05): TSMOM_1, TSMOM_3, TSMOM_6, TSMOM_12, TSMOM_COMB, TSMOM_12_IGUAL.

### Descriptivo del diseño: rendimiento neto anual % por clase de activo (TSMOM_12)

| | meses | neto anual % | Sharpe |
|---|---|---|---|
| acciones | 420.000 | 2.710 | 0.278 |
| divisas | 420.000 | 3.607 | 0.538 |
| petróleo | 263.000 | 0.916 | 0.081 |
| bonos | 420.000 | 3.749 | 0.466 |

## Validación (2010-01 a 2024-12), umbral p < 0.0083

| | meses | neto anual % | costo anual % | Sharpe | caída máx % | alfa anual % | beta pasiva | t | p bruto | p ajustado | p SPA | pasa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TSMOM_1 | 180.000 | -2.174 | 1.223 | -0.417 | -29.279 | -2.198 | -0.123 | -1.669 | 0.950 | 0.999 | 1.000 | no |
| TSMOM_3 | 180.000 | -1.163 | 0.655 | -0.224 | -25.495 | -1.207 | -0.229 | -0.972 | 0.827 | 0.988 | 1.000 | no |
| TSMOM_6 | 180.000 | 0.015 | 0.472 | 0.003 | -12.593 | -0.027 | -0.216 | 0.013 | 0.487 | 0.830 | 0.830 | no |
| TSMOM_12 | 180.000 | -0.879 | 0.364 | -0.167 | -18.043 | -0.921 | -0.217 | -0.730 | 0.759 | 0.973 | 1.000 | no |
| TSMOM_COMB | 180.000 | -0.965 | 0.594 | -0.232 | -17.119 | -1.003 | -0.197 | -1.038 | 0.846 | 0.991 | 1.000 | no |
| TSMOM_12_IGUAL | 180.000 | -1.365 | 0.342 | -0.189 | -25.601 | -1.411 | -0.237 | -0.810 | 0.790 | 0.978 | 1.000 | no |

## Lectura (Claude)

- **Réplica exitosa y fracaso fuera de muestra.**
  - En 1975–2009 las 6 variantes pasan con holgura: t de 3,0 a 5,0, Sharpe neto de 0,53 a 0,84 y alfa de ≈ 3,5 % anual frente a estar siempre comprado.
  - El laboratorio reproduce fielmente el hallazgo publicado.
- **En 2010–2024 no queda nada.** El mejor resultado es TSMOM_6, con 0,0 % anual neto; las otras cinco pierden entre 0,9 % y 2,2 % al año. Es el decaimiento posterior a la publicación que reporta la literatura reciente (p. ej., Huang et al. 2020).
  - Mercados más eficientes.
  - Más dinero siguiendo la misma señal.
  - Menos tendencias largas entre 2010 y 2021, con bancos centrales activos.
- **La señal es más fuerte en divisas y bonos** que en acciones o petróleo durante el diseño.
- **No es un error del laboratorio:** la misma tubería reproduce t = 5 en la muestra original.

## Consecuencia

- La familia de tendencia multiactivo queda cerrada para operar.
- La lección para el cerebro es dura e importante: **una anomalía publicada no es una ventaja disponible**. Igual que con el cambio de mes, lo que funcionó antes de ser conocido dejó de funcionar después.
