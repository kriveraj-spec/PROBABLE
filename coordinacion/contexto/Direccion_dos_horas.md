# Compra, venta en corto o efectivo · prueba de desarrollo

Extensión del simulador del PR 84. La pregunta es si añadir una posición corta mejora el resultado frente a permitir únicamente compras en las mismas condiciones. La salida sigue fijada a dos horas. Esta corrida de desarrollo no habilita alertas ni órdenes.

## Reglas fijadas antes de la corrida

- Mismos activos disponibles, horarios, precios de apertura, retraso de 15 minutos y rasgos del selector original. Se conserva un máximo de una posición por turno, de una unidad de nominal, sin apalancamiento simulado.
- Por activo y horario, usar como escala la desviación estándar muestral del retorno bruto de las 20 ventanas anteriores ya vencidas. Se excluyen escalas ausentes o nulas. Se ajusta la regresión ridge original sobre el retorno bruto dividido por esa escala. En predicción se recupera el retorno esperado multiplicando por la escala conocida.
- Calcular por separado los flujos de comprar y vender en corto con 5 pb de costo por lado. Para el corto se descuentan además 2 pb por operación como supuesto de fricción de préstamo. Su disponibilidad histórica se desconoce. La comparación supone ejecución en ambos sentidos y efectivo a rendimiento cero.
- Elegir el sentido y activo con mayor ganancia neta esperada por unidad de riesgo si es positiva. En otro caso, esperar. Repetir restringiendo el mismo modelo a compras para medir el efecto de habilitar cortos. Control adicional: mismo activo e instante, con sentido elegido al azar al 50 %; informar también el efectivo.
- Corte de lectura anterior a 2022, entrenamiento creciente con resultados vencidos antes de cada año y evaluación cronológica en 2018–2021. Reportar decisiones, retorno neto por operación y turno, acierto de dirección y operaciones rentables por sentido. En SPY se evalúan el sentido y el momento; la selección entre activos requiere el panel multiactivo.
