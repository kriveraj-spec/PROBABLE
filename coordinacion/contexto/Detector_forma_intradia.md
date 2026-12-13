# Detector previo de errores por forma de las velas · experimento de desarrollo

Se fija el diseño antes de calcular el resultado. Se estudia por separado cada activo con barras SIP desde 2016 hasta el cierre de 2021. Cada instante de decisión sigue a dos velas regulares consecutivas y cerradas. Se simula la entrada en la apertura 15 minutos después de la decisión y se liquida en la apertura exacta a 15, 30, 60 o 120 minutos de la entrada, siempre dentro de la misma sesión. Para cada plazo se simulan largo y corto con los costos del PR 84. Los escenarios comparten barras y muchos horizontes se superponen.

Objetivo binario: pérdida o empate neto tras costos. Por cada año de 2018 a 2021 y horizonte, se entrena una regresión logística (estandarización previa, C=1) con resultados vencidos antes de comenzar ese año. Referencia simple: sentido, minutos desde la apertura y amplitud relativa de las dos velas. El detector añade impulso relativo al rango, cambio entre el avance de la primera y la segunda vela, y distancia del cierre al promedio de precios típicos ponderado por volumen de las dos velas, todos orientados al lado de la operación. Se registran ambos puntajes de Brier (menor es mejor) y el número de ventanas. No se optimiza el umbral.

Aplicación principal: las señales originales del selector de dos horas, sin cambiar su dirección, horario ni ejecución. Una probabilidad prevista de pérdida igual o mayor a 50 % deja la propuesta en sombra. Evaluar contra aceptar todas, el filtro simple, efectivo y 100.000 selecciones aleatorias de igual frecuencia por año y sentido entre esas señales. Contar pérdidas detectadas, ganancias omitidas, cobertura y resultado por turno. Una señal sin rasgos válidos queda en sombra y se cuenta por separado. Las operaciones de 15, 30 y 60 minutos son diagnósticas; no se selecciona el mejor plazo después de observarlo.

## Resultados de desarrollo en SPY

231.542 combinaciones de instante, sentido y plazo en 2016–2021. Las 77.174 anteriores a 2018 sirvieron para la primera calibración. En 2018–2021 hubo 154.368 escenarios evaluados en su año posterior al ajuste. Corresponden a 22.068 instantes de decisión distintos: los dos sentidos y varios plazos comparten información. Se ajustaron ambos modelos por año y plazo. Para la evaluación oficial de dos horas se conservó el selector de entrada del PR 84 y sus 86 propuestas.

| Plazo | Escenarios evaluados | Error Brier simple | Error Brier con forma |
|---|---:|---:|---:|
| 15 minutos | 44.136 | 0,122674 | 0,122707 |
| 30 minutos | 42.120 | 0,161136 | 0,161151 |
| 60 minutos | 38.088 | 0,192348 | 0,192340 |
| 120 minutos | 30.024 | 0,214418 | 0,214366 |

Con las 86 propuestas de SPY, los dos modelos aceptaron exactamente las mismas 28 con el umbral fijado. De las 58 descartadas, 39 habrían perdido y 19 habrían ganado. De las aceptadas, 15 ganaron y 13 perdieron. El error Brier en estas 86 señales fue 0,25568 con forma y 0,25635 con el filtro simple (0,25 si se asigna 50 % a todas). Hubo rasgos disponibles en las 86.

El retorno medio neto por turno elegible fue −0,692 pb con todas las señales y −0,255 pb con cualquiera de los filtros. El efectivo obtuvo 0. Las 100.000 selecciones aleatorias con igual frecuencia por año y sentido devolvieron −0,262 pb por turno de media; el 48,45 % igualó o superó al filtro. Los controles son remuestreos de las mismas propuestas. La pequeña mejora probabilística a dos horas no cambió decisiones ni justificó promover el detector a alertas.

## Reproducción y diagnóstico anterior a la orden simulada

Ejecutar `uv run --locked python -m herramientas.detectar_errores_velas datos` en la rama del PR 84, o pasar el parquet de SPY. Se guardan en `salidas/detector_velas/` las métricas por año/plazo, las probabilidades de cada señal original y los parámetros finales de dos horas en JSON. Cada símbolo se procesa por separado.

La función `diagnosticar(estado, barras_regulares, decision, lado)` recibe el estado de ese símbolo, barras de `g01.sesion_regular` que ya estén disponibles en la fuente, hora con zona y lado +1/−1. Usa las dos velas consecutivas cerradas hasta la decisión. Devuelve la probabilidad estimada de pérdida y la aportación de cada rasgo al puntaje logístico. Una ventana incompleta, una vela inválida o un vencimiento fuera de sesión deja la señal en observación. El consumidor debe garantizar la recepción efectiva de las barras: en la reproducción se supone disponibilidad al cierre. El modelo exportado debe usarse en instantes posteriores a su entrenamiento. No se modificó el servicio de vigilancia ni se accedió al bloque reservado.
