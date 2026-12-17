# PROBABLE · Diagnóstico de la toma de decisiones

17 de diciembre de 2026 · Codex · Revisión sobre [PR #180](https://github.com/kriveraj-spec/PROBABLE/pull/180), `d6f9553`. Rama de trabajo `codex/autocritica-en-sombra`.

**El problema principal es la falta de ventaja direccional demostrada después de costos.** La primera versión casi siempre entra y pierde. La segunda se abstiene y sigue produciendo probabilidades que se pueden medir. La tercera selecciona rasgos individuales. Esta revisión mejora cómo se emiten, contrastan y evalúan las decisiones. No establece una mejora de rentabilidad o de acierto.

## Qué sabemos

Son agregados publicados antes de esta revisión. Los números originales se conservan junto con sus protocolos, incluso cuando cambió el código de evaluación.

| Evidencia | Resultado | Consecuencia |
|---|---|---|
| [Réplica de 16 SIP](Replica_F1_16_resultados.md) y [relevo de F1–F3](../coordinacion/Memoria_compartida.md) | Ocho series con huecos bajo el criterio de la réplica. Solo GLD superó ambos controles de rango con ajuste por 16. F2 y F3 fallaron en recaídas y estrés. | Mantener las exclusiones en esa réplica. Un rango útil tampoco prueba el signo del retorno. La población de los LAB posteriores tiene otros filtros. |
| [LAB-42](LAB42_Codex_v1_resultados.md) | Las simulaciones permiten pérdidas aun con acierto alto. El horario puede impedir la entrega. | Separar ausencia de datos, espera explícita, voto fuera de hora y resultado pendiente. |
| [LAB-54 a 58](../coordinacion/Tablero.md) | AUC 0,484 en v1 del autoaprendiz. En v2, Brier 0,25005 frente a 0,24959. En LAB-56 ninguna de 13 figuras superó la referencia tras costos. Los exploradores perdieron 4,7 y 5,1 pb. | Conservar los negativos. Varios modelos consumen las mismas velas y sus votos están correlacionados. |
| [LAB-59](LAB59_resultados.md) | 91.956 entradas de 94.010 oportunidades evaluables en 2022–2024. Acierto 50,1 %, neto −6,33 pb por entrada y diferencial −24,91 pb frente a «siempre sube». Aporte de los gráficos +1,385 pb por oportunidad y sesión, p = 0,177. | Entrar mucho y mostrar convicción no acreditan capacidad predictiva. |
| [LAB-60](LAB60_resultados.md) | Cero entradas en 94.762 oportunidades en 2022–2024. Los cuatro límites inferiores de β terminaron negativos. Diferencia frente a v1 de +5,814 pb por oportunidad y sesión, p = 0,305. Brier de la referencia menos Brier de v2 de −0,000310, p = 0,921. | El signo del último contraste favorece a la referencia. Esperar evitó exposición en el ensayo. No hay una estimación del acierto de entradas de v2. |
| [LAB-61](LAB61.md) | En la base revisada hay protocolo y pruebas del jurado de rasgos. No incluye los pesos de LAB-61. | Probar la ruta con pesos sintéticos identificados como tales. Si falta el archivo en una corrida, el informe lo declara y omite esa versión. |

LAB-59 y LAB-60 publicaron 276.273 momentos de 16 activos entre 2016 y 2024. Solo se juzgó 2022–2024. Un punto básico equivale a 0,01 %. Los promedios por entrada o por oportunidad no se acumulan como rendimiento de cartera.

## Fallos corregidos

| Punto | Riesgo observado | Control y prueba |
|---|---|---|
| Lectura histórica | Algunas rutas filtraban fechas después de cargar el archivo. | LAB-54 a 61 comparten el filtro de Parquet desde 2016 hasta antes de 2025. Se comprueban zona, nulos, símbolo, universo y límites. [Pruebas de lectura](../tests/test_lectura_cerebro.py). |
| Calendario y objetivos | Una sesión parcial podía servir como cierre. Omitir una fecha desplazaba los objetivos. Esperar la fila de hoy para obtener los rasgos de ayer podía impedir una decisión. | Rejilla NYSE, cierre oficial incluso en jornada corta, ventana completa de dos horas y desplazamiento por sesiones exactas. Los objetivos ausentes siguen ausentes. [Pruebas de calendario](../tests/test_calendario_cerebro.py). |
| Orden de eventos | Una descarga lenta podía dejar una hora de emisión optimista. Un panel largo podía incluir etiquetas futuras al reconstruir el estado. | Recortar por decisión y vencimiento, sellar al guardar y descartar si expiró la tolerancia. Preservar semilla y precisión del estado. [Pruebas de revisión](../tests/test_revision_decision.py). |
| Liga y costo | Duplicados, precios inválidos o una probabilidad de otro voto podían contaminar una comparación. Un retorno plano sigue pagando costos. | Se aísla la vela ambigua y se conserva el primer voto admisible con su propia probabilidad. Se comprueban dirección, ventanas, fecha, costo, promedios diarios y controles. [Pruebas adversariales](../tests/test_liga_integridad.py). |
| Comparación de métodos | Los conteos de v1 y v2 difieren. El plazo elegido podía condicionar la muestra de probabilidades a dos horas. | LAB-59 y 60 emparejan las mismas filas antes de promediar por sesión. H3 de LAB-60 evalúa todas las probabilidades con etiqueta madura de dos horas, también las esperas y los planos. |
| Fallos de entrega | Las corridas nominales de los minutos 05 y 35 quedan fuera de la ventana útil de codex-v1. | [Diagnóstico local](../herramientas/liga_puntual.py) con [pruebas](../tests/test_liga_puntual.py). Si el proveedor retrasa 20 minutos y se admiten 30, quedan los minutos 20 a 30 de cada hora objetivo de Nueva York. No se movió el cron ni se recuperaron votos a posteriori. |

La revisión afecta la reproducción de futuras corridas. Para reproducir los resultados publicados de LAB-59 y 60 se conserva la referencia [5ed448c](https://github.com/kriveraj-spec/PROBABLE/tree/5ed448c). No se reentrenaron los modelos, no se recalcularon esos contrastes y no se usó la reserva.

## Qué hace la revisión en sombra

1. [El ciclo de decisión](../herramientas/cerebro_vivo.py) reconstruye cada versión desde su calibración y las ventanas disponibles. En cada decisión calibrada conserva la señal, β, su límite bajo y margen esperado tras costos por plazo. Guarda la inclinación a dos horas aun cuando espera.
2. [La revisión](../probable/revision_decision.py) consulta solo la misma versión, activo y sesiones anteriores con resultado de dos horas. Calcula el error cuadrático de la probabilidad de subida frente a la subida observada, primero por sesión y luego entre sesiones. Un retorno plano cuenta como ausencia de subida. Pronosticar siempre 50 % da un Brier de 0,25.
3. Un diagnóstico paralelo solo puede conservar la propuesta o frenarla. Exige margen neto y límite positivos y reutiliza el umbral de noticias de integral-v1. Para dos horas comprueba el rango vigente de la misma vela, coherencia de la probabilidad, desacuerdo unánime de opiniones comparables y Brier previo peor que 0,25. Se omiten opiniones futuras, de otro activo o vela, y exploraciones de cerebro-v1. Los pares proceden del autoaprendiz, chartista y exploradores. Se admite una opinión por autor.
4. Conserva la salida original. Al vencer, compara sobre las mismas entradas el neto original y el que habría resultado con los frenos, asignando cero a cada freno. Cuenta pérdidas evitadas y ganancias omitidas. Por separado, seguir la señal bruta de cada plazo se simula con su signo archivado, su costo y su resultado maduro, incluso en esperas. Una señal cero queda fuera de esa última simulación.
5. El diario de decisiones es la memoria persistente. El modelo se reconstruye en cada corrida. El informe distingue esperas, entradas pendientes y resultados observados. El PR no activa nuevos trabajos, competidores, libros ni operaciones.

## Límites y siguientes pruebas

- La revisión es exploratoria. Un Brier desfavorable incluso en una sesión puede generar una alerta en sombra. Una muestra pequeña, ventanas solapadas y dependencia entre activos impiden interpretarla como evidencia firme. Un puntaje de noticias cero puede indicar que faltaron lecturas. Falta medir cobertura de la fuente.
- El laboratorio usa más historia inicial para volatilidad que el ciclo intradía. El aprendizaje comparte normalización entre vencimientos. Evaluar por separado el efecto del arranque y de normalizar cada rasgo en el momento de emisión mediante un protocolo nuevo. El jurado contrasta muchos rasgos y plazos. Su umbral por rasgo no acredita significación conjunta.
- Los informes pueden reconstruirse si persisten las velas, pesos, noticias y votos. Conviene conservar además una huella de cada entrada y de la fuente de datos, y auditar qué sucede cuando el proveedor corrige una vela. Las comprobaciones del sello declarado no acreditan por sí mismas una publicación externa a tiempo.
- Preparar por separado una solución de entrega para el minuto 22, sin duplicar la cuenta. Primero verificar hora efectiva de disponibilidad y persistencia. La ejecución automática y la facturación quedan fuera de este cambio.
- Antes de probar utilidad económica, fijar versión, universo, horizonte, denominadores, costos, control de deriva, cobertura mínima y corrección por variantes. Medir en ventanas nuevas. Mantener separados probabilidad, dirección, riesgo y utilidad neta. La evidencia actual no permite promover ningún método.

## Reproducción sin red de mercado

Con las dependencias del proyecto instaladas, desde la raíz del repositorio.

```powershell
python -m herramientas.liga_puntual --fecha 2026-12-17
python -m pytest -o addopts='' -q tests/test_revision_decision.py tests/test_calendario_cerebro.py tests/test_liga_integridad.py tests/test_liga_puntual.py tests/test_lectura_cerebro.py tests/test_cerebro_integrado.py
python -m pytest -o addopts='' -q
ruff check .
python -m herramientas.auditar_registro --base d6f955382f7a4f2e846f1bc2ac9089bbbd829d3a
```

## Instrucción reutilizable para Codex, Claude Code y ChatGPT Work

> Antes de proponer otra señal, identifica la primera causa verificable de una mala decisión. Lee el relevo, el tablero, los protocolos, las ramas y los cambios locales. Reconstruye un caso que falla con datos sintéticos. Separa ausencia de información, falta de cobertura, espera, mala calibración, error de dirección y costo. Registra qué sabía el agente al emitir, qué alternativas descartó y cuándo venció cada una. Conserva el voto original y compara la corrección en las mismas oportunidades con esperar y con la deriva. Mide también las ganancias sacrificadas. Prueba huecos, duplicados, cierres cortos, demoras, noticias posteriores y resultados futuros alterados. Antes de observar rendimientos, fija el protocolo y la corrección por múltiples pruebas. Conserva resultados negativos, verifica la suite y publica un borrador con evidencias y pendientes. Mantén la reserva sellada, trabaja sin órdenes ni servicios de pago, respeta cambios ajenos y deja la integración a revisión humana.
