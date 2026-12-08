# LAB-9 · resultados

Generado por `herramientas/lab9.py` con el protocolo de la etiqueta `LAB-9`.

## Diseño (1990-01 a 2009-12, pronósticos fuera de muestra)

| | meses | neto anual % | costo anual % | Sharpe | caída máx % | alfa anual % | beta pasiva | corr TSMOM_COMB | t | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RIDGE | 240.000 | 2.660 | 0.480 | 0.558 | -11.895 | 2.522 | 0.060 | 0.709 | 2.344 | 0.011 | 0.027 | 0.027 |
| GBM | 240.000 | 0.854 | 0.790 | 0.200 | -15.765 | 0.139 | 0.312 | 0.215 | 0.879 | 0.187 | 0.352 | 0.352 |
| BOSQUE | 240.000 | 3.436 | 0.692 | 0.742 | -7.367 | 2.930 | 0.221 | 0.713 | 3.416 | 0.000 | 0.001 | 0.001 |
| ENSAMBLE | 240.000 | 2.977 | 0.703 | 0.661 | -9.945 | 2.564 | 0.180 | 0.625 | 2.893 | 0.002 | 0.009 | 0.009 |

Pasan el diseño (p ajustado < 0,05): RIDGE, BOSQUE, ENSAMBLE.

### Pesos del ridge entrenado hasta 2009 (descriptivo)

| | peso estandarizado |
|---|---|
| mom_1 | 0.073 |
| mom_3 | 0.078 |
| mom_6 | -0.102 |
| mom_12 | 0.128 |
| mom_36 | -0.003 |
| vol | 0.055 |
| TERM | 0.042 |
| CREDIT | -0.029 |
| es_acciones | -0.003 |
| es_divisas | -0.016 |
| es_bonos | 0.033 |
| es_materias | -0.010 |

## Validación (2010-01 a 2024-12), umbral p < 0.0167

| | meses | neto anual % | costo anual % | Sharpe | caída máx % | alfa anual % | beta pasiva | corr TSMOM_COMB | t | p bruto | p ajustado | p SPA | pasa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RIDGE | 180.000 | -1.656 | 0.620 | -0.324 | -29.226 | -1.652 | 0.019 | 0.730 | -1.400 | 0.918 | 0.969 | 1.000 | no |
| BOSQUE | 180.000 | -0.678 | 0.640 | -0.141 | -24.178 | -0.621 | 0.293 | 0.399 | -0.538 | 0.682 | 0.846 | 1.000 | no |
| ENSAMBLE | 180.000 | -0.355 | 0.684 | -0.075 | -24.233 | -0.311 | 0.226 | 0.311 | -0.282 | 0.589 | 0.770 | 1.000 | no |

## Lectura (Claude)

- **El patrón es el mismo de LAB-8.**
  - En 1990–2009, con pronósticos realmente fuera de muestra, pasan el ridge (t = 2,3), el bosque (t = 3,4) y el ensamble (t = 2,9).
  - En 2010–2024 los tres pierden dinero neto: entre −0,4 % y −1,7 % al año.
- **El aprendizaje automático redescubrió la tendencia.** Su correlación con la regla TSMOM_COMB es de 0,6 a 0,7, y el ridge pondera sobre todo el momentum a 1, 3 y 12 meses. No encontró nada nuevo que sobreviviera después de 2010.
- **El boosting fue el peor** (t = 0,9 en diseño). Con ≈ 5.000 observaciones mensuales muy ruidosas, un modelo más flexible sobreajusta aunque esté regularizado. Gu, Kelly y Xiu (2020) usan miles de acciones; con 16 mercados la muestra es pequeña para árboles profundos.
- **Ningún hiperparámetro se ajustó** y ningún resultado de validación se usó para elegir. El fracaso no se debe a una mala elección posterior.

## Consecuencia

Con información de precio, tasas y crédito, a frecuencia mensual y en mercados líquidos, ni las reglas clásicas ni el aprendizaje automático encuentran ventaja después de 2010. Ver la propuesta de siguiente paso en `coordinacion/Criterio_operar.md`.
