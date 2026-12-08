# LAB-12 · resultados

Generado por `herramientas/lab12.py` con el protocolo de la etiqueta `LAB-12`.

## Réplica 2010–2024 (contraste único: GBM_h5; el resto es descriptivo)

| | días | neto anual % | bruto anual % | costo anual % | Sharpe | caída máx % | acierto % | AUC | acierto top 20 % | t (Sharpe > mercado) | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GBM_h5 | 3912.000 | 1.477 | 2.654 | 1.176 | 0.211 | -22.759 | 54.410 | 0.511 | 55.645 | -2.407 | 0.993 | 0.999 | 1.000 |
| AZAR_h5 | 3912.000 | -3.714 | -1.741 | 1.973 | -0.771 | -43.894 | 49.940 | 0.499 | 49.721 | — | — | — | — |
| GBM_h20 | 3912.000 | 1.542 | 1.790 | 0.248 | 0.206 | -22.172 | 57.971 | 0.514 | 60.316 | -2.912 | 0.999 | 1.000 | 1.000 |
| AZAR_h20 | 3912.000 | -0.532 | -0.018 | 0.514 | -0.107 | -19.959 | 50.154 | 0.502 | 50.212 | — | — | — | — |
| MERCADO_EEUU | 3774.000 | 13.418 | — | — | 0.758 | -34.370 | — | — | — | — | — | — | — |

GBM_h5 NO pasa (p bruto unilateral < 0,05 y neto > 0).

### Por bloque (descriptivo)

| | GBM_h5 neto anual % | GBM_h5 Sharpe | mercado anual % | mercado Sharpe |
|---|---|---|---|---|
| 2010 | 3.639 | 0.565 | 12.413 | 0.648 |
| 2013 | -2.297 | -0.345 | 14.640 | 1.125 |
| 2016 | 0.069 | 0.011 | 9.198 | 0.687 |
| 2019 | 4.366 | 0.673 | 24.930 | 1.095 |
| 2022 | 1.611 | 0.185 | 5.850 | 0.320 |

## Lectura (Claude)

- **La réplica falla con claridad.**
  - En 2010–2024, GBM a 5 días rinde 1,5 % anual neto con Sharpe 0,21, frente a 13,4 % y Sharpe 0,76 del mercado.
  - A igual riesgo, queda muy por debajo: t = −2,4.
  - El 7,6 % del diseño (1995–2009) no se repite.
- **La señal de dirección sigue ahí, pero no basta.**
  - Acierta el 54 % a 5 días y el 58 % a 20 días (60 % en su 20 % más confiado), aunque el AUC baja a 0,51.
  - Parte del acierto es solo que los activos subieron más veces de las que bajaron: el AZAR acierta un 50 % porque elige al azar también la dirección.
  - El margen sobre el azar alcanza para cubrir los costos, pero no para competir con un mercado que subió 13 % al año.
- **Los 20 días bajan los costos a 0,25 % anual,** pero el rendimiento bruto también cae, así que el resultado es igual.
- **Ningún bloque de 3 años le gana al mercado,** ni siquiera 2022–24, que fue malo para las acciones.
- **Conclusión:** la familia "leer gráficos de índices y carteras con modelos" queda cerrada para PROBABLE con datos públicos diarios. El modelo propio sirve como filtro de dirección (más o menos 54–58 % de acierto), pero no como fuente de ganancias por sí solo.
- **Purga y embargo:** se aplicaron igual que en LAB-11, con 10 días hábiles entre la última etiqueta usada y el inicio de cada bloque (`lab11.indices_entrenamiento`, con prueba en `tests/test_lab11.py::test_embargo`).

## Corrección posterior (8 dic 2026)

Según el [diagnóstico de decisiones](Diagnostico_decisiones.md), el acierto del 54 % a 5 días es igual al del control "siempre sube" en las mismas posiciones (53–56 % por bloque). No hay señal de dirección más allá de la deriva.
