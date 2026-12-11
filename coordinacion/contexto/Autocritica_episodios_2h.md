# Autocrítica y memoria de episodios a dos horas

Protocolo exploratorio del 11 de diciembre. Ya conocemos la concentración del modelo lineal en marzo de 2020. Mantener 2022 en adelante fuera del ensayo. Calentar en 2016–2017, evaluar en 2018–2021. No conectar al bróker.

1. Volver a entrenar la memoria lineal excluyendo las actualizaciones de marzo de 2020 y retirar ese mes de la medición. Los indicadores de mercado siguen viendo los precios publicados. Es una prueba de sensibilidad a las etiquetas de ese mes.
2. Entrenar por experiencias similares. Para cada franja de 15 minutos, buscar en las últimas 252 sesiones anteriores la combinación de salto, movimiento de sesión, impulso, aceleración, ubicación, distancia al centro ponderado por volumen, actividad, rango y riesgo relativo más próxima por fecha entre los activos suministrados. Usar las 40 fechas más cercanas según distancia euclidiana. Identificar tensión si el riesgo duplica la mediana de 63 sesiones anteriores. En los demás casos, clasificar como subida o bajada si el desplazamiento desde la apertura supera una unidad de riesgo y lateral en caso contrario.
3. Estimar el movimiento medio de esos 40 ejemplos en unidades de riesgo limitadas a ±4 y convertir a escala del activo. Aplicar la misma entrada diferida de 15 minutos y los mismos costos del laboratorio. En cada activo reservar la ventana de dos horas completa tras aceptar una señal. Registrar una política de referencia con todas sus operaciones, incluso si la autocrítica después decide vetarlas.
4. Por activo y sentido, exigir al menos diez sesiones con operaciones de referencia en las 63 anteriores y saldo positivo tras descontar la mejor jornada. Volver a evaluar al cierre de cada día, también durante una pausa. La política filtrada solo puede eliminar operaciones del plan original.
5. En las mismas entradas, al cumplirse 45 minutos, añadir el movimiento conocido hasta ese cierre a la distancia histórica. Si el tramo restante estimado entre los minutos 60 y 120 es adverso, simular la salida al minuto 60. Mantener la reserva inicial para aislar el efecto de la salida.
6. Comparar por sesión la referencia, la autocrítica y la autocrítica con revisión de salida. Reportar la salida alternativa también sobre todas las propuestas ejecutables. Contrastar la política final con efectivo y 10 000 permutaciones de planes diarios por mes y horarios compatibles, conservando lado y plazo. Medir costos dobles y diferencia pareada mediante 4 000 remuestreos circulares en bloques de 20 sesiones. Con varios activos, una cartera adicional comparte una sola posición, elige por mayor margen previsto neto de costos en caso de simultaneidad y desempata por símbolo. La comparación de un solo activo no valida transferencia.

## Resultado de SPY y decisión

En las 986 sesiones evaluadas al retirar marzo de 2020, el modelo lineal reentrenado dejó de operar por completo. La anterior ganancia dependía de un único episodio.

La alternativa por experiencias se probó sobre 15 012 ventanas de 1 008 sesiones. Resultados medios en puntos básicos por sesión con nominal fijo, incluyendo efectivo:

| Política | Neto |
|---|---:|
| Referencia por episodios | −4,329 |
| Solo revisión de la salida | −4,732 |
| Solo filtro de autocrítica | −0,663 |
| Filtro y revisión de salida | −0,649 |
| Ambos con costos dobles | −0,817 |
| Azar de igual frecuencia, lado, horario y duración, promedio | −0,093 |
| Efectivo | 0 |

La referencia tomó 463 posiciones y acertó el sentido en 239. Solo 195 cubrieron los costos. Adelantar el cierre mejoró 23 casos y empeoró 23. El filtro evitó 257 pérdidas y omitió 190 ganancias. Pasaron 11 compras y cinco cortos, con cinco ganancias en las compras y ninguna en los cortos. Solo se adelantó una de esas 16 salidas. El neto agregado resultó negativo en cada uno de los cuatro escenarios.

El intervalo descriptivo del 95 % del cambio frente a la referencia fue de +0,222 a +7,063 pb por sesión, mientras que el del neto final fue de −1,423 a −0,069 pb. El 98,39 % de las reasignaciones aleatorias igualó o superó el plan final. Las reasignaciones miden cuánto aporta la selección de fechas manteniendo fijos los planes, sin volver a entrenar cada permutación.

**Dictamen de laboratorio para ambos modelos: esperar.** La revisión posterior exige neto positivo, resistencia a costos dobles y a retirar la mejor mensualidad, límite inferior positivo frente al efectivo y menos del 5 % de controles que igualen o superen el resultado. Son criterios de diagnóstico añadidos tras observar la prueba. Incluso si se cumplen todos, se requiere réplica independiente. El dictamen se calcula después de la evaluación y no modifica las operaciones históricas.

## Reproducción para Claude

En la rama del PR 84, ejecutar desde la raíz con una carpeta que contenga los parquets SIP o un ZIP. Para el contraste conjunto pasar todos los símbolos en una sola corrida.

```powershell
uv run --locked python -m herramientas.autocritica_2h datos
```

En `salidas/autocritica_2h` quedan las decisiones en episodios.csv, el desglose de errores en errores.csv, la sensibilidad del modelo lineal en sin_marzo.csv, las métricas por activo y año en evaluacion.csv y la revisión posterior en dictamen.json. Cartera.csv y saldo_diario.csv aplican una única posición compartida. Ejemplos.csv permite reconstruir las estimaciones a partir de las jornadas anteriores. La columna restante45 solo se conoce después de la entrada. Las columnas de resultado sirven para evaluación. Con SPY se comprobaron los 640 ejemplos asociados a las 16 entradas.

Se probó la lógica de varios símbolos con datos artificiales. Los resultados financieros anteriores corresponden únicamente a SPY. La réplica real de los 16 activos sigue pendiente. Se mantienen fuera de la ejecución las dos reglas y se preserva el bloque desde 2022.
