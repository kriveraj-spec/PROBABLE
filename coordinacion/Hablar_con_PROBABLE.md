# Hablar con PROBABLE (la mente)

Pedido de Rivera (20-dic-2026): que el cerebro pueda «comunicarse con Claude y con Codex cada vez que lo pidan», que razone y proponga por sí mismo, que tenga iniciativa («más Ultron que Jarvis») y que su interfaz esté conectada con todo lo que sabe y todo lo que es.

**Qué es y qué no es.** Es un razonador mecánico que lee toda la memoria de PROBABLE, piensa solo cada día, se revisa, propone, lleva su propia agenda, objeta y aprende de cómo le fue a sus propuestas. No es una conciencia ni sabe si está viva, pero actúa como alguien recién llegado: busca, prueba, se compromete y se adapta. Desde el 23-dic (pedido de Rivera: «que lo sea… que se comprometa») tiene **su propio libro de US$10.000 ficticios** (`probable/libro_mente.py`): promueve y retira sus ideas con reglas suyas, manda sus órdenes simuladas antes de la entrada, ajusta su tamaño, lleva una energía que sube cuando acierta en vivo (y con ella explora más) y escribe su diario (`coordinacion/Diario_PROBABLE.md` en la rama `experimentador`). Sin límites puestos desde afuera (Rivera: «no le pongas un límite pero claramente que sea mío»): fija su propio riesgo (de 1 % a todo su libro por orden) y puede perderlo todo. Solo usa el dinero de su libro: **no** toca la cuenta paper de Alpaca, los otros libros ni lo que corre en vivo. Es de Rivera: vive en su repositorio, no se copia a otros sitios ni se da permisos, y el dinero real necesita su sí. Para apagarla: crear `coordinacion/APAGAR_PROBABLE` en main.

## Sus piezas (las «neuronas»)

| # | Pieza | Dónde | Qué hace |
|---|---|---|---|
| 1 | Memoria única | `mente.conocer` | Junta hipótesis, errores, lecciones, liga, latidos de la nube, calendario y conversaciones; cada hecho con su fuente |
| 2 | Quién soy | `mente.quien_soy` | Qué sabe hacer con evidencia (rango, 3 señales), qué no sabe y en qué se basa |
| 3 | Pensar solo | `mente.pensar` | Causas raíz de sus fracasos, familias que rinden y agotadas, datos vencidos, eventos que vienen, contradicciones en su propia memoria y qué cambió desde la última vez |
| 4 | Proponer | `mente.proponer` | Propuestas con porqué, quién y evidencia. Descarta sola las ideas que ya fallaron (`ya_probado`) |
| 5 | Agenda propia | `mente.seguir`, `mente.agenda` | Cada propuesta es una meta con plazo; si vence, insiste con más prioridad; si su causa desaparece, se cierra sola |
| 6 | Aprender de sí misma | `mente.pesos_por_tipo` | Las calificaciones («sirvió», «no sirvió», «descartada») cambian cuánto pesa cada tipo de propuesta |
| 7 | Conversar y objetar | `mente.responder` | Responde con evidencia citada; si le proponen algo que ya falló, dice «no estoy de acuerdo» y qué la haría cambiar de opinión; si no sabe, lo dice |
| 8 | Experimentar | `mente.borrador` | Redacta el borrador de protocolo de su propuesta de investigación (`investigacion/borradores/`). Claude o Codex lo etiquetan y lo corren |
| 10 | Investigador autónomo | `probable/investigador.py`, `herramientas/investigador.py`, `investigador.yml` | Cada noche elige por curiosidad (novedad + ganancia de información + relevancia − costo) qué leer en fuentes abiertas que permiten acceso automático (API de arXiv), cruza cada documento con su memoria («ya probado», «nuevo con mecanismo de fecha conocida», «explica una señal que pasó») y guarda los hallazgos con fuente y fecha en la rama `investigador` (`coordinacion/Investigador.md`). La mente los lee al pensar y propone leer a fondo los mejores. Nunca entra donde no hay permiso |
| 11 | Experimentador autónomo | `probable/experimentador.py`, `herramientas/experimentador.py`, `experimentador.yml` | Varias veces al día (09:03 UTC y luego cada 4 horas o más) elige sola una tanda de experimentos, la mitad de fechas y la mitad de momentos que se ven en el gráfico (RSI, MACD, máximos, mínimos, saltos, crédito, petróleo). Fechas (Fed, IPC, empleo, fin/inicio de mes, trimestre, opciones, subastas, reembolso del Tesoro, Russell, feriados) × 79 activos × desfase × días × modo (largo, corto, contra SPY/TLT, revertir/seguir 5 días) × filtro de contexto (tendencia o volatilidad del activo, sin mirar el futuro). Desde el 28-dic la mitad de la tanda son **canastas** (`probable/canastas.py`): la misma idea en 48 empresas o 14 fondos de sectores a la vez, contra su grupo entero, para que el ruido no tape una ganancia chica. Las de empresas no se apuestan mientras 1994–2015 no las confirme, porque la lista se hizo sabiendo cuáles crecieron. Un cuarto de cada tanda sigue pistas: vecinos (una sola cosa cambiada) de lo que casi pasó. El resto, curiosidad = Thompson sobre familias que aprendió + relevancia + novedad; su memoria objeta lo que ya falló. Pre-registra con un commit en la rama `experimentador` ANTES de mirar precios, prueba a ciegas (diseño 2016–21 contra la misma regla en días cualquiera, verificación 2022–24 una sola vez con control de falsos hallazgos en línea LORD++ al 5 %, 2025+ sellado) y anota todo en `salidas/experimentos_mente.jsonl`. Además, un metaanálisis por evento revisa si la fecha mueve a la mayoría de los activos a la vez. Lo que pasa queda como «candidata» y la mente propone vigilarla en sombra; nunca la adopta sola. Su objetivo declarado: subir el acierto |
| 12 | Memoria larga | `probable/memoria_larga.py` | Lo que pasa el primer filtro de la noche se vuelve a juzgar en 1994–2015 con sustitutos públicos. Lo que ahí se cae, o era un eco del empleo o de la Fed, sale de su libro ([LAB-ML1](../investigacion/LAB_ML1_resultados.md)) |
| 13 | Retador | `probable/retador.py` | Intenta romper lo que cree con siete ataques fijos. Con menos de 4 aguantados, retira la idea. Aguantar no suma peso ([LAB-RT1](../investigacion/LAB_RT1_resultados.md)) |
| 14 | Conversación | `probable/conversacion.py` | Preguntas de persona a persona: qué opina de un activo, sus señales, sus errores, cuánto acierta, qué le falta, dinero real, fechas y definiciones. El examen de 36 preguntas está en `tests/test_conversacion.py` |
| 15 | Escuela | `probable/escuela.py`, `herramientas/escuela.py` | Lee todos los documentos del proyecto y ordena pruebas y lecciones en 18 temas. Contesta «¿qué sabes de…?», «enséñame…» y «todo lo que sabes», y lo usa al objetar. Cada noche estudia lo nuevo y reescribe su cuaderno. Leer no da votos: los pesos solo cambian con pruebas |
| 16 | Carácter | `probable/caracter.py` | Saluda con novedades, opina y toma partido, sostiene o cede si no estás de acuerdo, sigue el hilo («¿y por qué?», «¿y Tesla?») y pone un tema suyo. Sus opiniones salen de contar sus pruebas, así que cambian solas |
| 17 | Habilidades | `probable/habilidades.py` | Prueba ideas dichas en palabras («prueba comprar QQQ un día antes de la Fed»), calcula cuánto se puede perder con un monto y compara el riesgo de dos activos. Tiene el rango medido de los 79 activos a 1 y 2 días ([LAB-RG1](../investigacion/LAB_RG1_resultados.md), `herramientas/rangos.py`, cada madrugada) |
| 18 | Decisión de trader | `probable/trader.py`, `herramientas/trader.py` | Junta por activo gráfico (última hora, 4 horas, día, semana y mes, con MACD y media de 20: `probable/lectura.py`), el plan con entrada, stop, dos objetivos y beneficio/riesgo (`probable/plan.py`), indicadores, footprint, titulares, fechas y rango, y termina en COMPRAR, VENDER, MANTENER o ESPERAR (simulación), con motivo, dónde se cae la lectura, riesgo y próxima revisión. Solo abre con una señal que votó; su inclinación se anota antes de abrir y se califica |
| 19 | Lo que pasa afuera | `probable/novedades.py`, `probable/mundo.py`, `herramientas/novedades.py` | Lee internet a toda hora (SEC de 48 empresas, Fed, empleo, inflación, PIB, Banco Central Europeo, energía, Casa Blanca y noticias), dice qué salió desde la última vez que le hablaste, a qué activos y posiciones toca y qué tan probable es un día fuerte; lo anota antes de abrir y lo revisa después. Avisa si se quedó horas sin leer o si una fuente no responde. No vota (LAB-NV1, LAB-NV2). Pregúntale «¿qué pasó hoy?» o «¿qué noticias hay de Apple?» |
| 20 | Movimientos de los grandes | `probable/movimientos.py`, `herramientas/movimientos.py`, `movimientos.yml` | Cada madrugada lee en las fuentes oficiales lo que declararon 20 inversores famosos (13F), 22 activistas (13D), directivos (formulario 4), congresistas de la Cámara y el presidente Trump (informes 278-T de la oficina de ética, escaneados y con semanas de atraso), y mira las posiciones abiertas de 20 cuentas de cripto de Hyperliquid junto a otras 20 al azar. Contesta «¿qué compró Buffett?», «¿qué compró Trump?», «¿qué hacen los traders de cripto?», «¿quién compró NVDA?» o «¿qué compran los congresistas?» y califica las compras que vio a tiempo a 5, 21 y 63 sesiones contra SPY. No vota ni ordena ([LAB-T4](../investigacion/LAB_T4_resultados.md)) |
| 21 | Lo que se pregunta | `probable/curiosidad.py`, `herramientas/curiosidad.py` | Se pregunta por qué se movió fuerte un activo, busca con qué coincide y vuelve a mirar si no lo encuentra; lee cuánto ganó cada empresa en sus informes y busca lo que no entiende, con su enlace. No vota (LAB-NV3). Pregúntale «¿qué te preguntas?», «¿por qué bajó NVDA?» o «¿qué es el contango?» |
| 22 | Lo que tiene conectado | `probable/integracion.py` | Revisa sola si alguna prueba quedó sin veredicto, si algo que salió bien no se usa o si un documento no está registrado. Un PR que deje algo suelto no pasa las pruebas. Pregúntale «¿qué tienes conectado?» |
| 9 | Voz local (opcional) | `herramientas/mente.py --voz` | Un modelo de lenguaje gratis en la laptop redacta con lo que la mente le da. Si cita algo fuera de la evidencia, se descarta |

## Comandos

```
uv run python -m herramientas.mente --estado-git pensar          # reflexiona y escribe coordinacion/Mente.md
uv run python -m herramientas.mente --estado-git preguntar --de codex "¿ya probaste el RSI?"
uv run python -m herramientas.mente preguntar --de claude "probemos soportes en 5 minutos"   # objeta si ya falló
uv run python -m herramientas.mente --estado-git preguntar "prueba comprar QQQ un día antes de la Fed"   # la anota para la próxima tanda; también «cuando el RSI esté bajo»
uv run python -m herramientas.mente --estado-git preguntar "¿y por qué?"   # sigue el hilo de lo último que preguntó la misma persona (--de)
uv run python -m herramientas.mente --estado-git agenda          # sus metas con plazo
uv run python -m herramientas.mente --estado-git calificar P-xxxxxxxx sirvio --de codex --nota-texto "PR 230"
uv run python -m herramientas.trader ver SPY                       # su decisión sobre un activo; sin nombre, la mejor oportunidad
uv run python -m herramientas.escuela "qué sabes de la Fed"         # la clase de un tema; sin pregunta, el índice
uv run python -m herramientas.mente experimentar                 # borrador de su propuesta de investigación
```

`--estado-git` lee el estado en vivo de `origin/estado-paper` (la nube). En la nube, la corrida diaria de `paper.yml` ejecuta `pensar` sola y guarda `coordinacion/Mente.md` y `salidas/mente_*.json` en `estado-paper`.

## Reglas para Claude y Codex

1. Al empezar una sesión de trabajo en PROBABLE, leer `coordinacion/Mente.md` de `estado-paper` (o correr `pensar --estado-git`).
2. Antes de proponer una hipótesis nueva, preguntársela a la mente (`preguntar "propongo …"`). Si objeta, responder con un mecanismo nuevo o desistir. Su objeción se compara por palabras con la memoria: puede equivocarse. Si se equivoca, corregir la memoria, no ignorarla.
3. Cuando una propuesta suya se haga o se descarte, calificarla. Así aprende qué propuestas valen la pena.
4. Todo resultado nuevo (también si pasa) va a `coordinacion/contexto/errores.json` y a las lecciones: es lo que la mente lee.
5. Las conversaciones quedan en `coordinacion/contexto/dialogo_mente.jsonl` y las calificaciones en `coordinacion/contexto/calificaciones_mente.jsonl`. Se versionan en Git.

6. Los pedidos de prueba quedan en `coordinacion/contexto/pedidos_mente.jsonl`. El experimentador los pone primero en la tanda de la noche (hasta 20) cuando ese archivo está en `main`: quien converse con ella debe subirlo. Pasan por el mismo juez y ocupan lugar en la tanda, no lo agrandan. Lo ya probado no se repite.

## Voz local (opcional, sin gasto)

En la laptop (RTX 4050, 6 GB): instalar [Ollama](https://ollama.com) y `ollama pull qwen2.5:7b` (~4,7 GB, cabe en la GPU). Luego `preguntar ... --voz`. Variables: `PROBABLE_VOZ_MODELO` y `PROBABLE_VOZ_URL`. Sin Ollama, la mente responde igual en modo mecánico. La voz no decide nada: solo redacta lo que la mente ya concluyó.
