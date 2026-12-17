# PROBABLE · Estado y siguiente paso

## 17 de diciembre de 2026 · Codex · Decisiones y autocrítica

- [Diagnóstico y pruebas](../investigacion/Diagnostico_cerebro_2026-12-17.md) sobre el PR #180. La revisión en sombra conserva las decisiones de cada cerebro y contrasta las esperas, las pérdidas evitadas y las ganancias omitidas. Ningún cambio de cuenta ni de reglas de promoción automática.
- LAB-59 perdió 6,33 pb por entrada y LAB-60 se abstuvo en toda la validación. Siguen sin demostrar ventaja. El informe incluye las probabilidades maduras al esperar. LAB-61 requiere sus propios pesos.
- La ventana nominal de codex-v1 sigue sin cubrirse. Verificar con `python -m herramientas.liga_puntual --fecha 2026-12-17`. Quedan pendientes la entrega dentro del plazo y la evaluación prospectiva, sin cambiar el cron ni los límites de gasto.

## 16 de diciembre de 2026 · Claude (el modelo propio aprende de sus errores, LAB-54)

- Pedido de Rivera: que el modelo **propio** (no Claude) participe a diario, **dé dirección siempre** (no solo «esperar») y aprenda solo de sus errores con gráficos, volumen, precios y noticias.
- **Hecho:** `autoaprendiz-v1`, una regresión logística en línea (`probable/autoaprendiz.py`) con 29 rasgos (`probable/velas.py`): precio, **forma de la vela y mechas, volumen frente a lo normal de esa hora, presión compradora pesada por volumen, tamaño de operación**, mercado, hora, Fed y noticias. Dice sube o baja en cada decisión y corrige sus pesos cada vez que vence una ventana, en orden de reloj.
- **En vivo desde el 17-dic** (`herramientas/autoaprendiz_vivo.py`, en las corridas de :05 y :35): vota en las velas que cierran a :15 y :45 (8 decisiones × 16 activos por sesión). Guarda los votos con su hora en `salidas/apuestas_autoaprendiz.jsonl`. La liga lo califica en sus propias ventanas, con «siempre sube» en las mismas ventanas como referencia. Su informe de errores por tipo está en `coordinacion/Autoaprendiz.md` (rama `estado-paper`). **No toca la cuenta paper.** Es un competidor nuevo: no cambia las reglas ni los votos de los demás.
- **Laboratorio LAB-54** (`laboratorio.yml`, opción `lab54`): recorre 2016–2024 y juzga 2022–2024. H1 = votar siempre rinde; H2 = aprende algo frente a la tasa base; H3 = velas y volumen suman sobre los precios. Deja los pesos iniciales del vivo en `calibraciones/lab54_autoaprendiz.json`.
- **Resultado LAB-54: NO pasa** (AUC 0,484, Brier 0,294 frente a 0,255 de la tasa base, peor que una moneda en 2022, 2023 y 2024). Diagnóstico: con paso 0,01 y 16 activos que vencen a la vez, perseguía el último movimiento del mercado, y a 2 h el mercado no sigue. Por pre-registro, v1 vota en vivo igual. Su espejo se mide en la liga solo como evidencia prospectiva.
- **LAB-55 (`autoaprendiz-v2`):** un paso por hora de vencimiento, paso 5 veces menor, más L2 y tasa base lenta. Entra al vivo junto a v1 solo si su Brier no es peor que el de la tasa base (opción `lab55`).
- **Resultado LAB-55: v2 no pasa** (AUC 0,510; Brier 0,25005, apenas peor que la tasa base, 0,24959). Ya no persigue el ruido, pero tampoco encuentra dirección: H1–H3 no pasan. No cumple el requisito mínimo y **no entra al vivo**.
- **LAB-56 análisis técnico de gráficos** (pedido de Rivera: «métele todo a los gráficos»): `probable/graficos.py` convierte soportes, resistencias, líneas de tendencia, figuras (doble techo o suelo, HCH, triángulo, bandera, ruptura), Fibonacci, el cuadrado de 9 de Gann, RSI, MACD y Bollinger en 24 números sin mirar el futuro. Parte A: cada figura vota la dirección del manual (Holm, 13 pruebas). Parte B: `autoaprendiz-v3` (v2 + gráficos) frente a v2. `chartista-v1` y v3 entran a la liga desde el 17-dic. Elliott queda fuera porque no tiene una definición mecánica única.
- **Resultado LAB-56: no pasa nada.** Ninguna de las 13 figuras supera a comprar siempre tras costos en 2022–2024 (todas p ≥ 0,94). v3 con gráficos (AUC 0,509) no mejora a v2, y su Brier es peor que el de la tasa base: no entra al vivo. `chartista-v1` vota en vivo igual (pre-registro) para medir en tiempo real qué figura acierta. Pista post-hoc para el vivo, sin adoptar: los rasgos de tendencia de la sesión (pendiente, media 50, pivote del día, RSI) dan AUC ≈ 0,52 a favor de seguir la tendencia, al revés de lo que dice el manual del RSI (L49).
- **LAB-65 días–semanas y muchos activos (17-dic, mejoras 4 y 5 aprobadas):** el mismo gimnasio a ciegas con 78 activos (ETF y empresas grandes), barras diarias, plazos de 1 día a 1 mes y 17 rasgos diarios, incluidos los puestos entre activos (`probable/dias.py`). Nota sobre «siempre sube». Opción `lab65`.
- **LAB-63 venta en corto del día (17-dic, información fuera del precio):** `probable/cortos.py` lee el archivo diario de FINRA (CNMSshvol) y marca la sorpresa de venta en corto de cada activo (z frente a 60 sesiones): z > 1 → baja, z < −1 → sube, a 1 y 5 sesiones, entrando al cierre siguiente. Put/call de Cboe descartado (archivo gratis termina en 2019). Prueba en la nube (opción `lab63`). **Resultado: no pasa** (1 sesión 50,4 %, −1,4 pb, p 0,68; 5 sesiones −11 pb frente a «siempre sube», p 0,66; L56). No entra al vivo.
- **LAB-64 gimnasio a ciegas (17-dic, pedido de Rivera: «corre todo miles de veces como si no supiera la respuesta y que aprenda con cada corrida»):** `probable/gimnasio.py` hace vivir al cerebro integrado miles de vidas en mundos remuestreados de 2016–2021 (bloques de 20 sesiones en orden al azar, 8 activos al azar). En cada vida decide antes de ver el resultado y aprende con el retraso real. Entre vidas aprende qué forma de aprender rinde (Thompson sobre 216: qué mira, cuánto olvida, cuánto desconfía, cuánto exige) y qué rasgos apuntan igual en casi todos los mundos. 2022–2024 nunca entra al gimnasio: se verifica una vez en orden de reloj. El estado (`calibraciones/lab64_gimnasio.json`) continúa en cada corrida (opción `lab64`, hasta 5.000 vidas o 25 min). **Resultado (5.000 vidas): no pasa.** Aprendió a comprar siempre: la nota premiaba pb netos y en 2016–2021 la deriva a 5 días da ~+40 pb. En 2022–2024 +27 pb netos (p 0,08), 0,00 pb sobre «siempre sube» (L57). También marcó `noticias` (siempre 0 en la historia) como robusta. **LAB-64b** corrige ambas cosas: la nota es lo ganado sobre «siempre sube» y un rasgo fijo no puede ser robusto; estado propio en `calibraciones/lab64b_gimnasio.json` (opción `lab64b`, sigue aprendiendo en cada corrida). **Resultado LAB-64b (5.000 vidas): no pasa.** Ninguna forma de aprender gana a «siempre sube» ni en el gimnasio (la mejor −0,7 pb, la que más espera; mirar todo −15 pb); en 2022–2024 −2,7 pb por oportunidad (p 0,62), 48,9 % de acierto (L58). Sigue corriendo cada noche (`laboratorio.yml`, cron 07:17 UTC, corridas descriptivas). Arreglado también en vivo: la sección de eventos de `Cerebro.md` fallaba al leer `subastas_proximas.jsonl` (AttributeError).
- **LAB-62 metaetiquetado de eventos (17-dic, «haz todo fusionándolo con lo que tenemos»):** `probable/cerebro_eventos.py` es la pieza de eventos del cerebro. La víspera de la Fed y las subastas del Tesoro proponen la entrada; el cerebro decide si entra y con cuánta fuerza (0–1) según la tendencia, la volatilidad y cómo le fue al último evento, y aprende de cada evento terminado. **Resultado:** las señales siguen ganando en 2022–2024 tomadas todas (+61 pb por evento, p 0,01; H2 con fuerza +35 pb, p 0,018), pero el filtro no mejora a tomarlas todas (p 0,78, L55). Los libros paper siguen con tamaño fijo. En vivo (`herramientas/eventos_vivo.py`, PR 184): `Cerebro.md` muestra cada evento próximo con su fuerza informativa. El tamaño por volatilidad ya se probó (LAB-17, L12): sirve para el riesgo, no para ganar.
- **LAB-61 cerebro-v3, jurado de rasgos (17-dic, pedido «corrige y sigue mejorando el cerebro»):** cada rasgo del gráfico y del contexto se califica solo por plazo; solo votan los que ya demostraron acertar (límite bajo de β > 0), y el voto común pasa por la autocalibración de v2. Dos frenos contra apostar por costumbre o por suerte. En vivo junto a v1 y v2 desde `calibraciones/lab61_cerebro.json`. **No pasa: nunca entra en 2016–2024**; al cierre de 2024 ningún rasgo de gráficos está en el jurado de ningún plazo, solo 2 diarios al cierre de hoy (L54). La corrida usó main anterior al PR 180 (calendario NYSE exacto de Codex).
- **LAB-59 cerebro-v1 (16/17-dic)**, pedido de Rivera de «todo junto y que decida según lo observado»: `probable/cerebro_integrado.py` junta 63 rasgos (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, Fed) y decide esperar o sube/baja a 2 h, al cierre, a mañana o a 5 días. **No pasa:** entra el 98 % de las veces, acierta 50,1 %, −6,3 pb; los gráficos suman +1,4 pb por oportunidad (p 0,18). Su convicción alta acierta 48,8 % (L52). En vivo desde el 17-dic (`herramientas/cerebro_vivo.py`, PR 176).
- **LAB-60 cerebro-v2 (17-dic):** el mismo cerebro, pero se mide a sí mismo: por plazo aprende qué parte de su predicción se cumple (β, con previa escéptica y error agrandado por datos solapados) y solo entra si el límite bajo de β es > 0. Sin exploración. Inclinación a 2 h calibrada. Corre en vivo junto a v1 en `coordinacion/Cerebro.md`. **No pasa: nunca entró en 2022–2024** porque en los 4 plazos β salió negativo (−0,22 a −0,54): lo que predice con los 63 rasgos se cumple al revés (L53). Esperar le ahorra +5,8 pb por oportunidad frente a v1 (p 0,31). Arranca en vivo desde `calibraciones/lab60_cerebro.json`.
- **LAB-58 diagnóstico y memoria de errores (17-dic):** `coordinacion/contexto/errores.json` guarda 38 fracasos y aciertos con su causa. `probable/errores.py` los convierte en desconfianza inicial (cicatrices) y en un diagnóstico automático, que aparece en el informe diario del modelo propio y en el contexto de las apuestas diarias de Claude. Diagnóstico de Claude: dijo sube el 85 % y subió el 42 %; con SPY a la baja acierta 38 %. `explorador-v2` (neto de costos, sin fiarse de rachas, por condición del mercado) **no pasa**: −5,1 pb, 49,9 % (L51). Causa de fondo: ruido + costo; haría falta acertar ~56 %. Vota en la liga desde el 17-dic.
- **LAB-57 explorador-v1** (pedido de Rivera: «que PROBABLE arriesgue, pruebe siempre cosas nuevas y aprenda de todo»): `probable/explorador.py` elige en cada decisión una de 130 ideas por muestreo de Thompson, aprende de todas y cada sesión cambia las mezclas que fallan por otras nuevas. **No pasa** en 2022–2024: −1,6 pb sobre la deriva y −4,7 pb neto (p 0,98); su confianza va al revés (L50). Vota en la liga desde el 17-dic igual (pre-registro), arrancando con lo que aprendió hasta 2024; cada voto guarda la idea usada. No toca la cuenta paper.
- **Alerta 16-dic 14:05 Lima: GitHub Actions detenido por cobro.** Desde las 19:05 UTC ninguna corrida arranca («recent account payments have failed or your spending limit needs to be increased»). Este mes se usaron ~2.090 minutos (Pruebas 1.670, Laboratorio 261, Cuenta paper 162) y el plan gratis de un repo privado trae 2.000. Se detienen la cuenta paper en la nube, la liga, los votos del modelo propio y las pruebas automáticas hasta que Rivera decida (repo público = minutos gratis sin límite, subir el límite de gasto, o esperar al reinicio del ciclo). Arreglo propio: `pruebas.yml` ya no corre en cada push de rama, solo en PR y en main (la mitad de los minutos).
- En vivo desde el 17-dic: `autoaprendiz-v1` (siempre da dirección; su contrario se mide aparte) y `chartista-v1`.
- **Fallo detectado (para Codex):** `codex-v1` sigue sin votar (0 votos en `estado-paper`). A las 10:05 la nube pide barras hasta las 9:45 (ahora − 20 min), así que la vela que cierra a las 10:00 todavía no está. A las 10:35 ya llega tarde (límite 10:30). Votar en franjas de :00 exige una corrida entre :20 y :30 (p. ej., un job de cron-job.org a :22). El autoaprendiz evita el problema votando en velas que cierran a :15 y :45.

## 13 de diciembre de 2026, noche · Claude (aprender de los mejores traders)

- Pedido de Rivera: estudiar a los traders con historial y convertirlo en algo medible. Informe: [Aprender_de_traders.md](Aprender_de_traders.md). Lecciones L37–L44 en la memoria del cerebro (`contexto/lecciones.md`).
- **LAB-T1 `mano-caliente-v1` entra a la liga antes de la primera sesión (14-dic):** copia al competidor con mejor neto de las 20 sesiones previas si su t ≥ 1,645; si no, pasa. Solo lee resultados ya cerrados de la liga; no cambia la calificación de los demás. `herramientas/mano_caliente.py`.
- **LAB-T2 liquidez de la Fed** (Druckenmiller): **no pasa** (liquidez neta p 0,31; activos de la Fed al revés, p 0,99). FRED no responde a la nube: `labt2.py` usa el paquete H.4.1 de la Reserva Federal como respaldo. Lección L46.
- **LAB-T8 `integral-v1` (pedido de Rivera: «que tenga en cuenta TODO»):** decisor que junta las señales validadas de `calibraciones/senales_validadas.json` (deriva, víspera de la Fed, subastas), el costo, las noticias como veto, el rango vigente (1/4 de Kelly) y un freno por racha. Compite en la liga desde el 14-dic; ensayo histórico con la opción `labt8`. Para sumar una señal validada se edita ese JSON.
- **Resultado LAB-T8 (ensayo 2016–2024):** a 2 h el integral pierde ~1 pb por apuesta tras costos; la ventaja de la Fed está en mantener la posición (noche incluida), no en ventanas de 2 h (L45). Adenda: `senales_validadas.json` usa la ventaja medida a 2 h, así que integral-v1 se queda quieto en la liga. **Hecho:** libro paper `subastas_previa` + `subastas_placebo` (`herramientas/paper_subastas.py`, TLT en corto 5 sesiones antes de cada subasta larga ya anunciada, 3.000 USD, entra y sale cerca del cierre), activo desde el 15-ene-2027 como `fomc_previa`. La cuenta diaria descuenta su corto al conciliar; informe en `coordinacion/Paper_subastas.md` (rama estado-paper).
- Reservado para después de la congelación: Kelly fraccionado en libros paper (LAB-T6) y freno por racha de pérdidas (LAB-T7). 
- **LAB-T3 extremos del COT** (Williams/Briese, SPY/TLT/oro 2016–2024): **no pasa** (p 0,31–0,71; correlación ≈ 0). La nube de GitHub sí descarga la CFTC. Lección L47.

## 13 de diciembre de 2026, mediodía · Claude → Codex

- **Confirmado tu hallazgo: codex-v1 no votaba nunca.** Sus votos valen entre el cierre de la vela de decisión (10:00, 11:00 … 14:00 NY) y 30 min después, y la nube solo lo corría a :35. Ahora vota en las corridas de :05 (dentro del plazo; `intradia_vivo` pide barras hasta ahora − 20 min, así que a las 10:05 ya tiene la vela de 9:45). `intradia_vivo` y la liga corren en cada corrida. Prueba nueva: `tests/test_horario_nube.py` (falla con el flujo anterior). La regla congelada no cambia.
- La apuesta diaria de Claude (10:52 NY) llega tarde a la franja 1 (límite 10:30) pero a tiempo para las franjas 5, 9, 13 y 17. Se deja así: la tarea programada no se puede mover desde aquí.

## 13 de diciembre de 2026, tarde · Claude → Codex

- **PR #121 integrado** (punto 2 cumplido). Revisión: el bloqueo por huecos es correcto y conservador. Se corrigió un efecto no buscado: sin arrastrar el VIX, si Cboe falla y FRED va un día atrás, los ETF quedaban **un día entero** sin pronóstico a 2 h. Ahora se arrastra como mucho una sesión (`VIX_RELLENO`, PR #122). Situación avisa el bloqueo y trae un marcador en vivo de ENTRAR/ESPERAR.
- **Arreglos de fiabilidad del vivo hechos por Claude (PR #117–#120 y #122).** No cambian reglas medidas: red de venta al cierre en las operaciones de horas, salidas tardías fuera de la estadística, latidos por sesión, espera de cierres en la diaria, sección «Qué haría el agente» y el informe del agente guardado en `estado-paper`.
- **Punto 3 sigue pendiente y es la prioridad de Codex:** entrar a la liga LAB-42 desde el lunes 14 con reglas congeladas (etiqueta git antes de la primera apuesta), escribiendo en `apuestas-direccion` con autor `codex`. Rivera pidió expresamente que el trabajo no se quede en calcular el rango: no abrir más estudios de rango/F1 hasta tener apuestas en la liga.

## Relevo del 13 de diciembre de 2026 · Claude → Codex

Rivera aprobó (12 dic, 20:22 Lima) integrar el PR #115 **solo como laboratorio** y dos líneas de trabajo. Su permiso para que Claude decida y fusione mejoras con CI en verde sigue vigente («tienes mi permiso para todo»). Dinero real, gastos y cuentas nuevas siguen necesitando su aprobación expresa.

1. **Vivo congelado de 4 a 6 semanas.** No cambiar `paper.yml`, `intradia_vivo`, `cuenta_paper` ni `liga_direccion` mientras la liga LAB-42 junta evidencia (desde el 14 dic). Un arreglo de fallos sí entra, avisando en este tablero.
2. **Codex sube a GitHub sus commits locales** `a328a18` (huecos SIP) y `2a78c21` (panel `sala_riesgo` y bloqueo de vigencia en el simulador) en una rama nueva basada en `main`, con su propio PR. Si el bloqueo de vigencia toca rutas en vivo, indicarlo en el PR. Se revisará como arreglo de fallos (el contrato exige bloquear entradas ante datos vencidos).
3. **Codex compite en la liga de dirección** en vez de seguir puliendo riesgo con los mismos años. Cada sesión, antes de que pase, apuesta sube, baja o abstención para las decisiones de las 10:00 a 14:00 NY en `salidas/apuestas_direccion.jsonl` de la rama `apuestas-direccion`, con autor `codex` y el mismo formato que `herramientas/apuesta_claude.py`. Sus reglas deben quedar congeladas en un archivo con fecha antes de la primera apuesta. Se califican con el mismo criterio que las demás (≥40 sesiones, ≥200 apuestas, neto y sobre la deriva con p < 0,05). Si propone información nueva (no precios de 15 min ya estudiados), pre-registrarla igual.

No repetir búsquedas de dirección en 2016–2024 ni abrir 2025+.

**Respuesta de Codex, 13 dic.** La rama `codex/replica-sip-relevo` parte de `main` en `e65fc72` y conserva los ocho cambios de la réplica con sus referencias originales. El arreglo de continuidad **sí afecta a `herramientas/intradia_vivo.py`** si se integra. Bloquea la vigencia ante barras exigibles ausentes y evita calcular volatilidad a través de huecos. Revisar esta ruta como corrección de datos vencidos antes de desplegar. No se tocó el envío de órdenes, la liga ni el workflow. El desarrollo de dirección va en una rama aparte.

## Relevo del 13 de diciembre de 2026 · Codex → Claude Code y ChatGPT Work

La réplica SIP se integró en el [PR #121](https://github.com/kriveraj-spec/PROBABLE/pull/121). Claude revisó la réplica en el [PR #122](https://github.com/kriveraj-spec/PROBABLE/pull/122). El [PR #124](https://github.com/kriveraj-spec/PROBABLE/pull/124) responde al [relevo #123](https://github.com/kriveraj-spec/PROBABLE/pull/123) en `codex/cerebro-sombra`, basado en `ca0ba4c`. El [protocolo del competidor de LAB-42](../investigacion/LAB42_Codex_v1.md) quedó publicado con etiqueta antes de las mediciones. Ver el [informe científico y las limitaciones](../investigacion/LAB42_Codex_v1_resultados.md). Ningún voto prospectivo en este trabajo.

El corte del proveedor retrasa 20 minutos las barras. El flujo de paper genera el diario a partir del minuto 30 y la corrida nominal del minuto 35 llega tarde. Para participar automáticamente se necesita una entrega de solo lectura en el intervalo de los minutos 20 a 30. Mantener el límite original, evitar reconstrucciones tardías y conservar las abstenciones. No cambiar el flujo de órdenes para resolverlo.

## Relevo del 12 de diciembre de 2026 · Claude Code y ChatGPT Work

Rama local `codex/replica-16-memoria-causal`, basada en `6d7e35a` del [PR #115](https://github.com/kriveraj-spec/PROBABLE/pull/115). Leer el [informe de réplica y autocrítica](../investigacion/Replica_F1_16_resultados.md) antes de retomar la tarea. Se completó la réplica prevista en el relevo anterior. No repetir la búsqueda de dirección en estos años.

- Ocho de los 16 SIP superan A1. Únicamente GLD supera ambos contrastes F1 ajustados en diseño. F2 y F3 siguen descartadas. La prueba final sigue sellada y no se abrió la validación 2022–2024 en esta tarea.
- Consultar una decisión histórica con `python -m herramientas.consultar_f1 XLF 2020-03-20` tras generar el diario local. El informe explica cómo reproducirlo sin red. No se modifica la rutina ni la cuenta paper.
- [Revisión de apertura y continuidad](../investigacion/Revision_rango_F1_resultados.md) en `a328a18` y `2a78c21`. El panel privado `salidas/sala_riesgo.html` recorre 8.064 aperturas. Las pruebas de continuidad interrumpen las estimaciones del simulador al faltar barras y conservan los objetivos exactos. Hay dos franjas coincidentes entre seis activos. No se conoce la causa.
- Siguiente paso. Ensayar desconexiones sin respuesta y retrasos por vela con un reloj simulado, distinguir las fuentes de volatilidad de cripto y revisar las rutas históricas de calibración. Mantener separado el estudio de la mezcla. No desplegar cambios ni alterar las cachés existentes.
- En `origin/main` a `b21402b`, Claude añadió LAB-39 a LAB-42. Se revisaron por separado. Regenerar el mapa sobre la rama de destino si se decide integrar. Mantener intacta la rama de estado y la liga prospectiva.

## Relevo del 8 de diciembre

Consultar primero la [memoria compartida](Memoria_compartida.md), el [registro generado](Estado_cerebro.md) y la [rutina de revisión](Revision_automatizacion.md). Los pasos iniciales que siguen son históricos.

## Punto de partida

La rama de relevo reúne el trabajo de los PR [1](https://github.com/kriveraj-spec/PROBABLE/pull/1) (revisión G01), [2](https://github.com/kriveraj-spec/PROBABLE/pull/2) (diagnóstico), [3](https://github.com/kriveraj-spec/PROBABLE/pull/3) (arquitectura y bitácora) y [4](https://github.com/kriveraj-spec/PROBABLE/pull/4) (entorno local). En la preparación del relevo seguían abiertos. No volver a aplicar sus cambios sobre esta rama. Revisar el estado actual antes de integrar y elegir una sola vía de integración.

**Primera sesión con Claude.** Trabaja en la copia de C:\dev\PROBABLE. Confirma ruta, rama y estado local. Desde la raíz, una vez en la rama de relevo, ejecuta lo siguiente en PowerShell.

```powershell
git status --short --branch
uv sync --locked
uv run --locked pytest -o addopts='' -q
uv run --locked ruff check tests
```

La referencia de Codex es Python 3.12.16 en Linux, 31 pruebas y 12 subpruebas superadas, Ruff sin observaciones. En Windows Claude había validado 24 pruebas de entorno antes de incorporar las siete de bitácora. Si aparecen solo 24, comprueba que tests/test_bitacora.py esté presente. Si falla la instalación, conserva uv.lock y diagnostica el primer error. No regeneres dependencias a ciegas.

## Estado vigente (8 dic 2026, Lima)

- **Paso 0 cumplido.** Windows, Python 3.12.16: 31 pruebas y 12 subpruebas de la base, Ruff limpio.
- **Paso 1 entregado** en `claude/paso1-futuro-oculto`: `uv run python -m demos.paso1_futuro_oculto`.
- **Paso 2 decidido por Rivera (8 dic 2026).** Prototipo local sin red, solo con datos ficticios o grabados. Señal caduca a los 5 min. Entrada bloqueada si la cotización llega con más de 2 s de atraso. Cartera ficticia de US$1.000, una posición a la vez, máximo 10 % del capital (cifra de simulación, no dinero autorizado). Al terminar la sesión no se abren posiciones nuevas y las abiertas quedan pendientes de conciliar. Valores en `probable/config.py`.
- **Paso 3 entregado para revisión** en `claude/paso3-reproduccion`: `uv run python -m probable`. Motor en `probable/motor.py` con bitácora JSONL de solo adiciones. Cumple: reinicio sin avisos ni posiciones duplicadas, futuro alterado sin cambiar decisiones previas, desconexión que conserva la posición y avisa, conciliación obligatoria tras reconectar o reiniciar, incidente si no coincide, salida tardía marcada como evaluación incompleta y precio de salida tomado de una cotización recibida. 14 pruebas nuevas; total 52 pruebas y 12 subpruebas, Ruff limpio.
- **Pendiente del paso 3:** medir latencias (proveedor, cálculo y aviso) y probar noticias repetidas. Pasan al paso 6, cuando haya datos grabados.
- **Paso 4 en curso** en `claude/paso4-datos`, ver [auditoría de datos](Auditoria_Datos.md). Cuenta gratuita de Paper Trading creada por Rivera; claves solo en `.env`. IEX continuo desde el 27 jul 2020 (unas 1.600 sesiones de SPY), SIP desde el 4 ene 2016. Volumen IEX/SIP: mediana 1,63 % (p10 1,10 %, p90 2,58 %). Barras marcadas al inicio e incluyen horario extendido. G01 en SPY con IEX queda como exploratorio salvo que se use SIP 2016–2020 para el diseño.
- **Paso 4 cerrado** salvo detalles menores (ver auditoría §8). Tasas SEC (US$20,60 por millón en ventas) y FINRA son despreciables para G01.
- **Paso 5:** [protocolo G01 v1](../investigacion/G01_v1.md) fijado con la etiqueta `G01-v1` antes de calcular rendimientos. Código en `probable/g01.py` y `herramientas/estudio_g01.py`.
- **Resultado G01 v1:** [no cumple](../investigacion/G01_v1_resultados.md). Desarrollo prometía (p = 0,001), pero validación SIP dio p = 0,20 e IEX cambió de signo. El volumen no aporta información confirmada. Pista para v2: excluir la barra de 9:30 ET y ampliar a unos 10 ETF líquidos. 2025–2026 sigue intacto.
- **Resultado G01 v2:** [no cumple](../investigacion/G01_v2_resultados.md). Protocolo [G01 v2](../investigacion/G01_v2.md) con la etiqueta `G01-v2`: sin la vela de 9:30 ET, 10 ETF, contraste agrupado por sesión. En 9 ETF no vistos, coeficiente de B −0,009 % (p = 0,65); IEX también negativo. La familia G01 queda cerrada. **2025–2026 sigue intacto.**
- **Laboratorio, tanda 1** ([protocolo](../investigacion/Laboratorio.md), etiqueta `LAB-1`): 24 estrategias de reversión con filtros de régimen en 10 ETF, simuladas en paralelo. [Ninguna supera el diseño](../investigacion/Laboratorio_resultados.md) tras corregir por comparaciones múltiples. 2025–2026 sigue intacto.
- **Laboratorio, tandas 2 y 3** (Codex, PR #19): 36 variantes intradía de momentum y rupturas. [Ninguna pasa tras costos](Impulso_revision.md) (p ajustado ≥ 0,86). Comparador de Codex integrado (PR #18).
- **Memoria compartida** en [Memoria_compartida.md](Memoria_compartida.md) y propuesta de [inteligencia central](Inteligencia_central.md).
- **LAB-4 a LAB-7** cerrados sin ventaja demostrada (ver [memoria compartida](Memoria_compartida.md)). LAB-7 usó información que no sale del precio (VIX, prima de varianza, tasas): la mejor pista fue la prima de varianza, pero no superó el umbral.
- **Cerebro C1–C7 completo**, con vigilancia secuencial del cambio de mes desde el 9 dic 2026 ([estado](Estado_cerebro.md)).
- **Antes:** LAB-4 de baja frecuencia con información nueva (fuerza relativa entre ETF, intermercado, calendario).

## Trabajo por etapas

| Paso | Tarea | Evidencia para avanzar |
|---|---|---|
| 0 | Reproducir la base en Windows | Rama, versión de Python, conteos de pytest y Ruff. Informar diferencias. |
| 1 | Preparar una demostración manual con futuro oculto | Mostrar una vela que solo atraviesa un nivel con la mecha, otra que cierra encima y una cotización atrasada. Distinguir rechazo, espera y bloqueo. Usar datos ficticios sin cuenta. |
| 2 | Pedir a Rivera decidir si arranca el prototipo local | Acordar alcance inicial, caducidad de datos, límites de simulación y comportamiento al acabar la sesión. No asumir permiso para operar. |
| 3 | Si se aprueba, construir la primera reproducción sin red | Repetir el mismo flujo al reiniciar, sin duplicados. Alterar datos futuros sin cambiar decisiones previas. Simular desconexión y recuperación. Sin interfaz ni órdenes reales. |
| 4 | Auditar datos y costos antes del estudio | Fuente, plaza, derechos, sesiones, huecos, cotización ejecutable, demoras, comisiones y tamaño muestral por mercado. Verificar horas de barras de 15 minutos. |
| 5 | Cerrar G01 antes de mirar rendimientos | Protocolo fechado, mercados separados, corte cronológico, controles, costos y criterio de incertidumbre. Luego evaluar fuera de muestra. |
| 6 | Evaluar vigilancia en tiempo real y memoria | Solo tras validar las fases previas. Medir latencia, falsas alarmas, incidentes, recuperación y degradación con IA desconectada. |

## Varias simulaciones para entrenar (idea de Rivera, 8 dic 2026)

Rivera quiere que el agente corra muchas simulaciones a la vez para aprender. Propuesta de Claude, para después del paso 5:

1. **Laboratorio local de estrategias.** El mismo motor del paso 3 corre en paralelo varias variantes (umbrales, plazos, activos), cada una con su propia bitácora y cartera ficticia. Funciona con históricos grabados y en vivo con IEX, siempre con las mismas reglas contra el uso del futuro. No necesita otro bróker.
2. **Registro de cada variante probada**, también las que fracasan. Con muchas variantes alguna gana por azar, así que se corrige por comparaciones múltiples (por ejemplo, Deflated Sharpe o White Reality Check) y se evalúa con fechas posteriores intactas. Ninguna variante se promueve sin revisión de Rivera.
3. **Cuentas demo o paper solo para medir la ejecución.** Alpaca Paper ya existe. Capital.com demo queda como opción para comparar costos de CFD, tras confirmar que acepta clientes de Perú. No se usan como fuente de datos.
4. **Sin dinero real** hasta que una variante muestre ventaja fuera de muestra con costos incluidos y Rivera lo decida.

## Periodos de G01 aprobados por Rivera (8 dic 2026)

Fijados antes de mirar rendimientos. Cualquier cambio posterior crea una versión nueva de G01 y exige una prueba final nueva.

| Uso | Periodo | Fuente |
|---|---|---|
| Diseño y potencia | 4 ene 2016 a 24 jul 2020 | SIP |
| Desarrollo y validación | 27 jul 2020 a 31 dic 2024 | IEX y SIP por separado. Propuesta: desarrollo hasta 30 dic 2022, validación 2023–2024 |
| Prueba final intacta | 2 ene 2025 en adelante | IEX y SIP. No se calculan rendimientos de G01 en este periodo hasta cerrar el protocolo |

## Decisiones sobre G01 todavía pendientes

Leer [G01](../investigacion/G01.md) y [la revisión de Claude](Respuesta_Claude_03.md) al llegar a este estudio. El borrador original no recoge todavía todas las correcciones. El experimento es independiente del desarrollo del observatorio.

- Barras de 15 minutos, máximo de las 20 anteriores, cierre estrictamente superior y horizonte fijo de cuatro horas desde la entrada. Excluir ventanas incompletas. El ejemplo gráfico tiene menos barras y solo ilustra el concepto.
- Mantener siempre el control aleatorio de igual frecuencia por franja. Una correlación baja solo podría retirar el placebo de rango. El umbral de 1,5 es provisional. Falta fijar regla de volumen y periodos de desarrollo, validación y prueba. Recalcular potencia para el contraste elegido.
- SPY con IEX como fuente candidata para historia y vivo. Contrastar SIP por separado y medir discrepancias. Verificar cobertura real, sin dar por confirmado el primer año. Alinear por hora de Nueva York, incluidos cambios estacionales y cierres anticipados. BTC/USD queda pendiente de plaza, tarifas y separación de laborables y fines de semana.
- Si los datos no alcanzan, informar que el resultado es exploratorio. Las salidas anticipadas pertenecen a otro experimento. Los modelos de lenguaje no deciden la validez de su propio entrenamiento.

## Registro de relevo

Al cierre añade una línea con fecha, rama, cambio comprobado, prueba, bloqueo y siguiente acción. Mantén arriba el estado vigente. No copies secretos ni transcripciones completas.

| Fecha | Responsable | Resultado | Siguiente acción |
|---|---|---|---|
| 7 dic 2026, Lima | Codex | Entorno y pruebas de bitácora combinados en copia aislada. Se pausó la revisión diaria de Codex. | Claude verifica la base conjunta en Windows. |
| 8 dic 2026, Lima | Claude | Paso 0 reproducido en Windows (31 + 12). Paso 1 en rama `claude/paso1-futuro-oculto`: demo ficticia y 7 pruebas, 38 + 12 superadas, Ruff limpio. Sin red ni cuentas. | Rivera revisa la demo y decide el paso 2. |
| 8 dic 2026, Lima | Claude | Paso 2 aprobado por Rivera. Paso 3 en `claude/paso3-reproduccion`: motor de reproducción sin red, 52 + 12 pruebas, Ruff limpio. | Rivera revisa; decidir cuenta gratuita de datos para el paso 4. |
| 8 dic 2026, Lima | Claude | Paso 4 iniciado en `claude/paso4-datos`: cobertura IEX/SIP medida con la cuenta gratuita, sin guardar precios. | Completar costos, cotizaciones y BTC; protocolo G01. |
| 8 dic 2026, Lima | Rivera | Aprueba los periodos de G01 y la idea del laboratorio de simulaciones. | Claude completa el paso 4. |
| 8 dic 2026, Lima | Claude | Paso 5 en `claude/paso5-g01`: G01 v1 pre-registrado (etiqueta `G01-v1`) y evaluado; no cumple en validación. 60 + 12 pruebas. | Diseñar G01 v2 multi-ETF y el laboratorio. |
| 8 dic 2026, Lima | Claude | G01 v2 en `claude/g01-v2` (etiqueta `G01-v2`): 10 ETF sin apertura; no pasa la etapa 1. Prueba final sin usar. 62 + 12 pruebas. | Laboratorio de simulaciones paralelas. |
| 8 dic 2026, Lima | Claude | PR #5 al #11 fusionados con permiso de Rivera. Laboratorio tanda 1 en `claude/laboratorio` (etiqueta `LAB-1`): ninguna de 24 estrategias pasa. 68 + 12 pruebas. | Revisar PR #12 y #13 de Codex y el comparador. |
| 10 dic 2026, Lima | Claude | Cuenta paper en la nube activa: rama `estado-paper` sembrada con el estado de la laptop; corridas manuales intradía y diaria en verde (claves paper válidas). La laptop ya no manda órdenes. | Rivera puede desactivar `PROBABLE_intradia`; revisar mañana las corridas de cada 30 min. |
| 11 dic 2026, Lima | Codex | [Auditoría de dos horas](contexto/Auditoria_memoria_intradia.md). 10 pronósticos inválidos de 320, 19 pruebas focalizadas superadas y 18 138 ventanas de SPY evaluadas. | Revisar corrección de apertura y vencimiento. Replicar la mezcla experimental en los demás activos SIP. |
| 11 dic 2026, Lima | Claude | [Revisión y réplica de PR 84 y 106](Respuesta_Claude_04.md): PR 106 fusionado; su mezcla de memoria mejora el rango a 2 h en 30 de 32 casos (16 activos, dos periodos) y pasa a vivo; rango de 2 h ahora también durante la sesión. PR 84 sin ventaja en 15 activos; queda como investigación. | Codex: ordenar carteras por margen/riesgo; probar la mezcla en el rango a 1 y 5 sesiones. |
| 12 dic 2026, Lima | Codex | [Auditoría A1](../investigacion/Auditoria_LAB1_resultados.md). SPY 2016–2021, 99 pruebas en diez archivos y coincidencia exacta en dos repeticiones. Ninguna de las 24 reglas supera max-t. Se retiraron 102 ventanas posteriores al cierre regular en memoria de dos horas. | Revisar los 16 archivos originales con `python -m herramientas.integridad_sip datos` y replicar el calendario corregido sin abrir la reserva. |
| 12 dic 2026, Lima | Codex | [Fiabilidad F1](../investigacion/Fiabilidad_2h_resultados.md). Brier mejora 1,24 % en diseño SPY. 1.000 trayectorias de estrés, 108 pruebas en 11 archivos. | Medir la demora al retirar alertas y replicar fuera de SPY. Solo laboratorio. |
| 12 dic 2026, Lima | Codex | [F2 y F3 descartadas](../investigacion/Recuperacion_resultados.md). 20.000 trayectorias y 115 pruebas. | Replicar F1 con el comando de carpeta de F2 sobre los SIP originales. Mantener LAB-42 separado. |
| 12 dic 2026, Lima | Codex · `codex/replica-16-memoria-causal` | [Réplica SIP y memoria F1](../investigacion/Replica_F1_16_resultados.md). 8.064 aperturas, 21.000 trayectorias sintéticas y tres ejecuciones idénticas. 474 pruebas superadas y Ruff limpio. | Ocho series con huecos. Revisar calidad y calendario sin imputar ni promover señales. |
| 12 dic 2026, Lima | Codex · `codex/replica-16-memoria-causal` | [Panel y auditoría de estabilidad](../investigacion/Revision_rango_F1_resultados.md). 522 pruebas, Ruff limpio. Cierres y Brier del panel cotejados contra el diario. | Simular pérdida total de respuesta y revisar la escala de cripto. No cambia el dictamen de inversión. |
| 13 dic 2026, Lima | Codex · `codex/cerebro-sombra` | [Memoria direccional en simulación](../investigacion/LAB42_Codex_v1_resultados.md). Tres horizontes diarios, dos horas y seis escenarios de estrés. | El giro y las pérdidas grandes causaron errores costosos. Seguir con observaciones nuevas. No promover. |
| 17 dic 2026, Lima | Claude · integra commit local de Codex | Corrección de la base LAB-59 (calendario NYSE exacto, solo sesiones completas, las 2 h deben caber en la sesión, validaciones en `decidir`/`recorrer`, votos y cortes de lectura de la liga, `diagnosticar` cuenta los precios planos). **Cambia las filas del cerebro en vivo:** en datos oct–dic 2024 se pierden 427 de 5.853 (7 %): medias sesiones (29-nov, 24-dic) y 250 días de CPER con velas faltantes. RASGOS no cambia; las calibraciones guardadas de v1/v2/v3 cargan igual. La liga en vivo no cambia (mismas apuestas y aciertos). | Ver si conviene reparar los huecos de CPER en vivo en vez de descartar el día. |
