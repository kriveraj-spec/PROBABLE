# Entradas de dos horas · evaluación de diseño

**Decisión del 9 de diciembre de 2026.** Mantener esta versión en investigación. Se ensayó con SPY y quedó por debajo del efectivo y del control de igual frecuencia. La selección entre varios activos queda pendiente de una corrida con sus barras simultáneas.

## Qué aprende

Una regresión ridge por símbolo estima el retorno neto entre la apertura de la vela de entrada y la apertura de la vela de salida. A las 10:00 y 13:00 de Nueva York recibe el retorno, rango relativo y ubicación del cierre en las dos velas anteriores, su volumen respecto de la mediana de los 20 turnos anteriores de la misma hora y el indicador de tarde. Se estandarizan los rasgos con el entrenamiento y se fija alpha en 100. Con al menos 250 ventanas completas por símbolo, se comparan las estimaciones en el mismo instante. Se elige el máximo si es positivo y se espera si todos quedan en cero o por debajo.

La compra se simula a las 10:15 o 13:15 y la venta a las 12:15 o 15:15. El costo supuesto es de 5 pb por lado, incluido en el objetivo. El precio de apertura es una aproximación a la ejecución. Se respeta el calendario NYSE y se omiten turnos que exceden la sesión. La elegibilidad depende de las velas ya cerradas. Un precio de ejecución ausente en la evaluación detiene el informe y permite revisar el hueco.

## Corrida SIP de SPY

Fuente privada de Rivera, archivo SPY de 15 minutos, SHA-256 `65cf0b651bba3deeb8dbb4851b2104682b6486ca4463576005d45ec30f6613de`. El lector limita las barras a 2016–2021. A comienzos de cada año de 2018 a 2021 entrenó con las etiquetas vencidas desde 2016 hasta el año anterior. Los resultados son de desarrollo con evaluación cronológica. El modelo final para reproducir el experimento incorporó 2.970 ventanas hasta diciembre de 2021.

| Año | Turnos | Compras | Modelo, pb/turno | Control, pb/turno | Comprar cada turno, pb/turno |
|---|---:|---:|---:|---:|---:|
| 2018 | 499 | 1 | −0,093 | −0,022 | −10,781 |
| 2019 | 501 | 0 | 0 | 0 | −7,861 |
| 2020 | 504 | 4 | −1,384 | −0,095 | −11,952 |
| 2021 | 503 | 0 | 0 | 0 | −7,062 |
| Todo | 2.007 | 5 | −0,371 | −0,029 | −9,414 |

El efectivo obtiene 0 en esta simulación. El control es la esperanza de seleccionar al azar igual número de turnos en cada estrato año/horario e invertir en la cesta equiponderada de candidatos. La comparación se expresa por turno elegible, incluidos aquellos en efectivo. El CSV también incluye la cesta en los instantes exactos elegidos: con varios símbolos, la diferencia frente al modelo aísla la selección de activo. Las medias son aritméticas y el tamaño simulado es una unidad de capital sin apalancamiento.

| Fecha | Decisión NY | Resultado neto si se abrió |
|---|---|---:|
| 10 oct 2018 | 10:00 | −0,46 % |
| 12 mar 2020 | 13:00 | −2,58 % |
| 18 mar 2020 | 10:00 | −2,31 % |
| 23 mar 2020 | 13:00 | −3,24 % |
| 26 mar 2020 | 10:00 | +1,15 % |

El promedio fue −1,49 % en las cinco operaciones. Cuatro ocurrieron en marzo de 2020. La muestra es pequeña y concentrada para inferir el rendimiento futuro. Este resultado tampoco prueba la calidad del ranking entre activos.

## Reproducción para Claude

Desde la raíz, ejecutar `uv run --locked python -m herramientas.entrenar_entradas datos` con los parquet SIP de los ETF en ese directorio. Para reproducir solo SPY, pasar la ruta de ese archivo. El programa acepta también varias rutas explícitas. Comparar el resultado por turno con el efectivo, el control y la cesta en los instantes elegidos. Anotar qué símbolos había realmente en cada corrida y usar `--salidas` para conservar cada universo por separado.

En `salidas/entradas_2h/`, el CSV guarda para cada turno el mejor candidato, número de candidatos, acción, estimación, entrada y salida previstas, retorno observado y comparadores. Cuando la acción es esperar, el resultado de la cartera es cero y el retorno del candidato queda como referencia. El JSON guarda los parámetros del ajuste final por activo. Esta versión tiene salida fija a dos horas y carece de una estimación de la mejor hora de venta. Los cambios de horario, costos o variables se registran como experimentos distintos.
