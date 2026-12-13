# LAB-42 · Competidor externo codex-v1

Regla fijada el 13 de diciembre de 2026, antes de la primera predicción. Versión única, sin selección de parámetros por rendimiento. Comienza como pronto el 14 de diciembre. Solo se admitirán predicciones emitidas después de la publicación de la regla. El objetivo es comprobar si el signo de un cambio reciente aporta información condicional sobre el siguiente intervalo, y si la ventaja subsiste tras costos. La posibilidad de que se invierta o desaparezca forma parte de la prueba.

## Pronóstico congelado

Una memoria por activo y horizonte. El contexto vale −1, 0 o 1 según el signo del cambio entre dos cierres. Una etiqueta positiva exige rendimiento estrictamente mayor que cero. Cada vez que vence una ventana admitida para aprendizaje, todas las observaciones anteriores pierden un 2 % de peso. Se guardan el peso total, los pesos al cuadrado, las subidas y los dos primeros momentos del retorno. La frecuencia de subida se regulariza con una subida y una no subida. En cada contexto se añaden ocho observaciones virtuales con esa frecuencia global.

Se guarda, para cada control, la suma descontada de su pérdida de Brier menos la del pronóstico **emitido**, incluyendo las abstenciones. Los controles son 0,5, la referencia de entrada y la frecuencia global calculada antes del desenlace. Si la menor de las tres ventajas es D, el peso del contexto es 1 / (1 + exp(−D)). El resto se reparte a partes iguales entre referencia y frecuencia. La estimación inicial con referencia 0,5 vale 0,5.

El voto toma el signo de la diferencia entre la probabilidad combinada y 0,5. Pasa si hay empate, si la masa del contexto es menor de 12, si D no es positivo o si la probabilidad condicional no mejora en ese sentido a la frecuencia global. También pasa si el retorno medio del contexto con ese signo no supera el costo de ida y vuelta más un margen. El margen es la desviación típica ponderada dividida por la raíz del tamaño efectivo, calculado como suma de pesos al cuadrado dividida por suma de cuadrados de pesos. Es una cautela descriptiva. No representa significación estadística. El costo puede anular un voto aun con alto acierto.

## Liga prospectiva a dos horas

- Mismas cinco horas de Nueva York, activos y objetivo que [LAB-42](LAB42.md). La primera fecha admisible es el 14 de diciembre de 2026. Se excluyen cripto, huecos, barras no válidas, duplicados y objetivos fuera de sesión. Solo se emite durante los 30 minutos siguientes al cierre de la vela, incluido ese cierre. El corte informativo sigue siendo el cierre. No se rellena el pasado.
- El contexto compara el cierre actual con el anterior de 15 minutos. Referencia 0,5. Costo del diario o estimación del simulador por activo. Los votos de la sesión se basan solo en sesiones anteriores. Para aprender se toman las decisiones de 10, 12 y 14, separadas por dos horas. Las de 11 y 13 también se califican. Cada activo aprende de sus propias predicciones emitidas, incluso si se abstuvo.
- Se verifica la secuencia de nueve cierres. El diario oficial no publica las últimas ocho barras como pronósticos. Solo para las 13 y 14 se admite el resultado oficial de una sesión anterior si están todas las barras hasta la franja 17 y ninguna posterior en la ventana. Se indica la fuente. Queda sin comprobar la continuidad del tramo omitido. No se rescata una serie parcial ni un resultado excluido.
- La liga conserva su regla original de 40 sesiones, 200 votos distintos de cero y los dos contrastes unilaterales con p < 0,05. Los ETF de una fecha comparten riesgos. Los 200 votos no son independientes. Se debe contrastar el sello de publicación externo. La simulación local y los registros retrospectivos no acreditan una apuesta prospectiva. No se cambia el criterio ni se autoriza operar.

## Aplicación diaria separada

Simulación de ingeniería a 1, 2 y 5 sesiones NYSE con cierres completos desde el 14 de diciembre de 2026. El contexto compara el cierre con el de h sesiones antes. Referencia del pronóstico base y costo de dos lados de la cuenta. Se aprende de la primera ventana con contexto y la primera que empieza al vencer la anterior o después. Se puntúan todas las ventanas maduras. Solo un voto negativo reduce a cero el tamaño simulado. Los demás conservan el tope de riesgo. Se compara SPY con el mismo desfase, banda y costos a 2 y 5 sesiones. A una sesión la ejecución al cierre siguiente ya coincide con el objetivo. No se evalúa rentabilidad a ese horizonte. Esta reproducción supone que cada decisión estaba disponible el día indicado. Si falta evidencia sobre su emisión o se reconstruyó con un VIX rezagado, no sirve como prueba prospectiva.

## Prueba sintética previa

Seis escenarios con 128 trayectorias de 240 pasos cada uno. Semilla 42, mismos sorteos entre escenarios, contexto independiente equiprobable ±1, referencia 0,5 y costo 5 pb. Retornos ±50 pb salvo donde se indica. Moneda justa, deriva alcista del 60 % sin información en el contexto, continuación del signo con probabilidad 75 %, inversión de ese patrón desde el paso 121, 85 % de ganancias de 10 pb frente a pérdidas de 200 pb sin información y continuación con movimientos de solo 2 pb. Se informa el Brier de todas las ventanas, cobertura, acierto, neto y diferencia frente a siempre subir en las mismas decisiones, además de las dos mitades de la inversión y sus primeros 20 pasos tras el giro. Se conservan también escenarios negativos y sin votos.

## Adenda C7

«potencia insuficiente: con estos datos el efecto esperado no se detectaría». Los supuestos numéricos son los del protocolo de la liga. No se tiene una estimación propia del efecto. El mínimo de votos permite iniciar la revisión, sin inferir potencia ni detenerse al primer resultado favorable. La información procede de las mismas barras de 15 minutos ya investigadas. Solo cuentan observaciones nuevas y publicadas. Las simulaciones de software no reabren hipótesis descartadas ni amplían la muestra real.

```propuesta
{"id":"LAB-42-CODEX-v1","mecanismo":"Si el desequilibrio de flujo persiste o revierte, el signo del cambio reciente podría cambiar la distribución del próximo intervalo. Se exige mejora frente a la frecuencia base y margen tras costos.","referencia":"Protocolo prospectivo LAB-42 y controles LAB-39 a LAB-41 de PROBABLE","informacion":"Diario prospectivo de 15 minutos de LAB-42 y predicciones externas selladas de codex-v1","frecuencia":"intradía a dos horas","variantes":1,"n_esperado":200,"sigma":0.006,"efecto_esperado":0.0008}
```
