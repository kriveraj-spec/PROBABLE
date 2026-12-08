# PROBABLE

Autonomous Financial Intelligence and Quantitative Research System

[Tablero](coordinacion/Tablero.md) · [Experimento G01](investigacion/G01.md) · [Diario de observaciones](investigacion/Diario.csv) · [Revisión para Claude](coordinacion/Claude.md) · [Informe inicial](archivo/PROBABLE.pdf)

Versión 0.1 · Diciembre de 2026 · Diseño y simulación · Responsable de decisiones del proyecto, Rivera

**Objetivo.** Identificar qué está cambiando en distintos mercados, mostrar la evidencia en un gráfico y decidir cuándo merece la pena interrumpir al usuario. El agente debe poder explicar por qué sigue esperando, qué invalidaría su lectura y qué ocurrió después. Los experimentos miden horizontes de horas a dos sesiones.

## 1. Tres preguntas para cada alerta

1. ¿Qué hace el mercado? Identificar tendencia, rango o transición con precios cerrados. Describir por separado volatilidad, liquidez y dirección. Puede haber tendencia alcista con volatilidad alta.
2. ¿Qué distingue este movimiento? Medirlo frente al propio historial del activo, el horario y un referente comparable. Señalar noticias nuevas, datos ausentes y explicaciones alternativas.
3. ¿Qué cambia para la cartera simulada? Dar prioridad a posiciones abiertas y fallos de datos. Indicar acción simulada, motivo, condición de revisión, vencimiento y hora peruana. Si la probabilidad carece de validación, mostrar «sin estimación fiable».

## 2. Cómo interpretar el gráfico

Una vela resume las transacciones de un intervalo. El cuerpo une apertura y cierre. Las mechas alcanzan el máximo y mínimo. Un precio puede superar una resistencia durante el intervalo y terminar por debajo. El dato de cierre permite distinguir ese rechazo de un cierre por encima. La vela por sí sola no revela qué extremo se alcanzó primero ni quién compró.

- **Diario.** Usar la última sesión completada para ubicar el precio en su tendencia y detectar huecos de apertura.
- **Una hora.** Comparar máximos, mínimos y variación reciente. Si los plazos discrepan, conservar las dos lecturas.
- **Quince minutos.** Medir el evento con una regla reproducible, ignorar velas abiertas y comprobar el volumen contra el mismo tramo horario de sesiones anteriores.
- **Ejecución simulada.** Usar la primera cotización que habría estado disponible tras decidir. Una compra usa el precio vendedor y una venta el comprador. Guardar comisiones y retrasos.

![Dos cruces del nivel 100 con cierres diferentes](investigacion/Lectura_de_velas.png)

Ver el [protocolo de la primera prueba](investigacion/G01.md). El gráfico es sintético. No representa rendimientos reales.

## 3. Un marco común para mercados diferentes

| Grupo | Pregunta inicial | Datos que deben distinguirse |
|---|---|---|
| ETF y acciones | ¿El movimiento es general, sectorial o específico? | Horario regular, dividendos, desdoblamientos y cobertura del proveedor |
| Cripto al contado | ¿Se repite el patrón en otra plaza? | Par, plataforma, corte horario, comisiones y negociación continua |
| Divisas | ¿Cambia el resultado al coincidir sesiones? | Proveedor, diferencial entre compra y venta, calendario y clase de volumen |
| Materias primas | ¿El movimiento corresponde al metal o al instrumento? | Físico, ETF o futuro, moneda, vencimiento y renovación del contrato |
| Índices | ¿Qué parte del mercado acompaña al índice? | Componentes vigentes en la fecha y vehículo utilizado para simular |

La propuesta inicial compara un ETF amplio de acciones estadounidenses y un par de cripto al contado por separado. SPY y BTC/USD son candidatos de investigación. El resto se incorpora al verificar disponibilidad, derechos de uso, calendario y costos. La minería queda como estudio sectorial opcional.

## 4. Arquitectura funcional

| Módulo | Responsabilidad | Qué deja registrado |
|---|---|---|
| Datos de mercado | Recibir precios, volumen, cotizaciones y calendarios. Detectar duplicados y huecos. | Fuente, plaza, zona horaria, disponibilidad y calidad |
| Gráficos | Reconstruir velas y niveles usando solo el pasado. | Ventana analizada, nivel, señal y gráfico con hora de corte |
| Contexto | Distinguir noticias nuevas de repetidas. Contrastar informes, libros y estrategias públicas. | Enlace permitido, publicación, recepción, evidencia y dudas |
| Modelos | Comparar reglas sencillas, probabilidades calibradas y magnitudes de pérdidas y ganancias. | Versión, horizonte, pronóstico y referencia |
| Riesgo y cartera | Conciliar posiciones, exposición común y costos. Bloquear entradas con datos deficientes. | Motivo de cada decisión, posición confirmada y próxima revisión |
| Laboratorio | Comparar lo previsto con lo ocurrido y con la alternativa de esperar. | Resultados completos, fallos, cambios propuestos y revisión |

## 5. Memoria y continuidad

Separar la documentación del proyecto, los datos de mercado y el diario de decisiones. Guardar en GitHub solo documentación y resultados que se puedan compartir. Mantener localmente credenciales, cuentas, datos sujetos a licencia y registros personales. Los libros aportan ideas para probar. Las publicaciones de traders se evalúan desde su primera aparición verificable, incluidas las pérdidas. Evitar contar opiniones duplicadas como confirmaciones independientes.

Cada predicción conserva su primera versión. Una corrección genera una entrada vinculada. Al vencer el horizonte se adjunta el resultado. Cada modelo candidato se compara con el vigente en fechas posteriores. Rivera decide si se adopta el cambio.

Una sola laptop Windows con i5-13420H, 16 GB de RAM y RTX 4050 de 6 GB. Almacenamiento libre pendiente. Usar CPU para el piloto y evaluar la GPU cuando exista una necesidad medida. Mientras la laptop esté suspendida, apagada o desconectada habrá interrupciones. Al volver, primero reconciliar posiciones y huecos. Una alerta vencida se archiva sin presentarla como actual.

## 6. Prioridades y costos

Primero se atienden fallos que afectan posiciones abiertas, luego invalidaciones y vencimientos, después señales nuevas y finalmente investigación. No repetir avisos idénticos. Usar hora de Lima para el usuario y UTC para los registros. Los avisos críticos deben funcionar sin modelos de lenguaje. Evaluar retraso, duplicados, omisiones y falsas alarmas.

El piloto parte de S/0 adicionales en servicios contratados. Electricidad y conexión pueden generar gastos. El margen de S/20–50 al mes es una posibilidad para evaluar, sin gasto autorizado. El análisis de precios se diseña para funcionar localmente. Reservar la IA para interpretar documentos nuevos y revisar resultados. Registrar tokens y costos por tarea si se contrata una API.

## 7. Cómo empezar

Consultar [el tablero de trabajo](coordinacion/Tablero.md). El entorno de desarrollo está descrito en [Entorno local](coordinacion/Entorno_Local.md): `uv sync` y `uv run pytest`. Para la siguiente revisión basta con compartir [el encargo breve](coordinacion/Claude.md) y [G01](investigacion/G01.md). Los documentos de [archivo](archivo/) conservan las rondas anteriores. La referencia a un segundo equipo quedó descartada y el alcance actual es multimercado.

**Estado.** No hay programa, conexión de mercado, monitoreo activo, interfaz, órdenes ni rentabilidad comprobada. Cualquier operación real o servicio comercial quedaría sujeto a una decisión posterior y a revisar costos, permisos y licencias.
