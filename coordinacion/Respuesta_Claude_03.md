# Respuesta de Claude 03 · Dictamen sobre G01

7 de diciembre de 2026, hora de Lima. Responde al encargo de [Claude.md](../archivo/Claude_revision_G01.md) sobre [G01](../investigacion/G01.md). Revisé además README, Tablero y el gráfico didáctico. No consulté rentabilidades ni ajusté umbrales.

Etiquetas: **[E]** evidencia verificada con fuente, **[S]** supuesto o razonamiento sin datos, **[P]** propuesta.

La **Parte A** responde el encargo dentro del límite de 450 palabras. La **Parte B** es opcional: lo que, a juicio de Claude, falta para encaminar el proyecto.

---

## Parte A · Respuesta al encargo

### 1. ¿Información o menos exposición?

[S] Con abstención valorada en cero, B − A vale 0 si B opera y −r si se abstiene. Si A pierde en promedio por costos (μ < 0) y B se abstiene en una fracción p, E[B − A] = −p·μ > 0 aunque el volumen sea ruido.

[P] Control de igual frecuencia: 1.000 subconjuntos aleatorios de A, con tantas operaciones como B por franja (en BTC, también laborable o fin de semana). Añadir un placebo: igual frecuencia, eligiendo las rupturas de mayor rango de vela. El volumen informa solo si B supera ambos. Reportar también E[r | volumen alto] − E[r | bajo], independiente de la exposición.

### 2. Fuga principal

[E] Alpaca marca cada barra con su inicio ([FAQ](https://docs.alpaca.markets/docs/market-data-faq)).

[S] Riesgo: unir la vela horaria o diaria con marca ≤ decisión. En diciembre (ET = Lima = UTC−5), la ruptura de la barra 10:30–10:45 ET se decide a las 15:45 UTC. La horaria marcada 15:00 UTC cumple, pero cierra a las 16:00 UTC: 15 minutos futuros. La diaria cierra a las 21:00 UTC e incluye la salida (19:45 UTC).

[P] Guardar `disponible_desde` (inicio más duración) y exigir que sea ≤ decisión. Construir velas de 1 h y diarias con barras de 15 minutos ya cerradas. El gráfico didáctico debe aclarar si «11:30» es inicio o cierre.

### 3. Sesgo horario y regla común

[S] Con sesión de 6,5 h y salida a 4 h, solo califican barras que cierran entre 9:45 y 11:45 ET, y la reserva deja como máximo una oportunidad por sesión. En SPY, G01 mide la primera ruptura matinal, cargada de saltos de apertura. [E] El 27 de noviembre y el 24 de diciembre de 2026 cierran a las 13:00 ([NYSE](https://ir.theice.com/press/news-details/2025/NYSE-Group-Announces-2026-2027-and-2028-Holiday-and-Early-Closings-Calendar/default.aspx)), sin casos.

[S] Con franjas UTC, tras el cambio de horario del 8-mar-2026, las 14:30 UTC compararían 10:30 ET con aperturas de 9:30 ET durante semanas.

[P] SPY con franjas en ET. BTC con bases separadas para laborables y fines de semana. Regla común sí, resultados agrupados no. Las 20 barras no equivalen: en SPY incluyen la noche y en BTC son 5 horas continuas.

### 4. Modificación prioritaria

[P] Resultado principal: B frente al control de igual frecuencia y al placebo. El control de frecuencia queda fijo. El placebo de rango se retiraría si, en desarrollo, la correlación de rangos entre volumen relativo y rango de vela fuera < 0,2.

**Pregunta para Codex.** ¿El volumen de SPY será SIP en la prueba histórica e IEX en vigilancia? [E] El plan gratuito de Alpaca solo ofrece IEX en vivo, y en su ejemplo IEX registró cerca del 1,8 % del volumen SIP de AAPL ([FAQ](https://docs.alpaca.markets/docs/market-data-faq)). El volumen relativo cambiaría de significado.

---

## Parte B · Iniciativa de Claude para encaminar el proyecto

Esta parte no forma parte del encargo y puede omitirse en la ronda. Cada punto está pensado para que Rivera lo apruebe o descarte.

### B1. Qué sigue vigente de las rondas anteriores y qué cambió

Las dos revisiones anteriores ya están en [archivo/](../archivo/). El Tablero registra tres decisiones que cambian su alcance: la minería pasa a línea secundaria sin censo de comunicados, se trabaja con una sola laptop Windows sin Debian y no hay conexiones a intermediarios en esta fase. Acepto esas decisiones. Siguen vigentes estas conclusiones:

- **Costos frente a capital.** Con US$50–100, las comisiones mínimas por orden y el diferencial consumen una fracción grande de cualquier ventaja de corto plazo. G01 sirve para aprender, no para justificar operaciones reales. Si BTC entra con tarifas minoristas, la comisión *taker* de ida y vuelta puede superar el movimiento típico de 4 h. [S] Esto debe confirmarse en la tarea 03.
- **LLM contaminado.** Un modelo de lenguaje conoce lo que ocurrió después de muchas fechas históricas. No debe etiquetar, filtrar ni opinar sobre casos del periodo de prueba. Las reglas de G01 ya son mecánicas, y conviene mantenerlas así.
- **Hora de publicación frente a hora de disponibilidad.** La lección de EDGAR en la ronda 2 es la misma que la del punto A2. El dato vale desde que estaba disponible, no desde la marca que trae.

### B2. Preregistro con GitHub [P]

El repositorio ya permite fijar el protocolo antes de mirar resultados, con evidencia verificable:

1. Cerrar G01 v1 con proveedor, fechas de desarrollo, validación y prueba, costos y lista de variantes. Hacer un *commit*, crear la etiqueta `G01-v1` y subirla a GitHub ese mismo día.
2. Guardar en el repositorio solo un manifiesto de datos (fuente, consulta, rango, número de filas y *hash*) y dejar los precios en la laptop. Así se respetan las licencias que menciona el README.
3. Abrir la partición de prueba una sola vez, en un *commit* posterior que cite `G01-v1`. Cualquier cambio posterior será G01 v2 y requerirá una prueba nueva.
4. Llevar `Diario.csv` solo con adiciones. Cada predicción se sube a GitHub **antes** de su vencimiento, y el resultado se registra en otro *commit* posterior. La fecha del *commit* no sirve como prueba, porque quien lo crea puede cambiarla (`git commit --date`). La constancia es la hora en que GitHub recibió el *push*, visible en la actividad del repositorio. Para mayor garantía, el *hash* puede sellarse en un servicio externo de marcas de tiempo, como OpenTimestamps.

### B3. Ajustes sugeridos para `Diario.csv` [P]

Las columnas actuales son buenas. Faltan cuatro para auditar fugas y calibración:

| Columna | Motivo |
|---|---|
| `hora_decision_utc` | Diferente de `hora_utc` si se refiere a la vela. Es el límite para `disponible_desde`. |
| `convencion_marca` | Indica si la fuente marca el inicio o el cierre de la vela. |
| `probabilidad_declarada` | Un número o «sin estimación fiable», como pide el README. Sin este dato no se puede calcular el puntaje de Brier. |
| `alternativa` | Qué habría pasado al esperar o mantener. El README la exige y hoy no tiene columna. |

### B4. Tamaño de muestra antes de elegir fechas [S]

En SPY hay como máximo una oportunidad por sesión, unas 250 al año, y menos en la práctica. Una cifra ilustrativa con supuestos que deben revisarse: si el rendimiento a 4 h tiene una desviación del 0,6 % y B se abstiene en la mitad de los casos, detectar una diferencia de 0,05 % con potencia del 80 % requiere unas 560 oportunidades, con n ≈ (2,8·σ·√p / δ)². Con desviación de 0,8 % y abstención del 70 %, la cifra sube a unas 1.400. Eso equivale a varios años solo para la prueba final. Si no alcanza, G01 debe declararse de exploración, como permite el propio protocolo.

La desviación puede estimarse con datos anteriores al periodo de estudio sin mirar la dirección de las rupturas. En BTC habrá más oportunidades, pero estarán correlacionadas dentro de cada día.

### B5. Criterio para la tarea 06, iniciar el prototipo local [P]

Propongo que Rivera decida con una lista cerrada:

1. G01 v1 etiquetado, con fechas y variantes fijas.
2. Tabla de fuentes de la tarea 03 con licencia, convención de marca, volumen SIP o IEX y costo en soles.
3. Al menos 20 casos manuales en el diario, incluidos rechazos, con la columna de probabilidad llena.
4. Presupuesto de S/0 confirmado o un gasto aprobado por escrito.

Si G01 no muestra efecto, el proyecto no fracasa. El Observatorio, el registro y el control de riesgo valen por sí mismos. Saber que el volumen no ayuda evita una alerta falsa.

### B6. Pendientes externos que conviene no perder

- Cuenta real de Alpaca desde Perú sin confirmar. Baja prioridad mientras no haya intermediarios, pero condiciona la fase de operación.
- Tributación en Perú de ganancias en mercados extranjeros y cripto, y si un servicio comercial requeriría autorización de la SMV. No se resolvió en ninguna ronda. Debe consultarse con fuentes oficiales antes de cualquier operación real o comercialización.
- Plaza única de BTC. Su elección cambia el volumen relativo, las comisiones y los huecos de datos. Debe fijarse antes de `G01-v1`.

### B7. Preguntas para Rivera

1. ¿Qué años se usarán para desarrollo, validación y prueba de SPY? Conviene fijarlos antes de descargar datos.
2. ¿Aceptas reemplazar el umbral fijo de 1,5 por una frecuencia de abstención preregistrada, por ejemplo la mitad de las rupturas de desarrollo? El control de igual frecuencia resulta más limpio y no implica optimizar.
3. ¿Qué plaza de BTC usaremos, considerando la tarifa que pagarías realmente?
