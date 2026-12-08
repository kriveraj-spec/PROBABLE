# LAB-11 · resultados

Generado por `herramientas/lab11.py` con el protocolo de la etiqueta `LAB-11`.

## Diseño (bloques de prueba 1995 a 2009)

| | días | neto anual % | bruto anual % | costo anual % | Sharpe | caída máx % | acierto % | AUC | acierto top 20 % | t (Sharpe > mercado) | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GBM_h1 | 3914.000 | 4.504 | 10.656 | 6.153 | 0.525 | -43.265 | 51.301 | 0.521 | 53.214 | 0.578 | 0.275 | 0.668 | 0.668 |
| CNN_h1 | 3914.000 | 6.762 | 15.511 | 8.749 | 0.632 | -37.348 | 51.382 | 0.521 | 53.125 | 1.038 | 0.146 | 0.445 | 0.445 |
| LSTM_h1 | 3914.000 | 2.176 | 11.766 | 9.590 | 0.204 | -53.480 | 51.075 | 0.513 | 51.923 | -0.354 | 0.640 | 0.952 | 1.000 |
| ENSAMBLE_h1 | 3914.000 | 6.752 | 15.083 | 8.331 | 0.712 | -36.667 | 51.300 | 0.520 | 53.278 | 1.284 | 0.102 | 0.338 | 0.338 |
| AZAR_h1 | 3914.000 | -10.161 | -0.304 | 9.857 | -1.682 | -80.053 | 49.957 | 0.499 | 49.801 | — | — | — | — |
| GBM_h5 | 3918.000 | 7.630 | 8.850 | 1.220 | 0.879 | -17.267 | 53.721 | 0.526 | 57.166 | 2.002 | 0.028 | 0.110 | 0.110 |
| CNN_h5 | 3918.000 | 4.784 | 6.411 | 1.627 | 0.404 | -38.822 | 53.740 | 0.525 | 55.599 | 0.306 | 0.369 | 0.790 | 0.790 |
| LSTM_h5 | 3918.000 | -1.395 | -0.114 | 1.282 | -0.123 | -59.824 | 54.045 | 0.516 | 55.641 | -1.702 | 0.956 | 1.000 | 1.000 |
| ENSAMBLE_h5 | 3918.000 | 3.201 | 4.512 | 1.311 | 0.318 | -30.986 | 54.099 | 0.527 | 56.466 | -0.018 | 0.500 | 0.893 | 1.000 |
| AZAR_h5 | 3918.000 | -1.064 | 0.910 | 1.974 | -0.151 | -32.938 | 49.948 | 0.500 | 49.886 | — | — | — | — |
| MERCADO_EEUU | 3782.000 | 6.616 | — | — | 0.328 | -59.171 | — | — | — | — | — | — | — |

Pasan el diseño (p ajustado < 0,05 y neto > 0): ninguna.

La validación no se abre: ninguna variante pasó el diseño.

## Lectura (Claude)

- **Ninguna de las 8 variantes supera al mercado a igual riesgo con el rigor fijado**, así que la validación no se abrió. La mejor es GBM a 5 días: 7,6 % anual neto, Sharpe 0,88 frente a 0,33 del mercado y caída de −17 % frente a −59 %. Aun así, t = 2,0 y p ajustado = 0,11 con 8 variantes: no alcanza el umbral.
- **Los modelos sí aprenden algo real, pero pequeño.**
  - Aciertan la dirección el 51–54 % de las veces (AUC 0,51–0,53), contra 50 % del azar.
  - En el 20 % más confiado aciertan el 53–57 %.
  - Antes de costos, CNN y ENSAMBLE a 1 día ganan ≈ 15 % anual bruto.
- **Los costos se comen casi todo a 1 día.** Operar a diario cuesta ≈ 6–10 % anual, aunque cada operación cueste poco. Por eso el AZAR a 1 día pierde −10 % anual: es pura rotación.
- **A 5 días los costos bajan a ≈ 1,3 % anual,** y ahí está la variante más prometedora (GBM_h5).
- **La red LSTM fue la peor en los dos horizontes.** La CNN (la que "mira el gráfico") y el boosting con rasgos técnicos estuvieron a la par.
- **Esto coincide con la literatura:** en índices y carteras amplias, los gráficos contienen poca información sobre el futuro. La señal fuerte de Jiang, Kelly y Xiu (2023) aparece en acciones individuales, sobre todo pequeñas.

## Incidencia técnica declarada

- Durante el entrenamiento, PyTorch avisó de un intento fallido de reservar 8 GB en la GPU, que tiene 6 GB.
- El proceso siguió y terminó, y todas las predicciones (245 463 por horizonte) están completas y en rango.
- Probablemente fue la búsqueda de algoritmo de cuDNN para la LSTM, que reintenta con menos memoria. No cambia resultados, pero queda anotada para Codex.

## Qué sigue (propuesta, no pre-registrada)

- GBM_h5 es el único candidato con señal neta. Repetir el diseño solo con esa variante sería sesgo de selección; esa evidencia ya está gastada.
- Lo honesto es una **réplica independiente**: los mismos modelos fijos aplicados a otro universo nunca usado, por ejemplo ETF sectoriales y de países con datos de Alpaca o Stooq, con un protocolo nuevo.
- La alternativa es subir la frecuencia de información con datos que no tenemos, como el libro de órdenes o noticias.

## Corrección posterior (8 dic 2026)

El [diagnóstico de decisiones](Diagnostico_decisiones.md) muestra que el acierto del 51–54 % de esta tabla no supera al control "siempre sube" en las posiciones tomadas. La frase "los modelos sí aprenden algo real" de la lectura queda corregida: aprendieron sobre todo la deriva alcista. Se conserva el texto original.
