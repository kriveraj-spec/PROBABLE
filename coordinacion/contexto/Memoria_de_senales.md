# Memoria de resultados para las señales de dos horas

Evaluación exploratoria de desarrollo con las propuestas congeladas de la búsqueda cronológica del PR 84. El aprendizaje empieza vacío. Se agrupan experiencias por símbolo, sentido y familia (continuación o reversión). Para cada nueva propuesta se consultan hasta las 30 experiencias más recientes recibidas y vencidas. Se registra la probabilidad de rendimiento neto positivo con suavizado (aciertos + 1)/(n + 2), el promedio de retorno neto conocido y la decisión. Con menos de cinco experiencias se observa la señal. Desde la quinta experiencia anterior, se simula la entrada únicamente si el promedio neto anterior supera cero. El resultado de cada propuesta, incluida una descartada, se sigue en sombra.

El diario conserva por separado la propuesta y el resultado recibido para que una operación no aprenda de sí misma. Repetir el mismo evento no crea otra experiencia. Una serie revisada o un cambio de política requiere una base separada. Comparar contra aceptar todas las propuestas originales, efectivo y una selección aleatoria de la misma frecuencia por año y sentido entre esas propuestas. Evaluar el error cuadrático de la probabilidad frente a la predicción constante de 50 %. Mantener la simulación de diseño anterior a 2022 y documentar costos, señales buenas omitidas, pérdidas evitadas y alcance del resultado.

## Corrida reproducible con SPY

Se aplicó la memoria a las 86 señales del selector congelado, entre 2.007 turnos del período de desarrollo 2018–2021. De las 86 propuestas, 34 dieron ganancia, 41 erraron el sentido, 8 acertaron el sentido pero perdieron después de costos y 3 acabaron sin movimiento bruto. Se ejecutaron 19 en simulación y se observó la trayectoria de las 67 restantes. Entre estas últimas hubo 40 pérdidas y 27 ganancias.

| Referencia | Retorno neto medio, pb por turno |
|---|---:|
| Aceptar todas las señales | −0,6918 |
| Aplicar la memoria | −0,0265 |
| Aceptar al azar la misma cantidad por año y sentido (esperanza) | +0,1038 |
| Efectivo | 0 |

El error cuadrático medio de las probabilidades estimadas (Brier) fue 0,2538 frente a 0,2500 asignando 50 % a todas las señales. Reducir la actividad limitó las pérdidas observadas. La selección y la capacidad de pronosticar ganancias aún carecen de ventaja demostrada. El control conoce retrospectivamente los cupos. La prueba mantiene los costos supuestos del simulador anterior; los resultados son retrospectivos.

### Estado histórico al cierre del diseño

| Familia y posición | Experiencias usadas en ese momento | Con ganancia | Media neta, pb por propuesta |
|---|---:|---:|---:|
| Continuación, corta | 18 | 10 | +16,80 |
| Continuación, larga | 30 | 10 | −46,11 |
| Reversión, larga | 11 | 4 | −2,77 |

La ventana se renueva por activo, sentido y familia, sin eliminar los registros antiguos. Los promedios de esta tabla describen el historial disponible a finales de 2021. La memoria agrupa las variantes de volumen y horario bajo su familia, con el identificador exacto de regla en cada propuesta. El diagnóstico describe lo observado al vencer la señal; por sí solo no identifica qué causó el movimiento.

### Uso y continuidad

Desde la rama del PR 84: `uv run --locked python -m herramientas.aprender_senales datos`. Para usar solo SPY se puede pasar su parquet. La corrida reconstruye las propuestas originales, completa el diario SQLite local y exporta decisiones y resumen en `salidas/memoria_senales/`. Un reintento verifica las entradas anteriores. La API separa `proponer` y `resolver` para admitir resultados pendientes o recibidos tarde. En la reproducción se supone recepción al vencimiento. En esta versión el laboratorio se ejecuta por invocación, y la vigilancia de mercado en vivo sigue separada. Verificadas la reanudación con estado persistente, la activación después de mejorar en sombra y la protección frente a resultados retroactivos.
