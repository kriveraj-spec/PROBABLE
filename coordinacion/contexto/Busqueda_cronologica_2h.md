# Búsqueda cronológica de reglas de entrada · diseño

Experimento exploratorio por activo con el archivo SIP del PR 84. Para cada turno de 10:00 o 13:00 NY se observa el signo del movimiento de las dos últimas velas completas. La rejilla combina continuación o reversión, largo/corto/ambos, mañana/tarde/ambas, cinco mínimos de impulso absoluto dividido por el riesgo histórico de dos horas (0, 0.1, 0.25, 0.5, 0.75), cuatro mínimos de ubicación del cierre alineada con el impulso (−1, 0, 0.25, 0.5), y seis mínimos de volumen relativo a la mediana previa (0, 0.5, 0.75, 1, 1.25, 1.5). Total de 2.160 reglas, sin grilla de salidas. Un movimiento exactamente cero implica esperar.

Para cada año de 2018 a 2021 se ensayan todas las reglas con resultados vencidos desde 2016 hasta el año anterior. La métrica es retorno neto medio por turno incluyendo efectivo a cero, con los flujos y costos del simulador bidireccional. Se exige un mínimo exploratorio de 40 operaciones en 12 semanas distintas. Pasa a simulación el máximo positivo, con desempate por orden fijo del catálogo; si ninguno cumple, se espera. La regla elegida permanece fija todo el año y se registra su configuración para estudiar qué patrón se repite. Las series de prueba de estrategias por activo son independientes entre sí.

La prueba principal suma los cuatro años siguientes a la elección de sus reglas. Diagnósticos: elevar los costos de ejecución de 5 a 10 pb por lado, simular un costo de cero como referencia matemática, mover 15 minutos la entrada manteniendo la hora de salida prevista y comparar con 10.000 reasignaciones aleatorias de largo/corto/esperar que conservan las frecuencias por mes y turno. Todos los escenarios mantienen las decisiones que se emitieron con costos base. Reportar los casos faltantes en las ejecuciones exactas. Los remuestreos reutilizan los turnos históricos y no son observaciones de mercado nuevas. El experimento usa desarrollo anterior a 2022; la promoción exige evidencia posterior independiente.

## Resultado en SPY

Fuente: el histórico SIP real de 15 minutos de Rivera. Cada una de las 2.160 configuraciones se evaluó en cuatro cortes cronológicos. Son 8.640 evaluaciones de regla y año, sobre un único historial. Los años de desarrollo comparten mercado e historial de entrenamiento; estos recuentos tampoco constituyen pruebas estadísticas independientes.

| Año siguiente | Reglas elegibles y rentables en entrenamiento | De ellas, rentables al año siguiente | Operaciones de la ganadora | Media neta por operación de la ganadora |
|---|---:|---:|---:|---:|
| 2018 | 3 | 0 | 41 | −0,200 % |
| 2019 | 39 | 6 | 11 | −0,068 % |
| 2020 | 47 | 1 | 23 | −0,202 % |
| 2021 | 34 | 3 | 11 | −0,028 % |

**Patrón seleccionado.** En los cuatro cortes se exigió volumen relativo de al menos 1,5. En 2018 se eligió continuación alcista. En 2019 y 2020 se eligió continuación del impulso de la tarde en ambos sentidos. En 2021 se eligió reversión para compras matinales. La exigencia común de volumen era uno de los umbrales de la rejilla. Por sí sola, su repetición no demuestra capacidad predictiva.

**Transferencia.** De 123 pares regla-año con media previa positiva y actividad suficiente, 10 repitieron media positiva al año siguiente. Las cuatro ganadoras previas perdieron. En 2.007 turnos el agente hizo 68 compras y 18 cortos; 34 de las 86 operaciones ganaron. Media neta por operación −0,1615 %, media por turno −0,692 pb. Las reglas parecidas pueden generar trayectorias idénticas. La tabla de candidatas es descriptiva.

**Estrés.** En pb por turno, la misma secuencia dio −0,246 con todos los costos en cero, −1,120 al duplicar el costo por lado (préstamo sin cambios) y −0,565 si la entrada se retrasaba otros 15 minutos a costos base. Hubo precio exacto para todas las operaciones con demora. Entre 10.000 controles aleatorios con semilla 84, 71,85 % igualaron o superaron al modelo. La media del control fue −0,531 pb por turno e intervalo central descriptivo del 95 % [−1,063; +0,006]. Esta comparación conserva frecuencia, sentido mensual y horario. No corrige por todas las investigaciones previas del proyecto.

**Decisión.** Mantener la familia en investigación y conservar en memoria las ganadoras fallidas. Estos resultados no justifican activar una alerta de entrada por volumen alto.

Para reproducir en la rama del PR 84: `uv run --locked python -m herramientas.buscar_reglas_2h datos`. Por cada símbolo se generan 8.640 filas de auditoría en `salidas/busqueda_2h/ensayos.csv`, con rasgos de la regla, muestras, semanas, elección y rendimiento posterior. En el mismo directorio, `decisiones.csv` conserva los turnos y `resumen.csv` recoge las pruebas de estrés. Pasar la ruta del parquet de SPY para repetir esta corrida. Con los 16 históricos, el comando evalúa cada símbolo por separado; combinarlos en una cartera simultánea sería otro experimento.
