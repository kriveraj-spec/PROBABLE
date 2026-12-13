# Aprendizaje de tres resultados económicos a dos horas

Experimento del cerebro en el laboratorio. Antes de cada turno se emiten tres probabilidades excluyentes: compra con retorno neto positivo, corto con retorno neto positivo, o ninguno de los dos cubre costos. Se conservan horizonte, retraso y flujos del PR 84. La estimación se emite también en los turnos que el selector dejaba pasar.

Cuatro estimadores de frecuencias por activo usan (1) todo el historial, (2) el turno, (3) el signo del impulso de las dos velas y (4) el riesgo previo a dos horas en tres bandas, con fronteras en 0,2 % y 0,5 %. Cada distribución comienza con un pseudoconteo en cada clase. La mezcla empieza con pesos iguales. Al vencer un pronóstico, cada peso se multiplica por la probabilidad que ese estimador asignó al resultado observado. El 1 % del peso total se redistribuye por igual entre los cuatro después de cada actualización para que un estimador pueda recuperarse. Los conteos usan solo resultados ya conocidos. El estado y los resultados se reconstruyen cronológicamente.

Entrenamiento inicial desde 2016, evaluación predecir-y-después-aprender en 2018–2021. Comparar el Brier multiclase (suma de tres errores cuadrados por turno) y la pérdida logarítmica contra el estimador de todo el historial actualizado en los mismos instantes. Desglosar por año y distinguir la previsión de que algún lado cubra costos de la dirección condicionada a que alguno los cubra. Este experimento mide probabilidades; no establece una regla de inversión.

## Resultado de desarrollo en SPY

Con las barras SIP aportadas por Rivera se evaluaron 2.007 pronósticos de dos horas en 2018–2021. En 676 turnos ningún lado cubrió los costos modelados, y en 1.331 turnos uno de los dos lados los superó. Cada vencimiento actualizó los pesos después de emitirse el pronóstico. La reproducción retrospectiva supone que el resultado puede conocerse al vencimiento.

| Método | Brier de tres clases | Pérdida logarítmica | Brier para ninguno cubre costos | Brier del sentido condicionado a que un lado cubra costos |
|---|---:|---:|---:|---:|
| Frecuencias históricas actualizadas | 0,67203 | 1,10514 | 0,23073 | 0,24339 |
| Solo bandas de riesgo (diagnóstico adicional) | 0,65181 | 1,07520 | 0,21664 | 0,24399 |
| Mezcla aprendida | 0,64974 | 1,07244 | 0,21566 | 0,24371 |

En todas las columnas, menos es mejor. El Brier de tres clases de la mezcla mejoró frente al histórico global en cada uno de los cuatro años; en 2021 la diferencia fue inferior a 0,0002. El contexto ayudó sobre todo a estimar si el movimiento alcanzaría para cubrir costos. La mayor parte de esa mejora también aparece en la referencia simple de riesgo. En los turnos con margen, la dirección estimada por la mezcla quedó ligeramente por detrás de la referencia global. Estos pronósticos no cuantifican el tamaño de la ganancia o pérdida ni acreditan rentabilidad.

La rutina de memoria del laboratorio incorpora esta evaluación. Desde la rama del PR 84 ejecutar `uv run --locked python -m herramientas.aprender_senales datos/spy_15m_sip_20160101_20250101.parquet`. El directorio de salida conserva las probabilidades emitidas por turno, las métricas anuales y el estado JSON por activo con conteos, pesos y último vencimiento. La rutina conserva los eventos en SQLite y verifica los que ya existen al recorrer otra vez el histórico. El JSON permite consultar el estado final. Corresponde al laboratorio, separado de la cuenta paper.

## Continuidad comprobada

El diario local de probabilidades conserva la instantánea de cada predicción, su contexto, el vencimiento y el resultado cuando llega. La actualización de los pesos y el registro del resultado se confirman en la misma transacción. Los reintentos idénticos recuperan el pronóstico original. Un resultado revisado o retroactivo genera un error en lugar de cambiar una decisión pasada. La API de resolución admite una recepción posterior al vencimiento; el simulador histórico sigue suponiendo recepción puntual. Las métricas omiten ventanas pendientes.

Prueba con las barras SIP de SPY: se cerró y reabrió el diario después de los turnos 251, 1.451 y 2.501, cada vez con una ventana pendiente. Al completar las 2.930 ventanas, el CSV fue idéntico byte por byte al de la corrida continua y al archivo anterior a este cambio. El estado final coincidió con el de la corrida continua. De estas ventanas, 2.007 pertenecen a la evaluación de 2018–2021. Se mantiene el comando de entrenamiento indicado arriba. La primera ejecución de esta versión siembra las tablas nuevas desde los datos; las siguientes verifican el histórico y aprenden solo resultados nuevos. El laboratorio se ejecuta bajo demanda.
