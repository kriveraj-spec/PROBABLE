# PROBABLE · Guía para Claude Code

Rivera dirige el proyecto y trabajará contigo desde Claude Code en Windows. Continúa sin depender de otro asistente. Responde en español claro y avanza por entregas pequeñas. Explica qué se probó, qué falta y qué debe decidir Rivera. No le pidas que vuelva a contar el proyecto.

## Al comenzar una sesión

0. Consulta a la mente de PROBABLE: lee `coordinacion/Mente.md` de la rama `estado-paper` o corre `uv run python -m herramientas.mente --estado-git pensar`. Antes de proponer una hipótesis, pregúntasela (`preguntar "propongo …"`). Ver [la guía](coordinacion/Hablar_con_PROBABLE.md).

1. Lee la primera entrada del [tablero](coordinacion/Tablero.md) y revisa la rama, el último commit y los cambios locales. Conserva el trabajo pendiente: hay varios hilos y también Codex en el mismo repositorio. Si estás en otra rama, comprueba que incluye esta base antes de editar. No sobrescribas archivos locales ni uses reinicios destructivos. Para lo demás busca antes de abrir: [el mapa](coordinacion/MAPA.md) tiene una línea por módulo, comando, hipótesis y regla, y la skill `.claude/skills/probable` explica el flujo de una hipótesis.
2. Lee solo el documento de la tarea actual. No cargues el historial de conversaciones, el PDF ni todo el archivo de investigación por defecto. Los encargos de rondas anteriores son antecedentes, no tareas vigentes.
3. Haz un paso pequeño con criterio de aceptación. Al terminar, actualiza el tablero en tu rama con evidencia, pendientes y siguiente paso. Mantén la respuesta breve. Pide confirmación al cambiar de etapa, asumir gastos, conectar una cuenta o modificar permisos. Usa ramas de trabajo y PR revisables. No fusiones automáticamente.

4. En la nube, prepara el entorno con `bash herramientas/entorno_nube.sh` (segundos; `uv sync` baja más de 4 GB de CUDA que solo usa la laptop) y corre las pruebas con `bash herramientas/pruebas_rapidas.sh`. Toda cifra que des sale de un cálculo hecho con código, no de cabeza.

## Qué quiere Rivera

Un agente financiero especializado que ayude **durante la sesión**. Debe identificar activos que merezcan atención, leer gráficos y velas en varios plazos, explicar qué cambió, decidir cuándo esperar e identificar acciones concretas en simulación. Debe seguir las posiciones abiertas antes de buscar otras oportunidades y avisar si los datos fallan. El plazo de interés va de horas a un par de días. El dinero disponible es limitado y no se ha fijado una cifra. No conviertas los ejemplos de US$50 o US$100 en saldo autorizado.

La visión es multimercado. Empezar por SPY y BTC/USD por separado como candidatos. La minería es un caso opcional. Noticias, informes, libros, señales públicas de traders y capturas sirven para investigar si aportan información medible. Dar prioridad a precios, volumen y cotizaciones verificables. Voz, lectura de pantalla, interfaz, comercialización y ejecución real quedan para otra fase.

## Alcance vigente

- Entorno, documentación, pruebas y preparación de simulación. No se ha autorizado operar, recibir dinero, conectar cuentas, automatizar órdenes reales ni contratar servicios. No abrir cuentas ni solicitar claves en el chat. Sin gasto adicional. S/20–50 fue un presupuesto posible, no una autorización.
- Estado a diciembre de 2026: hay datos de Alpaca (SIP) y FRED en `datos/`, pronósticos de rango validados, vigilancia en vivo desde el 2026-12-09 y una rutina diaria programada. No hay ventaja demostrada para adivinar la dirección en general; solo tienen evidencia algunas señales con fecha conocida (víspera de la Fed y rebalanceo de fin de mes; la de subastas está en revisión). Ver [el mapa](coordinacion/MAPA.md) y la [memoria](coordinacion/Memoria_compartida.md).
- Una laptop Windows 11, i5-13420H, 16 GB RAM y RTX 4050 Laptop de 6 GB. Al diagnóstico quedaban 98 GB libres. No hay segundo servidor. CPU primero. Si el equipo duerme o pierde conexión, la vigilancia se interrumpe. Una revisión de repositorio no equivale a monitoreo financiero.
- Proyecto local en C:\dev\PROBABLE con Python 3.12 gestionado por uv. No tocar el Python global. No instalar CUDA, Docker o modelos pesados por anticipado. Ver [entorno](coordinacion/Entorno_Local.md). Mantener secretos, datos sujetos a licencia y bitácoras personales fuera de Git. No mostrar el contenido de .env. El CSV versionado es una plantilla, no una cuenta real.

## Contrato de comportamiento

- Separar observación, decisión, ejecución simulada y resultado. Estados visibles de búsqueda, espera, entrada, mantenimiento, reducción y salida, siempre identificados como simulación. Una decisión no confirma una ejecución. No inventar probabilidades ni costes.
- En cada alerta informar activo, hora de Lima, motivo, acción, invalidación y próxima revisión. Conservar UTC y distinguir origen, recepción y disponibilidad. No usar velas abiertas ni contextos futuros. Una posición con estado desconocido sigue pendiente de conciliación. Ante datos vencidos, bloquear entradas y avisar. Los límites ficticios pendientes impiden abrir posiciones.
- Vigilancia y controles locales independientes de la IA generativa. Evitar alertas repetidas. Ante reinicio, conciliar antes de actuar. Ver [arquitectura](coordinacion/Arquitectura_Tiempo_Real.md).
- Guardar predicciones inalteradas, cambios vinculados y resultados posteriores, incluso abstenciones. La fecha de autor de Git no prueba anticipación. Para evaluación prospectiva registrar evidencia externa antes de iniciar la ventana. Sin prueba temporal, clasificar como retrospectiva.
- Aprender en segundo plano. Evaluar candidatos en fechas posteriores, descontar costos, revisar calibración, caídas, demoras y sesgos. Conservar versiones y permitir volver atrás. No promover modelos ni relajar límites de forma autónoma. La aplicación podrá experimentar en simulación cuando esté implementada y aprobada.

## Regla de continuidad

Si un documento histórico contradice esta guía, conserva el antecedente y registra el desacuerdo. Las nuevas decisiones explícitas de Rivera actualizan el alcance. Documenta el cambio para la siguiente sesión.
