# Corrección del optimismo de las señales de dos horas

Protocolo v1, fijado después de conocer la prueba anterior en SPY. Se evalúa una sola variante sobre las propuestas originales. En cada activo y lado guardar los últimos 20 errores netos de las propuestas vencidas, incluidas las que el filtro descartó. Error = retorno neto realizado menos retorno neto esperado. Para moderar una muestra pequeña, dividir la suma por el número de errores más diez (diez observaciones iniciales con error cero). Aplicar únicamente la parte negativa de esa corrección. Simular la propuesta si su ganancia esperada ajustada sigue siendo positiva. Una espera original permanece en efectivo.

Reproducir con barras SIP de 15 minutos, calentamiento 2016–2017 y evaluación 2018–2021. Medir por separado (a) el error absoluto medio de las estimaciones en TODAS las propuestas originales, incluso vetadas y (b) el neto por turno frente a la política original, efectivo y la esperanza de elegir al azar la misma cantidad de propuestas por año, horario y lado. Registrar ganancias perdidas y pérdidas evitadas. Un filtro que opera menos puede reducir pérdidas sin predecir mejor. La evaluación es exploratoria en un tramo histórico ya examinado.

## Resultado del ensayo

En SPY hubo 2 007 turnos y 20 propuestas largas, todas en 2018. El filtro aceptó 18. Descartó una ganancia de 0,327 % y una pérdida de 0,500 %. El neto por turno pasó de −0,0294 a −0,0208 puntos básicos. El control de aceptación a igual frecuencia tuvo una esperanza de −0,0356 puntos básicos y el efectivo rindió cero.

En las 20 propuestas, el retorno medio previsto pasó de +6,84 a +6,08 puntos básicos, frente a −2,95 realizados. El error absoluto medio pasó de 35,64 a 35,54 puntos básicos. La mejora de precisión fue pequeña y hubo solo dos cambios de decisión. Conservar como diagnóstico experimental. La prueba de SPY no aporta evidencia sobre ventas en corto ni replicación entre activos.

Para replicar, ejecutar `python -m herramientas.aprender_senales RUTA_DATOS --salidas salidas/memoria_senales`. En decisiones_valor.csv se pueden auditar la estimación ajustada previa a cada propuesta, los antecedentes disponibles por lado y el retorno de la política filtrada. En resumen_valor.csv se incluyen las comparaciones por activo. El resultado original permanece disponible en ambos archivos.
