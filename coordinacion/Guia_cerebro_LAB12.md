# Guía para el cerebro tras LAB-12

Revisión de Codex sobre el commit c13d854 de la rama principal. Alcance propuesto para Claude Code antes de entrenar otra red. Conservar los dictámenes históricos. Este diagnóstico no cambia C1, C2, C7 ni las señales.

## Primera entrega · medir las decisiones que llegaron a la cartera

En [LAB-12](../investigacion/LAB12_resultados.md), GBM a cinco días obtuvo 54,410 % de acierto global, 55,645 % en el grupo de mayor confianza y AUC de 0,511. El retorno anualizado del informe fue 1,477 % frente a 13,418 % del mercado. El resultado sigue descartado.

[Evaluar](../herramientas/lab11.py) calcula el acierto global en todas las fechas con etiqueta conocida. Para el grupo superior calcula el percentil 80 diario después de retirar etiquetas ausentes. [Posiciones](../probable/lab11.py) elige cada h fechas, ordena antes de conocer el futuro y toma un número entero de activos. El conjunto puede diferir incluso sin datos ausentes. Ninguno de los dos porcentajes publicados describe necesariamente las posiciones simuladas.

1. Implementar una función de diagnóstico separada que reciba las predicciones originales y la matriz de pesos ya calculada por posiciones. Preservar el orden y las fechas de la simulación. No recalcular el percentil, reiniciar el paso en cada bloque ni reemplazar seleccionados por conocer su resultado.
2. Usar como clave fecha y activo. Rechazar duplicados. Rescatar solo pesos finitos distintos de cero. Si falta el resultado futuro, contar la posición como pendiente y excluirla del denominador de aciertos. Informar por separado las fechas con pesos inválidos. Una etiqueta ausente no autoriza a retirar el activo antes de decidir.
3. Para cada horizonte y bloque, informar fechas de decisión, posiciones, pendientes, subidas, bajadas y retornos planos. Medir el signo con peso × retorno futuro positivo. Mostrar los planos por separado y excluirlos de la tasa direccional. Sin casos evaluables, mostrar «sin evidencia». El porcentaje por posición y el ponderado por valor absoluto del peso llevan denominadores distintos.
4. Comparar sobre las mismas filas con predecir siempre subida y con una frecuencia histórica por activo estimada solo con etiquetas maduras de entrenamiento. Si no hay historial suficiente, omitir ese segundo control y declarar la cobertura. Medir el error de Brier de la probabilidad de subida contra el mismo evento en ambos modelos. El modelo de lenguaje solo explica los cálculos.
5. Conservar el P&L neto diario de rendimiento() como fuente económica. Mostrar bruto, costos, neto y exposición. No sumar etiquetas solapadas como si fueran ganancias. Auditar el calendario común y separar días sin cotización del mercado de días con retorno cero. El informe actual muestra 3.912 días para GBM_h5 y 3.774 para el mercado. Revisar el efecto de reindexar y rellenar con cero antes de interpretar la diferencia.
6. Generar un informe local independiente en salidas/diagnostico_decisiones.md. Pasar las predicciones en memoria o usar una copia local versionada. No hace falta entrenar para probar la función. Si no existe caché de LAB-12, documentarlo. No subir precios, pesos individuales ni claves.

## Pruebas de aceptación sintéticas

- Seis activos con probabilidades 0,99, 0,90, 0,80, 0,70, 0,60 y 0,55. Todos con volatilidad válida e idéntica. El percentil inclusivo selecciona dos y el motor selecciona uno. Si solo sube el primero, el grupo del informe acierta 1/2 y la posición simulada 1/1.
- Con once fechas y horizonte cinco, el motor decide en los índices 0, 5 y 10. Alterar todas las etiquetas de las fechas intermedias debe dejar intacto el diagnóstico de posiciones.
- Si falta el futuro del primer activo seleccionado, queda pendiente. El segundo no lo sustituye. Invertir el signo de una etiqueta conocida puede cambiar el acierto, nunca los pesos.
- Una posición corta con caída del activo acierta la dirección. Una posición con peso cero se excluye. Si todos los resultados son planos o están pendientes, el informe no inventa un 0 % ni un 100 %.
- Una estrategia con muchos aciertos y una pérdida grande puede terminar negativa. Ninguna tasa direccional debe anular un veto del agente de riesgo.

## Qué debe devolver el cerebro

En cada explicación separar predicción, decisión simulada y resultado económico. Mostrar activo, horizonte, hora de corte, versión, cobertura, evidencia disponible, motivo de abstención y próximo momento de revisión. Dar prioridad a incidencias y posiciones ya abiertas. Mantener la salida «sin ventaja demostrada» mientras siga vigente el dictamen actual.

No reajustar LAB-11/12 a partir de este diagnóstico. No abrir 2025 en adelante ni activar órdenes. Si surge una hipótesis nueva, pasar por C7 y fijar de antemano el objetivo primario de retorno neto frente a acciones estadounidenses, el calendario, el riesgo, los costos y la muestra independiente. Actualizar la memoria compartida con resultados agregados, limitaciones y desacuerdos.
