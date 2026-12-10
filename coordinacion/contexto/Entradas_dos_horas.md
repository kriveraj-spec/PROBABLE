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

## Revisión del 10 de diciembre · elección de activo y hora de venta

En la [reproducción con 16 activos de Claude](https://github.com/kriveraj-spec/PROBABLE/pull/84#issuecomment-7569311519), el selector abrió 508 posiciones en los mismos 2.007 turnos. Los activos elegidos rindieron 3,9 pb por operación menos que la cesta disponible en esos mismos instantes. FCX, NVDA y XLE concentraron 484 de las 508 entradas. Las 508 corresponden a su corrida. El desglose de salidas que sigue se reprodujo con el archivo SIP de SPY.

Para distinguir la calidad de la compra de la hora de venta, se congelaron las cinco compras de la corrida SPY. Se reconstruyeron ocho ventas alternativas por compra, una en cada apertura de vela entre 15 y 120 minutos después de entrar. Cada alternativa parte del mismo precio de compra y paga 5 pb por lado. Las cinco salidas a 120 minutos reprodujeron sus retornos originales con tolerancia absoluta de 1e-12. Un hueco de precio detiene la comparación.

| Forma de vender | Retorno neto medio por compra SPY |
|---|---:|
| Siempre a los 60 minutos | −1,5523 % |
| Siempre a los 120 minutos (original) | −1,4874 % |
| Plazo elegido con las compras de años previos | −0,4549 % |
| Mejor de las ocho ventas, con el futuro ya conocido | −0,0725 % |

El plazo aprendido es una referencia exploratoria. Se escoge una vez al año el plazo con mayor retorno medio en las operaciones de años anteriores, agrupando los activos; ante empate se toma el mayor plazo. Sin datos se conserva la salida original. La primera compra de SPY salió a 120 minutos. Para las cuatro compras de marzo de 2020, el único ejemplo anterior favorecía 15 minutos. Esa concentración impide atribuir capacidad general al ajuste.

Solo 2 de las 5 compras tuvieron alguna venta netamente positiva en las aperturas consideradas. Incluso elegir a posteriori la mejor de esas ocho aperturas para cada compra dejó un promedio negativo. Este límite describe estas entradas, este costo y estos precios discretos. Una orden intravela o un horizonte distinto requerirían otro estudio.

Para reproducir las salidas en el universo de Claude, ejecutar desde la raíz:

```powershell
uv run --locked python -m herramientas.revisar_salidas_2h datos
```

Con los mismos 16 archivos, el primer control es reproducir las 508 compras. El CSV local `salidas/entradas_2h/salidas_por_compra.csv` contiene el activo, entrada, vencimiento original, los ocho retornos, la historia disponible para elegir el plazo y el techo retrospectivo. La prioridad para el siguiente diseño de entradas es contrastar el sesgo hacia activos volátiles con el rendimiento por unidad de riesgo. La prueba actual sigue siendo retrospectiva y se limita al desarrollo previo a 2022.
