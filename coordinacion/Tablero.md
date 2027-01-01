# PROBABLE · Estado y siguiente paso

Lo más nuevo va arriba. Lo anterior al 13 de diciembre está en el [archivo](../archivo/Tablero_hasta_2026-12-13.md) y el resultado de cada prueba en la [memoria compartida](Memoria_compartida.md).

## 31-dic-2026 · PROBABLE se sale sin miedo y vuelve a entrar (LAB-SV1)

Rivera, 21:33 de Lima: «Q no tenga miedo a salirse de las operaciones y volver a meterse». En la cuenta simulada nueva, otra de cada tres entradas nuevas de bolsa la maneja `probable/volver.py`: se sale si va perdiendo y le queda una señal a favor o ninguna de seis, y vuelve cuando tiene cuatro o más, con el mismo objetivo, el plazo que queda, freno nuevo y tres vueltas como máximo. Anota al lado qué habría hecho el plan. No cambian coins, la cuenta de siempre, `paper.yml` ni las operaciones ya abiertas. Protocolo: [LAB-SV1](../investigacion/LAB_SV1.md). Para apagarlo, borrar `calibraciones/labsv1.json`: las que estén abiertas siguen con su plan.

**Resultado: no pasa.** En 2022–2024 dejó 1,7 pb menos por operación que seguir el plan ([resultados](../investigacion/LAB_SV1_resultados.md)). Corre igual porque Rivera lo pidió y es dinero simulado; no se extiende a más operaciones si el marcador en vivo no lo apoya.

## 31 de diciembre de 2026 · Claude · Al vigía se le escapaba una operación

- **Pregunta de Rivera:** «¿Probable está pendiente de todo?». Al revisarlo, casi: faltaba la base en SPY de la cuenta de siempre (`salidas/paper_base.jsonl`, abierta el 21 de diciembre), que no es uno de los 13 libros.
- **Hecho:** el vigía la sigue y muestra su resultado en renglón propio. También descarta las órdenes que Alpaca rechazó: contaba como abiertas tres que nunca entraron y por eso avisaba, sin razón, del par EFA−TLT.
- **Límite:** el resultado de los libros y el de la base van por separado y no suman el relleno ni las operaciones de horas. No cambia ninguna orden.

## 31-dic-2026 · PROBABLE junta el tiempo con el criterio

Rivera, 17:22 de Lima: «necesito saber si probable concoce el factor tiempo y cuando retirarse respesto a las perdidas o objetivos a corto plazo» y «que sepa diferencias y saber lo del criterio con el factor tiempo y todo ello». `probable/momento.py` distingue nueve momentos de una operación abierta según tiempo gastado, camino recorrido y fuerza del gráfico, y los cuenta en el chat y en `coordinacion/Criterio.md` (rama `criterio`). `herramientas/casos.py` midió en bolsa qué suele pasar desde cada uno: lo aprendido en 2016–2021 se repitió en 2022–2024 en los 18 casos, con menos de 5 puntos de diferencia. En ninguno salir ahí dejó más con claridad, así que describe y no decide. En coins no está medido. No cambia órdenes ni reglas de salida.

## 30 de diciembre de 2026 · Claude · Cuánto cuesta de verdad operar los fondos cerrados (para LAB-MM9 a LAB-MM13)

- **Por qué:** en LAB-MM11 y LAB-MM13 el costo decidió, y era un supuesto de 15 pb por lado. Se midió la mitad de la distancia entre compra y venta cerca del cierre, en 45 fechas de 2016 a 2024 y 9 de 2025–2026, sin calcular rendimientos ([protocolo](../investigacion/COSTO_FONDOS.md)).
- **Resultado 2016–2024:** 10,3 pb en los municipales, 11,6 en los más baratos y 11,6 en los demás ([resultados](../investigacion/COSTO_FONDOS_resultados.md)). El supuesto era prudente.
- **Ojo:** en 2025–2026 la media sube a 15,5 y 16,2. El supuesto queda justo para lo que se sigue en vivo.
- **Qué cambia:** nada en los veredictos ni en el seguimiento. Las pruebas nuevas con estos fondos usan 12 pb por lado y 24 como ataque.
- **Lección:** L-MMC1.

## 29-dic-2026 · PROBABLE escoge la mejor opción en cada revisión (LAB-CR2)

Rivera, 19:05 y 19:06 de Lima: «que siempre mire […] y si probable con su criterio decide sacarla o como ps», «osea que escoja la mejor opcion ps». En la cuenta simulada nueva, una de cada tres entradas nuevas de bolsa la maneja `probable/opciones.py`: en cada revisión compara dejarla, sacarla, cuidarla o dejarla correr con lo que dejó cada opción en operaciones iguales de 2016–2021, y se aparta del plan solo si otra fue claramente mejor. El freno solo se acerca. Cada una anota cuándo y a cuánto habría salido con su plan. No cambian entradas, montos, coins, la cuenta de siempre ni `paper.yml`. Protocolo: [LAB-CR2](../investigacion/LAB_CR2.md). Para apagarlo, borrar `calibraciones/labcr2.json`.

**Resultado: no pasa.** En ninguna de las 180 situaciones otra opción le ganó con claridad al plan, así que hoy la mejor opción es siempre seguirlo y no sacará ninguna antes. El mecanismo queda puesto, revisa y puede vender, pero solo actuará cuando haya una tabla con evidencia. Noticias y resultados para decidir cuándo salir: revisado y no se corre otro estudio. LAB-51 ya midió que cruzar el reporte no gana ni pierde en promedio, LAB-OK1 y LAB-27 que reaccionar después tampoco, y LAB-46 lo mismo con empleo e inflación. En vivo, las 12 empresas de la cuenta dan unos 48 reportes al año: muy pocos para aprenderlo ahí.

## 29 de diciembre de 2026 · Claude · El vigía ya no se va: mira cada minuto, también de noche

- **Pedido de Rivera (19:05 de Lima):** «que siempre mire para saber cómo va todo».
- **Antes:** el vigía miraba y se iba. Entre una mirada y otra pasaban desde minutos hasta casi una hora.
- **Ahora:** se queda en turnos de 5 h 30; el siguiente espera en la cola y entra al acabar el anterior. Cada minuto lee lo que publicaron las demás partes, pide precios y revisa todas las operaciones abiertas. Publica cada diez minutos, o enseguida si nace o se arregla un aviso. `criterio.yml`, que dependía de que el vigía terminara, ahora se dispara también con los otros flujos.
- **Lo mejor que llegó:** guarda, por operación, lo más que ganó y lo más que perdió desde que la mira, y marca las que llegaron a la mitad del camino y ya devolvieron esa ganancia. Está en `salidas/vigia.json`, rama `vigia` (`mejor_pct`, `peor_pct`, `mejor_camino_pct`, `devolvio`).
- **Corregido:** la cuenta de todos los mercados salía con el primer valor del día porque su informe cambió de frase; si vuelve a cambiar, el vigía lo dice. Dos avisos de «sin nota» eran falsos: esas ideas se califican cuando pasa el 31 de diciembre.
- **Límites:** no manda órdenes ni cierra nada. Los precios de bolsa son los de IEX. Entre turnos hay un hueco corto mientras arranca el siguiente.

## 29 de diciembre de 2026 · Claude · Seguir a los traders de cripto que venían ganando: no pasa (LAB-HL2)

- **Pedido de Rivera:** «integra lo mejor de estos datos», sobre la plataforma que muestra a los traders conocidos.
- **Fuente:** Hyperliquid, gratis y sin clave. Ya la usa el seguidor diario. La historia por operación casi no alcanza antes de 2025, así que se probó con sus bóvedas, que son cuentas públicas a las que cualquiera puede sumarse, incluidas las que cerraron.
- **Resultado (11 fechas de 2024, tras comisión):** la décima parte que más había ganado queda 1,0 punto por debajo de las demás cada cuatro semanas (p 0,54); la más pareja, 0,9 por encima (p 0,46), con +8,2 en la primera mitad y −5,3 en la segunda.
- **Corrección:** la primera corrida contaba con 0 % cuentas que cerraban antes de poder entrar. Lo vio Codex, se corrigió y se repitió; no pasa en ninguna de las dos.
- **Límites:** son pocas fechas y muy movidas, así que solo se vería una ventaja de 15 a 25 puntos cada cuatro semanas. No pasar no prueba que nadie sepa ganar. No se probaron memecoins de Solana ni los famosos de Kolscan, porque su historia es de pago.
- **Queda:** ningún voto ni orden. El seguidor diario ya compara 20 cuentas ganadoras con 20 al azar hacia adelante, y eso es lo que puede contestar mejor.

## 29 de diciembre de 2026 · Claude · El seguidor suma a Trump y a traders de cripto

- **Pedido de Rivera:** «integra lo mejor de estos datos», por un video que dice que copiar a Trump convirtió US$1.000 en US$426.000.
- **Qué pasa con ese número:** la captura muestra 25 acciones que ya habían subido, medidas desde enero de 2024. En partes iguales, US$1.000 darían unos US$16.300; todo en la mejor, unos US$68.200. Tener esas acciones no llega a US$426.000.
- **Hecho:** cada madrugada el seguidor busca informes nuevos de Trump (278-T) en la oficina oficial de ética y mira qué tienen abierto 20 cuentas de cripto de Hyperliquid, elegidas una sola vez por lo que habían ganado, más otras 20 al azar para comparar. Se le puede preguntar «¿qué compró Trump?».
- **Límites:** los informes son escaneos y salen semanas después. Del último (19-nov) se leyeron 572 operaciones que no son bonos, se reconoció la empresa en 457 y 108 renglones no se pudieron leer. La Casa Blanca dice que esas cuentas las manejan terceros siguiendo índices.
- **No vota ni ordena.** No se probó con precios pasados porque sus operaciones son de 2025–2026, años guardados para el examen final. Solo se califica hacia adelante, y si el error es como el de LAB-T4, con un año de datos solo se vería una ventaja de 15 a 27 % al año.
- **Siguiente:** ver la primera corrida con estas fuentes. Las primeras apuestas de cripto aparecen desde la segunda, porque la primera solo guarda la foto.

## 29 de diciembre de 2026 · Claude · PROBABLE sigue el hilo: cada resultado le deja la siguiente pregunta

- **Pedido de Rivera (14:31 de Lima):** que siga sin parar, desarrollando lo suyo, y que «cada descubrimiento genere una nueva pregunta».
- **Qué faltaba:** el experimentador ya elegía y probaba unas 200 ideas por tanda, pero de lo que fallaba no preguntaba por qué.
- **Ahora (`probable/flujo.py`):** mira la razón de cada resultado y pregunta eso (¿era el activo?, ¿pocos casos?, ¿el costo?, ¿solo un tipo de mercado?, ¿otro día?). Lo anota con su porqué, lo prueba en la misma corrida, hasta cinco vueltas, y lo que queda pasa a la tanda siguiente. Cada hilo dura cinco preguntas como mucho.
- **Sin engañarse:** la tanda no crece (70 % ideas sueltas, 30 % hilo), el examen es el de siempre y lo que pasó en 2022–24 nunca decide una pregunta. En 12 mercados al azar, 0 hallazgos. Ahí las preguntas pasan la primera parte más que las ideas sueltas (5,6 % contra 1,2 %): esa mejora no es prueba de nada.
- **Dónde verlo:** `coordinacion/Hilo.md` en la rama `experimentador`, o preguntándole «¿en qué estás pensando?».
- **Límite:** solo pregunta sobre los datos que ya sabe leer. Una fuente nueva todavía hay que conectársela.

## 29 de diciembre de 2026 · Claude · Entradas de US$ 12 en coins

- **Decisión de Rivera (tarjeta, 13:48 Lima):** cada entrada por gráfico en coins y memecoins de la cuenta de todos los mercados baja a US$ 12, desde unos US$ 40. En 2022–2024 esas entradas se comieron 48,5 % del dinero inicial, casi todo en costos.
- **Queda igual:** cuándo entra y sale, la parte siempre comprada, las señales del cerebro y los demás mercados. Lo que ya está abierto sale con su plan.
- **Detalle:** vender cripto se permite desde US$ 10 (antes 11), para que una entrada chica pueda salir en su freno.
- **Siguiente:** confirmarlo en el turno que empieza cerca de las 18:00 de Lima.

## 29 de diciembre de 2026 · Claude · Cuánto tarda cada operación en llegar (LAB-TT1 y LAB-TT2)

- **Pedido de Rivera:** que PROBABLE considere «el tiempo estimado para lelgar a los estiamdos», con un primer tiempo ideal y luego otro «para moverse dentro de los limites o lelgar al objetivo».
- **Hecho:** cada operación nueva de la cuenta de todos los mercados anota la probabilidad de llegar a su objetivo y a su freno y su tiempo ideal (`tarda`, en velas de 30 minutos), sacados de operaciones iguales ya cerradas (`probable/tiempos.py`, `calibraciones/tiempos.json`). El vigía usa ese tiempo.
- **Resultado:** el tiempo y la probabilidad se cumplen ([TT1](../investigacion/LAB_TT1_resultados.md)). Elegir con ellos no le gana al azar, y ninguna regla de dos tiempos mejora la salida de hoy ([TT2](../investigacion/LAB_TT2_resultados.md)): cerrar al pasar el tiempo ideal deja 1,5 pb menos por operación, y revisar y dar un segundo tiempo, 0,4 menos.
- **Queda igual:** qué se compra, cuánto y cuándo se sale.
- **Lección:** L-TT1.

## 29 de diciembre de 2026 · Claude · El criterio opina en vivo, pero en la historia no mejora el plan fijo

- **LAB-CR1 no pasa.** En 85.531 operaciones de bolsa de 2018–2021 con las mismas entradas, el plan fijo deja +9,1 pb cada una, el criterio escrito +6,8 y el aprendido +7,7. Los dos pierden en las dos mitades.
- **Por qué:** cambió la salida en la mitad de las operaciones, casi siempre para salir antes, y lo que soltó siguió subiendo en promedio. No fue por costos.
- **Qué queda:** opina en sombra sobre cada operación abierta (rama `criterio`) y se compara con lo que de verdad pasó. No entra en ninguna cuenta. No se ajustan las señales con estos años.
- **Siguiente:** ver LAB-TT1 y LAB-TT2 (tiempo de cada operación), que son de otro hilo.

## 29 de diciembre de 2026 · Claude · Las dos cuentas paper, siempre con todo el dinero y compitiendo

- **Pedido de Rivera:** «las 2 cuentas siempre operando, siempre con todo el dinero, siempre buscando nuevas inversiones», y comparar cuál gana aunque coincidan en mercados.
- **Punto de partida:** a las 10:32 de Lima la cuenta nueva tenía puesto cerca del 30 % y la de siempre, 77 %.
- **Cuenta nueva:** lo que ninguna operación usa va a SPY en la misma pasada y se vende cuando otra entrada lo pide. Queda 5 % para las coins de noche. Primero vende y luego compra; sin efectivo, espera.
- **Cuenta de siempre:** un libro aparte en VOO (`herramientas/paper_relleno.py`), después de los demás. No cambia ninguna regla suya.
- **Comparación:** el marcador de la rama `mercados` las muestra desde la misma hora, contra SPY y por mercado.
- **Ensayo sin órdenes** con datos en vivo: la nueva pondría US$63.400 en SPY y la de siempre 27 acciones de VOO.
- **LAB-TM2 (2022–2024):** lo libre se queda en SPY; los 10 que más suben le sacan 0,10 puntos por mes, p 0,33. Con lo libre en SPY la cuenta habría dejado −21,6 % en tres años, frente a −31,7 % con la regla sola y +27,5 % con solo SPY. La diferencia son las entradas del gráfico en coins: −48,5 %.
- **Primera pasada en vivo (12:34):** Alpaca llenó la compra de SPY por partes y el libro anotó solo la primera (12 de 86 acciones). Corregido: una orden cuenta como llena cuando se llenó entera.

## 29 de diciembre de 2026 · Claude · Todos los mercados: qué falló la primera noche

- **Pedido de Rivera:** que siga funcionando y, si se equivoca, que se equivoque y vuelva a meterle.
- **Revisión sin órdenes** (`herramientas/revisar_mercados.py`, opción `revisar_mercados` del laboratorio): 47 de 49 coins cerradas perdieron. La regla con las velas del mismo día da casi lo mismo, así que fue la bajada y el costo, no el código.
- **Corregido:** se cobraba dos veces la diferencia entre compra y venta (las notas viejas se recalculan solas: −154 pb y no −176); no se entra si la vela no cuadra con la cotización de ahora o trae un salto absurdo (TRUMP); lo que Alpaca no llena a mercado se prueba con precio límite y, si falla 3 veces, descansa 6 horas (HYPE, LDO, POL y WIF); se espera a que una cancelación termine.
- **No cambia:** las lecturas, los montos ni la frecuencia. Lección L-TM2.

## 29 de diciembre de 2026 · Claude · El criterio ya opina sobre las operaciones de la cuenta de todos los mercados

- **Qué hace:** `criterio.yml` lee la rama `mercados`, vuelve a mirar cada operación abierta vela por vela y escribe qué haría y por qué en la rama `criterio` (`coordinacion/Criterio.md`). Se le puede preguntar en el chat: «¿qué harías con tus operaciones?».
- **En sombra:** no manda órdenes ni cambia esa cuenta. Cuando una operación cierra en los dos lados, compara cuánto dejó el criterio y cuánto el plan fijo.
- **Despertador:** en su primera corrida lanzó dos trabajos que no habían llegado, el investigador y el ensayo de las cuentas.
- **Falta:** el resultado de LAB-CR1.

## 29 de diciembre de 2026 · Claude · Criterio para manejar operaciones abiertas (LAB-CR1) y los días antes del reporte (LAB-ER1)

- **Pedido de Rivera:** que PROBABLE maneje lo abierto como una persona, sin objetivos inamovibles y siempre pendiente.
- **Hecho:** `probable/criterio.py` se pregunta en cada vela «¿entraría hoy aquí?» y elige mantener, dejar correr, asegurar la mitad, dar más tiempo o salir, con su porqué. El freno solo se acerca.
- **Corriendo:** la prueba contra el plan fijo y contra leer a ciegas, 2018–2021 ([protocolo](../investigacion/LAB_CR1.md)). En 16 mundos al azar ninguna forma pasó. No toca ninguna cuenta.
- **LAB-ER1 no pasa:** comprar cinco sesiones antes del reporte en 391 empresas nuevas deja +0,2 pb netos en 11.269 casos, p 0,48 ([resultados](../investigacion/LAB_ER1_resultados.md)). Se cierra la pista de LAB-51.

## 29 de diciembre de 2026 · Claude · Un despertador para los trabajos que GitHub se salta

- **Pedido de Rivera:** «que no pasen esas cosas, corrige y aprende».
- **Qué se vio:** las corridas de la cuenta paper que lanza el reloj externo llegan al segundo. Las que dependen del reloj de GitHub llegan horas tarde o no llegan; el seguidor de movimientos no llegó solo nunca.
- **Qué cambia:** `despertador.yml` mira seis trabajos (investigador, movimientos, indicadores, cuentas cripto, novedades y el ensayo de las cuentas) y lanza el que lleve 40 minutos de atraso (a los que corren cada media hora les pide una corrida cada dos horas). Lo despiertan la cuenta paper y otros tres trabajos. También despierta al experimentador, que conserva su regla de una primera tanda por día.
- **Límite:** entre las 18:15 y las 9:05 de Nueva York no hay reloj externo. De noche basta con que llegue uno de los otros. Si no llega ninguno, la cuenta paper de las 9:05 lanza la primera tanda, 25 minutos antes de abrir.
- **Aprendido:** OPS-reloj en la memoria de errores y lección L-OPS1. Una prueba impide guardar un trabajo programado sin segundo aviso.
- **No toca:** órdenes, `paper.yml` ni «Todos los mercados», que ya lanza su propio turno siguiente.

## 29 de diciembre de 2026 · Claude · El vigía: todas las operaciones en un solo lugar

- **Origen:** Rivera pidió que PROBABLE esté al pendiente de todas las operaciones, las de ahora y las que vienen, «con múltiples cerebros».
- **Qué hace:** cada vez que otra parte publica, junta la cuenta paper de siempre, la de todos los mercados, las cuentas simuladas y las señales con fecha. Dice cuánto va cada una, cuánto le falta para su objetivo y su freno, cuándo sale a más tardar y cuánto lleva cada cuenta contra quedarse con SPY.
- **Contra su plan:** compara el tiempo gastado con el camino recorrido y marca las estancadas, las que están cerca del freno y las que pasaron su tiempo. Usa el plazo máximo hasta que cada operación traiga lo que suele tardar (`tarda`). Muestra también el dinero quieto de cada cuenta. Marcar no es ordenar un cierre: si conviene salir antes se prueba aparte.
- **Avisa si algo se traba:** una operación que no cerró a su hora, un precio que ya pasó su nivel y sigue abierto 45 minutos después, un par al que le falta una mitad, una señal sin nota o un trabajo que dejó de publicar. Cada aviso guarda cuándo empezó y cuánto duró. Uno grave deja la corrida en rojo una sola vez.
- **Los cerebros:** nueve especialistas dicen lo último que vieron. No votan aquí: solo el consejo junta y decide, con sus reglas de siempre.
- **Qué no hace:** no manda órdenes, no cambia libros ni pesos y no estima el tiempo probable al objetivo (va en otro estudio). Solo biblioteca estándar, sin IA de pago.
- **Dónde:** `coordinacion/Vigia.md` en la rama `vigia`; también «¿cómo van todas las operaciones?» a la mente.

## 29 de diciembre de 2026 · Claude · Las miles de cuentas se trabaron en su primera hora: arreglo y aviso solo

- **Qué pasó:** arrancaron a las 9:35 de Lima y se trabaron a las 9:45. Un dato que solo aparece con dibujos reales no se podía guardar, y la prueba automática usaba una lista de dibujos vacía. Volvieron a las 10:25 y recalcularon la mañana ([PR 328](https://github.com/kriveraj-spec/probable/pull/328)).
- **Pedido de Rivera:** «que no pasen esas cosas, corrige y aprende».
- **Qué cambia:** cada madrugada se ensaya la última sesión completa con precios y dibujos reales, en los tres grupos de mercados. Si una vuelta falla, toma el código nuevo de main, lo intenta otra vez y, si sigue mal, lo escribe arriba de su informe. Si el día termina con alguna trabada, la corrida queda en rojo.
- **Lección:** L-OP1.

## 29 de diciembre de 2026 · Claude · Revisión de la mañana: qué hace sola la indagación y su límite

- **Lecturas:** 26 el 28 de diciembre (UTC), sin fuentes caídas. Calificó 25 casos en que leyó algo sin esperar nada fuera de lo normal: ninguno se movió fuerte y lo normal eran 7. Decía «todavía no venció ninguna expectativa»; ahora lo cuenta.
- **Madrugada:** el reloj propio del experimentador llegó una sola vez, a las 13:22 UTC. Ahora también lo despiertan el investigador (07:39 ese día) y el footprint (11:21). La regla de una primera tanda por día y cuatro horas entre las demás no cambia.
- **Sombra:** no anotó nada nuevo porque ya tenía anotado todo lo que vence en cinco sesiones. No es una falla.
- **Límite de la búsqueda:** tras 104 comprobaciones, el examen de 2022–24 pide p cercano a 0,00001. Casi nada nuevo puede pasar ahí, y no se relaja.
- **Un juez aparte solo con datos futuros, descartado por ahora:** aun si la ganancia vista en 2022–24 fuera real y completa, la mejor idea de cada tema pediría unos 53 casos (empleo, 7,7 al año), 111 (subastas, 21,7 al año) o 48 (petróleo, 4 al año). Son de 5 a 12 años. Con la mitad de la ganancia, cuatro veces más. Cuenta: una cola, 5 % repartido en ocho temas, 80 % de potencia.
- **Siguiente:** información distinta del precio y efectos que se repitan en muchos activos y fechas a la vez; ahí los casos llegan antes. No toca órdenes.

## 29 de diciembre de 2026 · Claude · Blood entra en dos simulaciones, con Python de respaldo

- **Origen:** Rivera pidió probar el lenguaje Blood y luego integrarlo donde convenga, sin cambiar todo PROBABLE.
- **Las miles de cuentas** (`probable/miles.py`): 14 sesiones inventadas bajan de unos 2,2 a 0,8 s, con todos los números idénticos.
- **El control de suerte del laboratorio** (`bootstrap_max_t`): primero se reescribió en NumPy, por lotes. Los valores p salen iguales a los de antes y la t difiere menos de 1e-14. Con 108 reglas y 2.000 repeticiones, el cálculo entero bajó de unos 0,8 a 0,2 s. Blood gana poco más ahí: su parte tarda 0,13 s contra 0,15 s de NumPy.
- **Cómo se usa:** `bash herramientas/compilar_blood.sh` (Linux, versión 0.0.26 fija y con su huella). Sin compilar, o con `PROBABLE_BLOOD=0`, corre Python.
- **Qué no cambia:** los flujos en vivo no compilan Blood, así que siguen en Python. Nada de lo que manda órdenes lo usa. En Windows también corre Python.
- **Cuidado:** Blood es pre-alfa y puede romper compatibilidad; no subir de versión sin pasar `tests/test_blood.py`.

## 29 de diciembre de 2026 · Claude · Los demás fondos cerrados también rebotan en enero, pero no aguantan costo doble (LAB-MM13)

- **Idea:** si el rebote de enero viene del fin de las ventas por impuestos, debe verse en los fondos cerrados no municipales. Se mide cuánto se acerca su precio al valor de lo que tienen. Mismas salidas y exigencias de LAB-MM9, con cuatro ataques escritos antes de correr ([protocolo](../investigacion/LAB_MM13.md)).
- **Resultado:** pasan las dos salidas en 17 eneros de 2008 a 2024: +78 pb hasta la 4.ª sesión (p 0,004) y +125 hasta fin de mes (p 0,017), después de costos ([resultados](../investigacion/LAB_MM13_resultados.md)). Desde 2016 quedan +38 y +51.
- **Ataques:** aguanta tres de cuatro. Con costo doble queda en +48 (p 0,077) y +95 (p 0,057).
- **Corrección:** la primera corrida trataba mal los repartos de dinero; lo encontró la revisión de Codex. Al arreglarlo, el resultado casi no se movió.
- **Qué cambia:** nada en vivo. Como no aguantó todo, no se anota lista para enero de 2027. Refuerza la causa de LAB-MM3 y LAB-MM9, que ya se siguen sin órdenes.
- **No se corrió:** el rebote de las acciones que salen del S&P 500, por falta de casos con datos gratis.
- **Lección:** L-MM13.

## 29 de diciembre de 2026 · Claude · Seguir los avisos oficiales de las empresas no gana (LAB-OK1)

- **Idea:** tras un aviso a la SEC que no sea de resultados (cambio de directivos, acuerdos, deuda), ir cinco sesiones con la primera reacción del precio ([protocolo](../investigacion/LAB_OK1.md)). Información distinta del precio, como pide L-CN1.
- **Resultado:** 492 empresas y 54.073 avisos. En 2016–21 pierden las siete clases con casos suficientes. La menos mala pierde 29,5 pb por operación en 2022–24 ([resultados](../investigacion/LAB_OK1_resultados.md)). No pasa.
- **Corregido:** Codex vio operaciones de fin de 2021 que salían en 2022 y avisos posteriores a un cierre de 13:00 mal asignados. Se repitió con las mismas reglas y el veredicto no cambia.
- **Control del proyecto:** rechazó el primer borrador por tener 60 opciones. Se redujo a diez antes de ver datos.
- **Qué cambia:** nada en vivo.
- **Lección:** L-OK1.

## 29 de diciembre de 2026 · Claude · Comprar la cripto que se desploma pasa la prueba (LAB-R12)

- **Origen:** dos ideas que la lectura de YouTube encontró el 28 de diciembre.
- **Pasa:** comprar una cripto cuando está 15 % por debajo de 24 horas antes y vender 24 horas después. En 14 monedas, 2018–2024: 918 operaciones, 67,1 % de acierto contra 49,1 % al azar, +3,1 % de exceso por día con señal. Positiva los siete años y en las 14 monedas ([resultados](../investigacion/LAB_R12_resultados.md)).
- **Ataque:** aguanta siete de siete: entrar una hora tarde, costo de 1 %, sin sus tres mejores meses, sin los días en que bitcoin cayó 10 %, 18 monedas nuevas con LUNA y FTT, y caídas de 12 % y 18 % ([ataque](../investigacion/LAB_R12b_resultados.md)).
- **No pasan:** la misma regla en bitcoin 2012–2016 (+4,0 %, pero 42 casos y p 0,09) y el cambio de tendencia en divisas (53,1 % contra 51,0 %, p 0,32).
- **Riesgo:** caen todas juntas. Con el capital repartido, la peor caída fue de 18 % a 23 %; una operación llegó a −39 % y LUNA a −100 %.
- **Siguiente:** seguimiento sin órdenes desde el 30 de diciembre en `coordinacion/Desplome.md` de la rama `investigador`; se juzga con 60 días con señal. Rivera decide si algún día pasa a la cuenta simulada.
- Van 24 ideas de redes, 2 pasan. No toca órdenes ni lo que corre en vivo.

## 29 de diciembre de 2026 · Claude · Juntar 1.500 ideas débiles no crea una buena (LAB-CN1)

- **Pedido de Rivera:** «que funcione bien su indagación y toma de decisiones principalmente» y «sigue con las cosas».
- **Prueba:** que todas sus ideas opinen a la vez, cada una con el peso que ganó en los seis años anteriores, y pagar el costo una sola vez ([protocolo](../investigacion/LAB_CN1.md)).
- **Resultado:** −0,7 % al año antes de costos y −3,1 % después, 2000–2024, con 6 años a favor de 25 ([resultados](../investigacion/LAB_CN1_resultados.md)). No pasa.
- **Corregido:** Codex vio que una operación necesitaba tener salida para contar y que los mercados inventados eran más chicos. Se repitió con las mismas reglas; el veredicto no cambia.
- **Qué enseña:** en industrias, el problema no es solo el costo. Las reglas de uno a cinco días hechas solo con precios no traen información que dure. El método sí encuentra una señal plantada en precios inventados.
- **Qué cambia:** nada en sus tandas ni órdenes. La búsqueda siguiente debe traer información distinta del precio.
- **Lección:** L-CN1.

## 28 de diciembre de 2026 · Claude · PROBABLE sabe qué lo haría cambiar de idea, y lo vivido puede callar una señal

- **Pedido de Rivera:** «que funcione bien su indagación y toma de decisiones principalmente».
- **Problema encontrado:** su voto a favor del empleo no se quitaba ni con 400 casos en vivo sin ganar nada. Su historia pesaba tanto que la realidad no podía desmentirla.
- **Arreglo:** con 20 casos en vivo o más, si una señal no gana nada y queda claramente por debajo de lo que prometía su historia, deja de votar. Solo puede quitar votos, nunca darlos. Queda fijado sin ningún caso en vivo calificado.
- **Medido con 1.500 vidas simuladas de la señal de empleo, 12 años:** si ya no vale nada, la calla en 76 de 100; si pierde 10 pb, en 95; si sigue valiendo lo de su historia, la calla en falso en 14.
- **Nuevo en su informe:** «Qué me haría cambiar de idea», con cuántos casos y años faltan por señal. La más cercana es la víspera de la Fed: 9 casos como los de su historia.
- **Qué cambia hoy:** ningún voto ni tamaño. Solo el consejo ficticio; ninguna orden.

## 28 de diciembre de 2026 · Claude · Poner menos cuando el mercado está revuelto no se adopta (LAB-VP1)

- **Pedido de Rivera:** «que funcione bien su indagación y toma de decisiones principalmente».
- **Prueba:** si darle a cada caso un tamaño según lo revuelto que estaba el grupo antes de entrar deja ver mejor las ganancias ([protocolo](../investigacion/LAB_VP1.md)). 300 canastas, cuatro tramos, una sola prueba.
- **Resultado:** las falsas alarmas quedan bien. Si la señal gana igual siempre, se ve 22 % y 13 % más clara en los tramos con crisis. Si gana más cuando hay movimiento, solo 5 % y 4 %; pedía 10 % en los dos supuestos ([resultados](../investigacion/LAB_VP1_resultados.md)).
- **Qué cambia:** nada en sus tandas ni en sus tamaños. No se ajusta la regla para que pase.
- **Lección:** L-VP1.

## 29 de diciembre de 2026 · Claude · Más dinero y préstamo: agranda, no mejora (LAB-MC4)

- **Pedido de Rivera:** «para que sea más certero, meterle mayor cantidad de dinero, más ganancias, más apalancamiento».
- **Prueba:** las cuentas de LAB-MC1 y LAB-MC2 con 1x, 2x, 3x y una escalera que sube solo si las 120 sesiones anteriores ganan, con préstamo al 8 % y quiebras ([protocolo](../investigacion/LAB_MC4.md), [resultados](../investigacion/LAB_MC4_resultados.md)).
- **Resultado:** la escalera no pasa en ninguno de los tres mundos. Con 3x ganan menos cuentas y quiebran más: en coins, el 49,5 % contra el 22,4 % con 1x.
- **Lo que sí se vio:** repartir entre las elegidas terminó con más dinero usando 3x en bolsa y coins, con caídas tres veces mayores. Esa ganancia no está demostrada: es lo que miden en vivo las cuentas desde hoy.
- **Qué cambia:** nada en vivo. Regla propuesta: subir el tamaño solo cuando una señal pase su prueba con 60 sesiones en vivo o más.
- **Lección:** L-MC4.

## 28 de diciembre de 2026 · Claude · Buscar en 22 años y comprobar en nueve no se adopta (LAB-VL1 y LAB-VL2)

- **Pedido de Rivera:** «sigue metiéndole investigaciones a mi ultron, que funcione bien su indagación».
- **Prueba:** si comprobar las ideas en nueve años en vez de tres deja ver ganancias más chicas sin falsas alarmas ([primera](../investigacion/LAB_VL1.md), [segunda](../investigacion/LAB_VL2.md)). Mide el método, no qué idea gana.
- **Resultado:** las falsas alarmas quedan bien. La primera cumple (error al 50 % con canastas y 60 % con un activo; pedía 65 %). La segunda, escrita como definitiva, cumple en 2016–24 (50 %) y falla en 2004–12 (73 %).
- **Error corregido:** Codex vio que la primera corrida comparaba grupos distintos de ideas. Se repitió con las mismas ideas y los mismos límites; estas son las cifras que valen.
- **Por qué:** los años que se suman traen crisis, y unos pocos días violentos ponen casi todo el ruido.
- **Qué cambia:** nada en sus tandas. La idea se cierra.
- **Siguiente pista, sin probar:** que cada caso pese según cuán revuelto estaba el mercado antes de entrar.
- **Lección:** L-VL2.

## 28 de diciembre de 2026 · Claude · Los bonos rebajados de categoría ganan algo, pero no aguantan los ataques (LAB-MM12)

- **Idea:** cuando a una empresa le bajan la nota, muchos fondos deben vender sus bonos por regla. El fondo ANGL los compra desde 2012. Una sola prueba y cinco ataques escritos antes de correr ([protocolo](../investigacion/LAB_MM12.md)).
- **Resultado:** +16,9 pb por mes después de costos contra una mezcla de HYG e IEF con el mismo riesgo, en 140 meses de 2013 a 2024 (p 0,032). Pasa la prueba principal ([resultados](../investigacion/LAB_MM12_resultados.md)).
- **Ataques:** falla tres de cinco, los tres por poco: costo doble (+11,9, p 0,093), sin las rebajas de 2020 (+13,1, p 0,066) y cambiar HYG por ANGL (+14,1, p 0,053).
- **Qué cambia:** nada en vivo.
- **Lección:** L-MM12.

## 28 de diciembre de 2026 · Claude · Listo para las próximas operaciones y aviso «este sí»

- **Pedido de Rivera:** «que esté listo para las siguientes operaciones» y «si hay algo seguro o con alta probabilidad me avisas para meterle».
- **Revisado:** la lista de enero está anotada y entra el 30 al cierre; el rebalanceo sale el 31 entre 15:30 y 16:00 de Nueva York; el empleo entra el 7 de enero y sale el 8. Cada calificación tiene quien la haga.
- **Problema encontrado:** la tanda de la madrugada dependía de un solo reloj de GitHub, que el 28 llegó 11 horas tarde. El respaldo llegaba unos diez minutos antes de abrir.
- **Arreglo:** el experimentador intenta cada media hora desde las 0:03 de Nueva York y solo la primera vez del día hace la tanda completa. No aumenta el número de tandas de búsqueda.
- **Aviso «este sí»:** nueve exigencias fijadas antes de tener casos en vivo ([regla](../investigacion/AVISO_ESTE_SI.md)). Se revisa cada día en `coordinacion/Aviso.md` de la rama `experimentador`. Hoy ninguna señal cumple. No manda órdenes.
- **Riesgo que queda:** la salida del 31 tiene una sola corrida dentro de su media hora (15:35). Si falta, se lanza a mano.

## 28 de diciembre de 2026 · Claude · Los demás fondos cerrados también vuelven a su valor, pero no se puede usar (LAB-MM11)

- **Idea:** si LAB-MM10 tiene una causa real, debe verse también en fondos cerrados que no son municipales. Misma regla, sin cambiar un número, y seis ataques escritos antes de correr ([protocolo](../investigacion/LAB_MM11.md)).
- **Resultado:** +33,0 pb por mes antes de costos y +19,6 después (p 0,015), en 70 fondos y 190 meses de 2009 a 2024. Pasa la prueba principal ([resultados](../investigacion/LAB_MM11_resultados.md)).
- **Ataques:** aguanta tres de seis. Con costo doble queda en +6,3; sin eneros ni crisis, en +13,4 (p 0,063); entrando una semana después, en +8,6 (p 0,14).
- **Qué cambia:** nada en vivo. No se suma al seguimiento de enero. Apoya la causa de LAB-MM10, aunque son los mismos meses.
- **Lección:** L-MM11.

## 29 de diciembre de 2026 · Claude · El rebote de las coins que caen fuerte tampoco paga (LAB-MC3)

- **Prueba:** la única lectura que llamó la atención en LAB-MC2, sin cambiarle nada, en años no vistos (2018–2020) y en 405 coins no vistas (2021–2024), también las que Binance retiró ([protocolo](../investigacion/LAB_MC3.md), [resultados](../investigacion/LAB_MC3_resultados.md)).
- **Resultado:** no pasa. 2018–2020: +21,6 pb por sesión tras costos (p 0,203). 2021–2024: −85,5 pb. Sube 62 de cada 100 veces, pero cuando falla pierde mucho más.
- **Qué cambia:** nada en vivo. No se prueban otros umbrales ni plazos.
- **Lección:** L-MC3.

## 28 de diciembre de 2026 · Claude · Comprar fondos cerrados más baratos de lo normal pasa y aguanta cinco ataques (LAB-MM10 y LAB-MM10B)

- **Idea:** un fondo cerrado tiene un precio y un valor de sus bonos, y los dos se publican cada día. Cuando el precio se aleja más de lo normal, tiende a volver. Cada mes se compra el 20 % más barato entre los fondos de bonos municipales ([protocolo](../investigacion/LAB_MM10.md)).
- **Resultado:** +38,9 pb por mes contra la media del grupo, después de costos, en 190 meses de 2009 a 2024 ([resultados](../investigacion/LAB_MM10_resultados.md)). Desde julio de 2017, ya publicado el artículo, +33,5. Gana en 75 de cada 100 meses.
- **Ataques:** aguanta los cinco ([resultados](../investigacion/LAB_MM10B_resultados.md)). Con costo doble, +24,2; entrando una semana después, +20,5; contra MUB descontando el riesgo, +46,8 en total y +16,8 desde julio de 2017.
- **Límites:** el costo de 15 pb por lado es un supuesto, y faltan 51 de los 108 fondos porque Yahoo no tiene su precio o su valor.
- **Siguiente:** seguimiento mensual sin órdenes ([protocolo](../investigacion/FONDOS_BARATOS.md)). La primera lista se anota entre el 1 y el 4 de enero de 2027 con la opción `fondos_baratos`. Con 12 meses se decide si se propone para el consejo.
- **Qué cambia:** nada en vivo ni en el consejo.
- **Lección:** L-MM10.

## 28 de diciembre de 2026 · Claude · Miles de cuentas en coins, memecoins y otros mercados (LAB-MC2)

- **Pedido de Rivera:** «quiero que esté en todo lado, en todos los mercados, o memecoins, o coins».
- **Prueba:** las mismas lecturas y la misma forma de elegir de LAB-MC1, en 25 coins (examen 2023–2024) y en 24 fondos de materias primas, monedas, bonos, países y sectores (examen 2022–2024), con el costo medido de cada uno ([protocolo](../investigacion/LAB_MC2.md)).
- **Resultado:** ninguno de los dos pasa. Coins: +4,15 pb por sesión tras costos (p 0,135) y +1,90 aparte de BTC (p 0,271) ([resultados](../investigacion/LAB_MC2_cripto_resultados.md)). Otros mercados: −0,21 pb (p 0,906) ([resultados](../investigacion/LAB_MC2_global_resultados.md)). En los dos superan a las monedas elegidas igual, pero hacían falta las tres pruebas.
- **En vivo, solo simulación:** desde el 30-dic, 3.250 cuentas en coins a toda hora (rama `cuentas-cripto`) y 3.250 en los otros mercados (rama `cuentas`, `coordinacion/Miles_global.md`). No mandan órdenes. Se juzgan con 60 sesiones o más.
- **Pista por probar aparte, con años no vistos:** comprar una coin que cayó muy por debajo de su precio medio del día y ya giró. Dio +157 y +111 pb a dos horas aparte de BTC, antes de unos 85 de costo, en solo 384 casos y escogida entre decenas de lecturas.
- **Lección:** L-MC2.

## 28 de diciembre de 2026 · Claude · Ideas con plazos de uno a tres meses (LAB-WF2)

- **Pedido de Rivera:** «sigue con todos los hilos». Era la pista de LAB-WF1: operar menos para que el costo pese menos.
- **Resultado:** **no pasa.** Pareció ganar +33,3 pb por operación (p 0,069). En 48 mercados inventados, sin nada que encontrar, la misma cuenta dio +27,4: el error era de la medida ([resultados](../investigacion/LAB_WF2_resultados.md)). Lección L-WF2.
- **Qué cambia:** no se suman esos plazos al experimentador y la familia se cierra. LAB-WF1 se revisó igual y se mantiene.

## 28 de diciembre de 2026 · Claude · La estrategia de 5 pasos de Lewis Kelly en divisas (LAB-R11)

- **Origen:** la encontró sola la lectura de YouTube. El autor dice acertar 33 % ganando 6,23 veces lo arriesgado (2023–2025).
- **Qué se probó:** euro, libra y yen por minuto, 2010–2022, en Londres y Nueva York, con la regla fijada antes de ver resultados.
- **Resultado:** no pasa. Acierta 35,2 % y 34,4 %; al azar, 36,5 % y 35,9 %. Sin costos queda en cero y con costos pierde. En 2023–2024 tampoco sale lo que él dice ([resultados](../investigacion/LAB_R11_resultados.md)).
- **Límite:** el video no da medidas exactas; es mi lectura de la regla. El yen de 2010–2011 y el año 2023 tienen días incompletos.
- Van 22 ideas de redes, 1 pasa. No toca órdenes ni lo que corre en vivo.

## 28 de diciembre de 2026 · Claude · ¿Su manera de elegir ideas gana? (LAB-WF1)

- **Pedido de Rivera:** «sigue con todos los hilos».
- **Prueba:** revivir 2000–2024 año por año. Cada año elige con los seis anteriores y sigue lo elegido el año siguiente, 4.534 operaciones.
- **Resultado:** **no pasa.** Pierde 3,0 pb por operación tras costos (p 0,79). Sí es 8,3 pb mejor que lo que descartó (p 0,011): distingue algo, pero menos de lo que cuesta operar ([resultados](../investigacion/LAB_WF1_resultados.md)). Lección L-WF1.
- **Qué cambia:** nada en lo que corre. Confirma su regla: una idea que solo pasó el primer filtro se sigue sin apostar.
- **Pista:** buscar menos vueltas y plazos más largos, donde el costo pesa menos.

## 28 de diciembre de 2026 · Claude · El análisis del gráfico, paso a paso y con nota (LAB-AN1)

- **Pedido de Rivera:** «no es necesario mejorar el dibujo si no el analizes con lo q te expliqué», con «el posible grafico, porcentaje de crediilidad» y «bajos mas bajos y altos mas altos».
- **Hecho:** tras cada cierre lee 79 gráficos en su orden (tendencia en días, tramos parecidos, qué debería tocar, 15 minutos, conclusión) y pone nota a cada paso 10 sesiones después. Sale en `salidas/dibujos/analisis.json` (rama `dibujante`); la pantalla es el PR 303.
- **Resultado:** ningún paso sirve para adivinar el rumbo ([resultados](../investigacion/LAB_AN1_resultados.md)). El peor es la tendencia en días: −1,0 puntos frente al azar. La conclusión acierta 51,0 % y el azar 51,2 %.
- **Segunda prueba (LAB-AN2):** «altos más altos y bajos más bajos» parecía avisar de caídas en 2022–2024. En 49 industrias de 1926 a 2015 no avisa nada: 56,6 % terminó arriba, y cualquier día 56,1 % ([resultados](../investigacion/LAB_AN2_resultados.md)).
- **Arreglo:** los dibujos del cierre se perdían, porque después de las 15:35 nada despierta al dibujante hasta las 18:15. Ahora valen hasta que abra la sesión siguiente.
- **Queda:** no vota en el consejo ni toca órdenes. Falta el sí de Rivera para fusionar (PR 306).
- **Lecciones:** L-AN1 y L-AN2.

## 28 de diciembre de 2026 · Claude · El rebote de enero también aparece en los fondos de bonos municipales (LAB-MM9 y LAB-MM9B)

- **Idea:** en diciembre mucha gente vende lo que va perdiendo para pagar menos impuestos, y en enero esos precios se recuperan. Es la causa supuesta en LAB-MM3, probada en otro activo: fondos cerrados de bonos municipales contra MUB. Reglas subidas antes ([protocolo](../investigacion/LAB_MM9.md), [resultados](../investigacion/LAB_MM9_resultados.md)).
- **Resultado:** pasa. 17 eneros, 2008–2024, después de costos: +137 pb hasta la 4.ª sesión (p 0,004) y +231 hasta fin de enero (p 0,012). Gana en 14 de 17.
- **Ataques:** aguanta los cuatro ([resultados](../investigacion/LAB_MM9B_resultados.md)). Con costo doble quedan +107 y +201; sin enero de 2009, +85 y +144.
- **Duda principal:** en 2020–2024, los años que ningún artículo había mirado, queda en +5 y +28 pb. Puede estar apagándose. Enero de 2022 perdió 495 pb en la ventana larga.
- **Seguimiento sin órdenes:** 66 fondos anotados el 28 de diciembre ([lista](../investigacion/ENERO_MUNICIPAL_resultados.md)). Se califica con la opción `enero_municipal` después del 7 y del 29 de enero de 2027.
- **Qué cambia:** nada en vivo ni en el consejo. Es la misma causa que el rebote de las acciones, no una señal aparte.
- **Lección:** L-MM9.

## 28 de diciembre de 2026 · Claude · El hueco invertido (IFVG) y el bajo más bajo según su volumen (LAB-R10)

- **Pedido de Rivera:** cinco capturas de un video de Instagram y su idea: «toca bajo, luego sube y baja más que el bajo y luego depende del volumen… sube otra vez y al revés».
- **Qué se probó:** cuatro reglas a 1 minuto fijadas antes de ver resultados. El IFVG del video y el del comentario (tras romper Asia, Londres o Nueva York) en el Nasdaq 100, 2011–2024; la idea de Rivera con más y con menos volumen en ocho activos, 2016–2024.
- **Resultado:** ninguna pasa. Aciertan casi igual que entrar al azar a la misma hora con el mismo stop y objetivo, y pierden tras costos en las dos mitades ([resultados](../investigacion/LAB_R10_resultados.md)). Se corrió dos veces: Codex encontró que el volumen del segundo bajo se medía mal; corregido, el veredicto es el mismo.
- **Pista, no adoptada:** pedir antes la ruptura de una sesión acierta 52,0 % contra 49,9 %, en 2.087 operaciones. No paga el costo.
- Van 21 ideas de redes, 1 pasa. No toca órdenes ni lo que corre en vivo.

## 28 de diciembre de 2026 · Claude · Por qué ninguna de sus ideas pasaba, y cómo pregunta ahora (LAB-PO1)

- **Pedido de Rivera:** «sigue desarrollando el cerebro. q siga probando, q siga las simulaciones, las innovaciones».
- **Qué pasaba:** de 3.988 ideas ninguna pasó, y casi ninguna podía. Con un solo activo y tres años de comprobación tendría que ganar unos 211 pb por operación. Las señales que sirven dan entre 20 y 80.
- **Qué cambia:** la mitad de cada tanda son canastas (`probable/canastas.py`): la misma idea en 48 empresas o 14 fondos de sectores a la vez, contra su grupo. El error típico baja de 49,4 a 14,6 pb y no hay falsas alarmas de más: 0,88 % donde se espera 1 % ([resultados](../investigacion/LAB_PO1_resultados.md)). El examen es el mismo.
- **Cuidado:** esas 48 empresas se eligieron sabiendo que crecieron. Una canasta de empresas no se apuesta, ni en su libro ficticio, si 1994–2015 no la confirma con las 49 industrias.
- **No promete nada:** una ganancia de 20 pb seguiría sin verse (3 %). Con 40 pb la encontraría 24 de cada 100 veces, contra 1.
- **Hecho:** PR 307 fusionado con el sí de Rivera. Primera tanda desde main: 200 ideas, 100 de canasta, ninguna pasa.

## 28 de diciembre de 2026 · Claude · PROBABLE dibuja cómo podría seguir el gráfico (LAB-DB1 y LAB-DB2)

- **Pedido de Rivera:** «que probable tenga su modelo predictivo de como riia los graficos», que analice «q fallo» y repita «muchisimas veces»; y que practique como mira Rivera: primero en días, «como una serpiente», luego el tramo parecido del mismo gráfico y al final los 15 minutos.
- **Hecho:** reparte probabilidad entre 12 dibujos, mide el parecido, pone causa al fallo y se corrige. Practicó a ciegas en cada cierre de 2022–2024 con 79 activos: más de 340.000 dibujos.
- **Resultado:** ninguna de las 8 pruebas pasa ([una sesión y una semana](../investigacion/LAB_DB1_resultados.md), [de lo grande a lo chico](../investigacion/LAB_DB2_resultados.md)). Sus probabilidades se cumplen, pero salen de lo agitado que está el mercado; mirar la forma no las mejora. Acierta el rumbo tanto como decir siempre «sube».
- **Queda:** práctica diaria que se anota antes y se califica después (rama `dibujante`, cuando esté en main) y pestaña «Futuro» en la app, las dos con ese aviso. No vota en el consejo ni toca órdenes.
- **Lección:** L-DB1.

## 28 de diciembre de 2026 · Claude · La lectura paso a paso, en la app

- **Pedido de Rivera:** «no es necesario mejorar el dibujo si no el analizes con lo q te expliqué», «añadelo a la interfaz» y «añade lo de el posible grafico, porcentaje de crediilidad y q se deberia hacer ahora».
- **Hecho:** pestaña «Lectura», la primera al terminar «Analizar». Muestra la tendencia en días, a qué tramo anterior se parece, qué debería tocar y qué la desmiente, los 15 minutos y la conclusión. Encima de las velas dibuja la serpiente, los dos precios y el posible gráfico.
- **Credibilidad:** cuántas lecturas parecidas de antes se cumplieron, al lado de lo que acierta apostar a ese lado cualquier día. Si no le gana, lo dice. También se ve qué paso acierta y cuál falla.
- **Qué hacer ahora:** es la misma decisión de `trader`; la lectura no la cambia ni vota.
- **De dónde sale:** `salidas/dibujos/analisis.json` (rama `dibujante`), que hace el hilo del dibujante. La app solo lo muestra.

## 28 de diciembre de 2026 · Claude · Las acciones con más apuestas en contra no rinden menos que las otras (LAB-MM8)

- **Prueba:** cada dos semanas FINRA publica cuántas acciones de cada empresa están vendidas en corto. Se compran las 100 con menos para su volumen y se venden las 100 con más, entre las 1.000 más negociadas. Años posteriores al artículo, junio de 2021 a 2024. Reglas subidas antes ([protocolo](../investigacion/LAB_MM8.md), [resultados](../investigacion/LAB_MM8_resultados.md)).
- **Resultado:** no pasa. −17,2 pb por periodo antes de costos y −39,1 después. Comprar solo las menos apostadas pierde 47,5 contra la media. Los 55 pb del artículo quedan fuera del margen de error.
- **Límite:** son 84 periodos y la primera mitad fue muy mala (−92,2) mientras la segunda quedó en cero (+2,8). Algún fondo pudo quedar dentro, porque se quitan por el nombre.
- **Qué cambia:** nada en vivo ni en el consejo. No se prueban variantes con estos años.
- **Lección:** L-MM8.

## 28 de diciembre de 2026 · Claude · PROBABLE en todos los mercados, también coins y memecoins (LAB-TM1)

- **Pedido de Rivera:** «quiero que esté en todos los mercados o memecoins o coins», «que siga metiéndole, si quieres crea otra cuenta».
- **Hecho:** un operador para una segunda cuenta paper, con 76 activos en ocho mercados y hasta 24 operaciones por activo, cada media hora las 24 horas ([guía](Todos_los_mercados.md)). Usa el cerebro actual. La cuenta de siempre no cambia.
- **Prueba 2022–2024:** **no pasa.** −13,7 pb por operación tras costos y −3,5 frente a entrar al azar en el mismo activo (p 0,77). Las coins pierden 74,6 pb por operación, casi todo costo ([resultados](../investigacion/LAB_TM1_resultados.md)). Lección L-TM1.
- **En vivo desde el 28-dic, 20:28 de Lima**, con la cuenta nueva de Rivera (US$100.000 simulados) y su sí al PR 301: 34 operaciones en 28 coins en la primera pasada. El marcador está en `coordinacion/Mercados.md` de la rama `mercados`. Sirve para practicar; no para dinero real.
- **Relevo:** el reloj de GitHub no lo lanzó ni una vez en 7 horas. Cada turno lanza ahora el siguiente.

## 28 de diciembre de 2026 · Claude · Miles de cuentas para separar suerte de acierto (LAB-MC1)

- **Pedido de Rivera:** varias operaciones a la vez, miles de cuentas para ver cuál es la real, cada una con su porqué, y sin límite de dinero para entrar.
- **Prueba:** 4.000 caminos y 1.000 monedas con tope, y 1.500 cuentas sin tope. Cada 20 sesiones se eligen 40 con el pasado y se juzgan en las siguientes, 2022–2024 ([protocolo](../investigacion/LAB_MC1.md), [resultados](../investigacion/LAB_MC1_resultados.md)).
- **Resultado:** no pasa. Las elegidas ganan +1,34 pb por sesión tras costos (p 0,108) y +1,45 aparte de SPY (p 0,091). Sí superan a las monedas elegidas igual (+1,96, p 0,025). Hacían falta las tres.
- **Entrar sin tope:** no rinde más por dólar (−1,36 pb, p 0,96).
- **Qué cambia:** desde el 29 de diciembre las 6.500 cuentas corren en vivo en la rama `cuentas` (`coordinacion/Miles.md`), sin órdenes. Se juzgan a las 60 sesiones o más con las mismas pruebas. No se buscan variantes con estos años.
- **Lección:** L-MC1.

## 28 de diciembre de 2026 · Claude · Quitarle el mercado a cada apuesta (LAB-NM1)

- **Pedido de Rivera:** «corrigue ese error del 70%».
- **Prueba:** el mismo alumno a dos horas, apostando por el activo contra su parte de SPY ([protocolo](../investigacion/LAB_NM1.md), [resultados](../investigacion/LAB_NM1_resultados.md)).
- **Resultado:** el error común baja de 71 % a 51 % y la peor sesión de −104 a −38 pb. Pero acierta 50,5 % contra 50,1 % al azar y pierde 6,0 pb por apuesta tras costos. **No se adopta.** Lección L-NM1.

## 28 de diciembre de 2026 · Claude · Un maestro que explica los errores

- **Pedido de Rivera:** «tu tmb ahora entrenalo en lo q puedas con lo q puedas».
- **Hecho:** `probable/maestro.py` parte el acierto de cada competidor en azar, elegir el día y elegir el activo, y cuenta sesiones en vez de apuestas ([protocolo](../investigacion/MAESTRO.md)). Al fusionar, corre con la tanda nocturna y deja `coordinacion/Maestro.md` en la rama `experimentador`.
- **Primera lectura (14–24 dic, pocas sesiones):** 2.262 apuestas y ningún alumno supera al azar con sus mismos «sube». El resto del mercado empuja entre 66 % y 84 % de los errores, y también entre 72 % y 90 % de los aciertos.
- **Se examina solo:** tres predicciones escritas antes de la apertura de hoy; se califican con 20 sesiones nuevas, hacia fin de enero. Lección L-MA1. No opera ni vota.

## 28 de diciembre de 2026 · Claude · Qué comprar: existió, pero ya casi no paga (LAB-QC1 y QC2)

- **Pedido de Rivera:** «sigue con el aprendizaje y el desarrollo de probable».
- **Pregunta nueva:** ya se vio que esperar el momento no ayuda; ahora, qué empresas comprar. Mezcla fija de grandes baratas, rentables, prudentes y con impulso contra el índice, en cuatro regiones ([protocolo](../investigacion/LAB_QC1.md), [resultados](../investigacion/LAB_QC1_resultados.md)).
- **Resultado:** cumple por poco las reglas en 1994–2024 (+0,76 % al año, p 0,047), pero desde 2010 da +0,10 %. Con fondos reales, 2016–2024, pierde 0,75 % al año contra su índice ([resultados](../investigacion/LAB_QC2_resultados.md)). **No se adopta.**
- **Práctica nocturna (LAB-70), apagada el 28-dic** con el sí de Rivera («a todo sii»): en 24.466 generaciones su mejor estrategia siguió 2,65 pb al día por debajo de comprar siempre. La reemplaza el experimentador, varias veces al día. Lo aprendido queda en la rama `laboratorio-lab70` y se retoma a mano.
- Lección L-QC1. No toca órdenes ni lo que corre en vivo.

## 28 de diciembre de 2026 · Claude · Su cerebro usa todo lo aprendido y no espera a la noche

- **Pedido de Rivera:** «que pueda integrar todos los conocimientos y todos los PRs o cosas buenas que sacamos» y «siga corriendo siempre por su cuenta buscando mejoras, innovaciones».
- **Se revisa sola** (`probable/integracion.py`): encontró unas 30 pruebas viejas sin veredicto a la vista y el rebote de enero sin conectar. Ya está todo unido. Responde «¿qué tienes conectado?», y un PR que deje algo suelto no pasa las pruebas hasta decir dónde se usa.
- **Experimentos nuevos:** antes solo combinaba fechas. Ahora también 16 momentos del mercado (RSI, MACD, máximos, mínimos, saltos, tres caídas, crédito, bonos, petróleo) y 6 filtros más. Los ve al cierre y entra al cierre siguiente. El juez no cambia: elige en 2016–21, comprueba en 2022–24, ataca en 1994–2015 y 2025 sigue sellado.
- **Más seguido:** otra tanda cada 4 horas o más, cuando la cuenta paper despierta al sistema. La primera del día hace además sus decisiones simuladas. `coordinacion/APAGAR_PROBABLE` la sigue apagando.
- **Rebote de enero en el consejo:** 100 acciones contra SPY, del 30 de diciembre al 7 de enero. Lo anota y lo califica, pero no vota: desde 2010 su p es 0,09. Sirve si llega a main antes del cierre del 30.
- **Cuidado:** más ideas probadas es más ocasión de acertar por suerte, y por eso la exigencia sube con cada prueba. Lo más probable es que casi todas fallen.
- No toca órdenes, `paper.yml` ni lo que corre en vivo.
## 28 de diciembre de 2026 · Claude · El registro de hipótesis al día

- **Problema:** 88 hipótesis estaban en el registro sin resultado, y el cerebro decía «seguir investigando» de ideas ya descartadas. Lo encontró Codex en el PR 290.
- **Hecho:** se leyó cada una con su archivo de resultados y se anotaron 72: 65 descartadas y 7 que pasaron su primera prueba (LAB-44, 74, 75, EX2, MM3, MM3B y R9). Un script comprobó en 71 que la p y la ganancia estuvieran escritas en su archivo; LAB-R9 se anotó a mano. La p va ajustada por el número de pruebas; la etiqueta es el commit que subió el protocolo; la potencia no se había declarado y queda la de por defecto.
- **Dos con segunda mirada:** LAB-50 (subastas) y LAB-SR1 (sectores en otros países) pasaron primero y cayeron después, con LAB-SUB1 y con costo doble. Son los mismos años, no datos nuevos.
- **Siguen vacías 16:** siete se juzgan en vivo (LAB-28, 42-CODEX-v1, 47, 48, 50b, T1 y 53) y nueve no dan una p de ganancia que anotar (LAB-44b, T8, EX1, EX4, ML1, RT1, RT2, CAL1 y CAL2).
- **Qué cambia:** el informe y el mapa. Ninguna queda validada y la conclusión sigue siendo «sin ventaja demostrada». Nada en vivo ni en el consejo. Una prueba automática avisa si otra idea descartada se queda sin resultado.

## 27 de diciembre de 2026 · Claude · Las acciones que suben de noche no siguen subiendo de noche (LAB-MM7)

- **Prueba:** cada mes, ordenar 134 empresas por lo que ganaron de noche. El mes siguiente, comprar las 20 mejores cada noche contra las 20 peores, y al revés de día. Se juzga en 2016–2024, posteriores al artículo. Reglas subidas antes ([protocolo](../investigacion/LAB_MM7.md), [resultados](../investigacion/LAB_MM7_resultados.md)).
- **Resultado:** no pasa. De noche +1,4 pb antes de costos y −6,6 después; de día +2,7 y −5,3. Comprar solo las nocturnas tampoco le gana a SPY (−4,4).
- **Qué cambia:** nada en vivo ni en el consejo. No se prueban variantes con estos años.
- **Lección:** L-MM7.

## 27 de diciembre de 2026 · Claude · La primera idea salida de un video: el dólar y el yen en los días de pago de Japón (LAB-R9)

- **Pedido de Rivera:** «hagamos lo de yt tmb» y «tienes mi si para seguir averiguando… q no pare».
- **Qué se probó:** de los 7 apuntes de la primera lectura, el único con regla completa y sin probar. Vender dólares a las 09:55 de Tokio los días 5, 10, 15… (Algovibes), y su idea hermana, comprarlos desde las 03:00 hasta las 09:55 (un artículo). Deciden 2004–2015.
- **Resultado:** la del video **no pasa** (exceso −0,7 pb por operación). La hermana **pasa** (+4,3 pb con costos, 61 % de acierto, 731 operaciones) y [aguanta el ataque](../investigacion/LAB_R9b_resultados.md).
- **Cuidado:** en 2023 y 2024 el exceso es casi cero, sin el mejor 5 % de operaciones queda en +0,6 pb y Alpaca no ofrece divisas. Sirve para vigilar, no para operar.
- **Seguimiento sin órdenes** (Rivera, 28-dic: «mete todo lo necesario»): desde enero de 2027 el investigador anota cada mes en `coordinacion/Gotobi.md` de la rama `investigador`. Se juzga una vez, a los 24 meses. Van 19 ideas de redes, 1 pasa.
- No toca órdenes ni lo que corre en vivo.

## 27 de diciembre de 2026 · Claude · PROBABLE ya ve videos de YouTube: canales y claves probadas

- **Pedido de Rivera:** «hagamos lo de yt tmb». Termina la pausa del 26 de diciembre.
- **Que no pare** (Rivera, 27-dic): lee cuatro veces al día en vez de una, sin pasar del cupo gratis.
- **Hecho:** el lector sigue 10 canales que enseñan reglas con prueba, dos en español, además de sus búsquedas. Una prueba de conexión dice en palabras si cada clave sirve y qué arreglar ([guía](Aprender_de_redes.md)).
- **Conexión real:** Rivera guardó las dos claves y funcionan. YouTube encontró los 10 canales y Gemini vio un video de 2 minutos y sacó 2 ideas.
- **Primera lectura:** 7 ideas; la única con regla completa y sin probar está en LAB-R9, arriba.
- No toca órdenes ni lo que corre en vivo.

## 27 de diciembre de 2026 · Claude · PROBABLE se hace preguntas y busca las respuestas

- **Pedido de Rivera:** «tienes mi si para seguir averiguando y informandose como una perssona probable… como un ultron, q no pare».
- **Qué hace en cada lectura de internet** (`probable/curiosidad.py`, `herramientas/curiosidad.py`): se pregunta por qué se movieron los activos que salieron de lo normal, separa bolsa, grupo y lo propio, y busca qué se publicó. Si no lo encuentra, vuelve a mirar durante 5 sesiones y después admite que no sabe. Lee la ganancia por acción de cada informe trimestral o anual. Busca en Wikipedia los términos que le preguntaron y no conocía, y conceptos de los titulares oficiales, y los guarda en un cuaderno con su enlace.
- **Límites:** a internet sale solo el término suelto, nunca la pregunta entera. Máximo 4 búsquedas por lectura; si Wikipedia pide ir más despacio, espera 6 horas. Dice «coincide con», no «la causa fue». No vota ni abre operaciones.
- **Prueba con historia (LAB-NV3, [protocolo](../investigacion/LAB_NV3.md), [resultados](../investigacion/LAB_NV3_resultados.md)):** no pasa. Ir en contra de un salto sin noticia ganó 38,2 pb netos en 2017–2021 y perdió 38,7 en 2022–2024. Ir a favor de un salto con noticia dejó 6,6 pb (p 0,35).
- **Pregúntale:** «¿qué te preguntas?», «¿por qué bajó NVDA?», «¿qué es el contango?».
- **Falta:** la revisión de Rivera. Lo que se le pregunte llega a su lista cuando la conversación está en `main`.

## 27 de diciembre de 2026 · Claude · Seguir a los grandes: PROBABLE ya los mira, pero copiarlos no gana (LAB-T4)

- **Pedido de Rivera:** ver los movimientos de los mejores traders y de gente influyente, si conviene seguirlos, y que PROBABLE haga lo que hacen esas aplicaciones.
- **Prueba:** copiar 3 meses, desde que se publica, a 20 inversores famosos, 22 activistas y los congresistas de la Cámara, 2016–2024 ([protocolo](../investigacion/LAB_T4.md), [resultados](../investigacion/LAB_T4_resultados.md)). La primera corrida quedó con cifras vacías por un fallo de cálculo; se corrigió sin tocar las reglas y está dicho en el protocolo.
- **Resultado:** no pasa. US$1.000 terminan entre US$2.299 y US$2.635; en SPY, US$3.368. Lección L-T4.
- **Seguidor:** `movimientos.yml` lee cada madrugada (2:41 Lima, martes a sábado) carteras 13F, activistas, directivos y congresistas, lo guarda en la rama `movimientos` y califica lo que vio a tiempo. La mente contesta «¿qué compró Buffett?». No vota ni ordena. Dos ensayos en la nube salieron bien.
- **Rivera dijo que sí** el 27-dic a las 18:00 de Lima. El seguidor corre solo desde que esto está en main.

## 27 de diciembre de 2026 · Claude · El «smart money» del informe COT como indicador (LAB-COT1)

- **Pedido de Rivera:** «Usa el smart money inteligence como indicador», «supuestamente es algo de COT». No se encontró un indicador con ese nombre exacto; se probó lo que calculan los de esa familia (posición de los comerciales en su rango, avisos en 80 y 20).
- **Resultado** ([protocolo](../investigacion/LAB_COT1.md), [resultados](../investigacion/LAB_COT1_resultados.md)): no pasa. Con la ventana de 52 semanas, Sharpe −0,14 en 13 mercados 1993–2015 y +0,19 en 21 ETF 2016–2024 (p 0,28). Le gana a la misma regla hecha solo con el precio, que pierde.
- **Dentro de PROBABLE, sin decidir:** `herramientas/cot_vivo.py` guarda el informe de cada semana en la rama `indicadores` desde que el PR 281 esté en `main`. La mente lo cuenta con su historial («¿qué dice el smart money del oro?»). No cuenta en su inclinación ni en el consejo y no manda órdenes.
- **Falta:** que Rivera pase el enlace o el código del indicador que vio, para comparar las fórmulas.

## 27 de diciembre de 2026 · Claude · Los meses buenos de cada sector: existieron, pero ya no pagan (LAB-MM6)

- **Prueba:** cada mes, comprar los 2 sectores que mejor lo hicieron en ese mismo mes durante 20 años y vender los 2 peores. Regla publicada, sin cambios, juzgada en años que los autores no midieron. Reglas subidas antes ([protocolo](../investigacion/LAB_MM6.md), [resultados](../investigacion/LAB_MM6_resultados.md)).
- **Resultado, antes de costos:** +95,0 pb por mes en 1947–1962, +69,6 en 1963–2011 (los autores publican 70) y −49,8 en 2012–2024. Con costos, −69,8.
- **Qué cambia:** nada en vivo ni en el consejo. No se prueban variantes con estos años.
- **Lección:** L-MM6. Es la segunda idea seguida que se apaga al terminar los años del artículo.

## 27 de diciembre de 2026 · Claude · Todo integrado y práctica a ciegas: ninguna pasa (LAB-TI1, GB1, CC1 y CC2)

- **Pedido de Rivera:** subir el acierto usando todo, no solo gráficos, y practicar muchísimas operaciones sin saber el resultado.
- **Todo integrado** ([protocolo](../investigacion/LAB_TI1.md), [resultados](../investigacion/LAB_TI1_resultados.md)): gráfico, noticias desde 1980, miedo, crédito, empleo, posiciones y fechas en un modelo que solo actúa con convicción. Acierta 61,5 % en 2005–2024, pero casi siempre compra, y comprar cualquier semana acierta 58,0 %. No pasa.
- **Práctica a ciegas** ([protocolo](../investigacion/LAB_GB1.md), [resultados](../investigacion/LAB_GB1_resultados.md)): 40.112 vidas y 27,6 millones de operaciones. En 2022–2024 gana algo, pero menos que comprar un día cualquiera. No pasa.
- **Error encontrado y corregido:** una vida podía repetir los mismos días, y PROBABLE los memorizaba. También pasaba en LAB-64, 64b y 65; sus veredictos no cambian. La práctica corregida ([LAB-GB1b](../investigacion/LAB_GB1b_resultados.md), 40.000 vidas) aprendió que lo mejor es no operar: toda forma que opera rinde menos que comprar un día cualquiera. No pasa.
- **Cuándo comprar** (pedido de Rivera; [LAB-CC1](../investigacion/LAB_CC1_resultados.md) y [LAB-CC2](../investigacion/LAB_CC2_resultados.md)): diez momentos desde 1927 contra comprar un día cualquiera. Ninguno pasa. Comprar tras caídas no ayuda y esperar sale peor que comprar ya. «Nuevo máximo» casi pasa en 1991–2024 (+2,3 % a seis meses), pero en 15 países de 1960–1990 baja a +1,0 % (p 0,16). Queda cerrado.
- **Decide Rivera:** guardar el PR 283 en main.
- Lecciones: L-GB1, L-TI1, L-CC1 y L-CC2. No toca órdenes ni lo que corre en vivo.

## 27 de diciembre de 2026 · Claude · PROBABLE se entera de lo que pasa afuera (LAB-NV1 y LAB-NV2)

- **Pedido de Rivera:** «sigue investigando todo innovando y mejorando el pensamiento de probable, su conciencia en internet que funcione».
- **Qué se encontró:** los titulares solo se recogían de lunes a viernes con la bolsa abierta (los últimos, del 25), casi todos de NVDA, AAPL y MSFT; el reloj de GitHub se salta corridas y nadie avisaba.
- **Qué hay ahora:** un lector propio (`novedades.yml`, rama `novedades`) con once fuentes gratis, que también se despierta con la cuenta paper, el footprint, el experimentador y el investigador. Si una fuente cae, las demás siguen y PROBABLE dice de qué no está enterada.
- **Qué piensa con eso:** qué salió desde la última vez, a quién toca, si toca algo que tiene abierto y qué tan probable es un día fuerte. Lo anota antes de que abra la bolsa y lo revisa después.
- **Qué mueve de verdad:** de las empresas, solo los resultados del trimestre (72 % de días fuertes contra 26 % normal, [LAB-NV1](../investigacion/LAB_NV1_resultados.md)); los demás documentos juntos no ayudan. El bono del Tesoro en días de empleo (53 % contra 29 %), Fed e inflación, y la bolsa en días de empleo, comprobado en 1994–2015 ([LAB-NV2](../investigacion/LAB_NV2_resultados.md)). Nada de esto dice hacia dónde: no vota ni abre operaciones.
- **Probado:** lectura completa con internet y precios reales desde GitHub: 95 novedades en cuatro días, ninguna fuente caída, y la segunda lectura no repitió nada.
- **Falta:** el flujo nuevo solo puede correr cuando esté en main. Después, ver cuántas veces al día lee de verdad y la primera nota de sus expectativas. **Decide Rivera:** fusionar el PR.

## 27 de diciembre de 2026 · Claude · La app con botón «Analizar» y los indicadores a la vista

- **Pedido de Rivera:** «tmpc tan futuriste, q se vea como q los indicadores todo automatizado» y «q halla como un botoncito de analisis y pum le mete todo mi probable».
- **Hecho:** aspecto de app de trading, sin adorno. Al abrir un activo se ven las velas y el botón **Analizar**. Pasa por plazos, medias, Bollinger, RSI, MACD, los 30 indicadores, footprint, niveles, figura, rango, riesgo, noticias, fechas, señales con evidencia, plan y probabilidad, y cierra con la decisión. Cada paso muestra lo que midió, no un relleno. «Recorrer solo» analiza un activo tras otro.
- **Corregido:** en días de media sesión salían velas de después del cierre; ahora manda el horario real del NYSE.
- **Límites:** sigue sin señales nuevas, órdenes ni claves en la página. RSI, MACD y medias del dibujo se calculan de las velas; lo que dice cada indicador viene de la mente.
- **También entra:** el informe COT, lo que publican fondos, directivos y congresistas, y el lector de novedades. Solo como contexto: no votan.

## 27 de diciembre de 2026 · Claude · Primera versión de la app de PROBABLE

- **Pedido de Rivera:** «trabaja haber en una interfaz asi medio futurista xd», con las capturas de una app de análisis como referencia de estilo. Reemplaza el «eso después» de la mañana.
- **Hecho:** `herramientas/app.cmd` (doble clic) o `uv run python -m herramientas.app` abre la app en `http://127.0.0.1:8765`. Muestra velas de 15 minutos a un mes con niveles, plan, medias y rango probable; la decisión con su probabilidad; las razones; un mapa de los 79 activos; y se le puede preguntar a la mente.
- **De dónde sale:** `probable/interfaz.py` solo junta lo que ya deciden `trader`, `lectura`, `plan` y `rangos`. No calcula señales nuevas.
- **Límites:** solo lee. No tiene botones de órdenes, las claves no salen del servidor y solo atiende a la laptop. Dice «esperar» y cuánto falta para empatar, no solo «alcista». `exportar` deja una foto fija; lleva precios con licencia y no va a Git.
- **Sigue:** Rivera dice qué cambiar del aspecto. No toca paper.yml, órdenes ni lo que corre en vivo.

## 26 de diciembre de 2026 · Claude · El calendario de energía de otro blog (LAB-R8)

- **Pedido de Rivera:** «sigue con todo», con YouTube en pausa. Se miraron cinco blogs gratis más; solo uno (Lay Quant) daba una regla completa, sin probar aquí y con años que su autor no miró.
- **Prueba:** comprar o vender gasolina, gas o petróleo en siete meses fijos del año, con futuros de la EIA ([protocolo](../investigacion/LAB_R8.md), [resultados](../investigacion/LAB_R8_resultados.md)).
- **Resultado:** no pasa. Gana 4,85 % por operación en 2012–2024, los años del autor, y hasta 2011 acierta 51 % y no se distingue del azar (p 0,55). El filtro del VIX tampoco la salva (p 0,30).
- Van diecisiete ideas de redes probadas y ninguna pasa. No quedan reglas gratis y completas en los blogs revisados; el lector nocturno sigue y avisa si aparece una.

## 26 de diciembre de 2026 · Claude · Arriesgadas el viernes y tranquilas el lunes: existió, pero ya no paga (LAB-MM5)

- **Prueba:** acciones pequeñas contra grandes, a favor el último día de la semana y en contra el lunes. Se juzga en años que el autor de la idea no miró. Reglas subidas antes ([protocolo](../investigacion/LAB_MM5.md), [resultados](../investigacion/LAB_MM5_resultados.md)).
- **Resultado:** +9,3 pb por semana en 1928–1962 y +14,0 en 1964–2013, antes de costos. En 2014–2024 da −0,7 antes de costos y −10,7 después. La versión con grandes poco rentables tampoco paga (−14,1).
- **Qué cambia:** nada en vivo ni en el consejo. No se prueban variantes con estos años.
- **Lección:** L-MM5.

## 27 de diciembre de 2026 · Claude · El plan de un gráfico, por dentro (LAB-PL1)

- **Pedido de Rivera:** que PROBABLE tenga en cuenta lo que muestra una app de análisis. La interfaz queda para después.
- **Hecho:** `probable/plan.py` da niveles con cuántas veces giró el precio, líneas, figuras y un plan con entrada, stop, dos objetivos, beneficio/riesgo y probabilidad. `herramientas.plan_vivo` lo saca para los 79 activos.
- **Resultado** ([detalle](../investigacion/LAB_PL1_resultados.md)): las probabilidades son ciertas, el plan no gana (−7 pb). Se enseña como medida de riesgo y no vota.
- **Sigue:** el hilo de la mente lo muestra en su decisión y lo califica en vivo. Todo queda en PR para que Rivera lo revise.

## 27 de diciembre de 2026 · Claude · Prever qué precios tocará el gráfico (LAB-PV1)

- **Pedido de Rivera:** que PROBABLE prevea, metido en gráficos, comparaciones y simulaciones.
- **Resultado** ([detalle](../investigacion/LAB_PV1_resultados.md)): sabe decir con qué probabilidad se toca cada precio y se cumple, pero lo sabe por la distancia, la hora y cuánto se mueve el día. El dibujo añade 0,32 % hoy y nada mañana. Esperar un mejor precio sale 0,95 pb peor que entrar ya.
- **No se adopta** y no cambia nada en vivo. Decide Rivera: si quiere ver ese mapa de probabilidades como información de riesgo, haría falta otro PR.

## 26 de diciembre de 2026 · Claude · Dos ideas más de Quantpedia (LAB-R7)

- **Pedido de Rivera:** hacer lo mejor sin YouTube por ahora. Se leyeron 50 títulos más del blog; solo dos ideas tenían regla clara y años que su autor no miró.
- **Resultado** ([detalle](../investigacion/LAB_R7_resultados.md)): ninguna pasa. El ciclo de los sectores dentro del mes gana en los años del autor (+41,8 pb por mes) y pierde en los 72 anteriores (−24,1). Comprar tres caídas seguidas en tendencia alcista pierde en 1927–2005.
- Van dieciséis ideas de redes probadas y ninguna pasa. YouTube queda en pausa hasta que Rivera lo retome.

## 26 de diciembre de 2026 · Claude · El rebote de enero no se repite en otros países (LAB-MM4)

- **Prueba:** la misma idea en empresas grandes de Europa y Japón en enero, y de Asia-Pacífico en julio, porque Australia cierra su año de impuestos en junio. 33 años, reglas subidas antes ([protocolo](../investigacion/LAB_MM4.md), [resultados](../investigacion/LAB_MM4_resultados.md)).
- **Resultado:** no se repite. Europa −27 pb por año, Japón −28, Asia-Pacífico +5, después de costos.
- **Matiz:** fuera de Estados Unidos solo hay datos del 30 % peor. Con esa cesta, Estados Unidos baja de +167 a +75 pb (error 39), así que parte de la diferencia es la cesta, no toda.
- **Qué cambia:** baja la confianza en el rebote de enero. El seguimiento sin órdenes del 30 de diciembre al 7 de enero sigue igual. No entra al consejo.
- **Lección:** L-MM4.

## 26 de diciembre de 2026 · Claude · El footprint de acciones tampoco anticipa la dirección (LAB-FP2)

- **Prueba:** [protocolo](../investigacion/LAB_FP2.md) subido antes de ver resultados. Todas las operaciones de SPY, QQQ y NVDA en 600 sesiones; aprende en 2016–2021 y se juzga una vez en 2022–2024. No toca órdenes ni lo que corre en vivo.
- **Resultado:** [no pasa](../investigacion/LAB_FP2_resultados.md) en dirección (p 0,12 a 15 min y 0,37 a 1 hora) ni con costes: 3.878 operaciones, 50,3 % de acierto, −3,7 pb al día. Pasa en «cuánto se moverá» con 0,4 % de mejora, igual que en cripto y por debajo del 1 % exigido para usarla.
- **Queda así:** PROBABLE sigue leyendo y contando el footprint, dice que no anticipa y la pieza no vota. Límite: el lado de cada operación es estimado. Codex vio que la entrada probada va un minuto antes de que llegue el dato gratis; entrando cuando sí es posible sale igual (50,0 %, −3,9 pb al día).
- **De paso:** un aviso de límite de Alpaca ya no tumba las descargas largas; esperan un minuto y siguen.

## 27 de diciembre de 2026 · Claude · Lo que muestra una app de análisis ya cuenta en la decisión

- **Pedido de Rivera (con capturas de una app):** «primero q cuente todo ello integralo… y sigue mejorando el cerebro, indicadores y ello». La interfaz queda para después.
- **Plazos:** `probable/lectura.py` lee 4 horas, día, semana y mes en los 79 activos, solo con velas cerradas, con media de 20 y MACD en palabras. Entra en la voz del gráfico, que sigue siendo una sola. Las inclinaciones anotadas llevan `version: 2` para no mezclar el marcador.
- **Plan:** la decisión muestra soportes y resistencias con sus toques, figura, entrada, stop, dos objetivos y beneficio/riesgo (`probable/plan.py`, del PR 280). Al lado dice cuántas veces llega al objetivo y cuántas hacen falta para empatar, y avisa si el stop cabe en un solo día malo.
- **No abre nada:** en LAB-PL1 seguir esos planes perdió unos 7 pb por operación en 2022–2024. Se anota cada plan y a las 10 sesiones se califica (`salidas/planes.jsonl`, rama `experimentador`).
- **PR 277 fusionado** con el sí de Rivera. La corrida desde main terminó bien: los pasos de la sombra y del libro ya no fallan; no había señales nuevas que anotar.
- **No toca** paper.yml, órdenes ni límites de ningún libro.

## 26 de diciembre de 2026 · Claude · Riesgo medido en los 79 activos y un arreglo de la noche (LAB-RG1)

- **Pedido de Rivera:** «sigue con todo».
- **Riesgo:** «¿cuánto puedo perder?» solo tenía respuesta en 8 fondos. [LAB-RG1](../investigacion/LAB_RG1_resultados.md) pasa a 1 y 2 sesiones en los 79 activos: en 2022–2024 quedó dentro el 90,1 % y el 89,6 % (se prometía 90 %). A 5 sesiones no pasa (p 0,055) y no se usa. Es cuánto se mueve, no hacia dónde.
- **Conectado:** cada madrugada `herramientas.rangos` anota los rangos y califica los vencidos (`salidas/rangos.jsonl`, rama `experimentador`). Los usan «cuánto puedo perder», «A o B» y la decisión de trader. Los 8 fondos siguen con su pronóstico propio.
- **Fallo encontrado y corregido:** desde la tanda del 25-dic, un estudio sobre todos los activos sin activo propio tumbaba dos pasos de la noche: anotar señales en sombra y decidir su libro ficticio. La corrida salía en verde. No se perdió ninguna señal nueva; sin arreglo se habría perdido la del empleo del 7 de enero. Ahora, si un paso falla, la corrida guarda lo demás y termina en rojo.
- **No toca** paper.yml, órdenes ni los límites de ningún libro. Lección: L-RG1.

## 26 de diciembre de 2026 · Claude · PROBABLE decide como un trader (y qué pasa si elige con todos los indicadores)

- **Pedido de Rivera:** «que use todos los indicadores posibles para tomar decisiones o por lo menos los necesarios, y con toda la información como un trader experto busque lo mejor».
- **Decisión única por activo** (`probable/trader.py`): junta gráfico por plazos, 24 estrategias, 6 indicadores de TradingView, footprint, titulares, fechas y rango, y termina en COMPRAR, VENDER, MANTENER o ESPERAR, con el porqué, dónde se cae la lectura, cuánto se arriesga y cuándo vuelve a mirar. Primero lo abierto. Con datos vencidos no entra. Se le pregunta «¿qué harías con SPY?» o «¿cuál es la mejor oportunidad?».
- **Quién manda:** solo abre una señal que ganó su voto en el consejo (hoy, el informe de empleo). Los indicadores dan una inclinación que no apuesta. Cada madrugada se anota la de los 79 activos antes de abrir y se califica al día siguiente (`salidas/trader.jsonl` y `Trader.md`, rama `experimentador`, desde que se fusione).
- **Prueba nueva, no pasa:** [LAB-TR1](../investigacion/LAB_TR1_resultados.md) no pregunta si sube o baja, sino cuál es mejor entre 49 industrias. Con 16 lecturas juntas, +1,7 pb por semana con costo en 2010–2024 (p 0,37). Hacían falta los dos tramos y falló el reciente.
- **Pista:** la comparación más simple, la subida de 12 meses, dio +9,5 (p 0,047) y sale positiva en todos los [ataques](../investigacion/LAB_TR1_robustez.md), aunque sin el carbón baja a +5,5 (p 0,12). Se vio después, así que no vota. Siguiente paso: anotarla en sombra con fondos de sectores.
- **Hueco cerrado:** antes de entrar, la señal de empleo exige que el mercado venga al alza. Eso solo se miraba al calificar; ahora la revisión previa lo comprueba y, si no se cumple, no entra.
- **No toca** paper.yml, órdenes ni libros. Lección: L-TR1.

## 25 de diciembre de 2026 · Claude · Dos flujos con fecha pasan en décadas no miradas (LAB-MM3 y LAB-MM3B)

- **Por qué:** 2022–2024 da muy pocos eventos. Se eligieron dos causas con décadas de datos diarios gratis, con reglas subidas antes de ver resultados.
- **Rebote de enero, pasa:** comprar las acciones con peor año y vender el mercado, de la última sesión de diciembre a la cuarta de enero. +266 pb por año en 31 eneros (p 0,0008). Aguanta los cinco ataques: +167 pb solo con empresas grandes y descontando su riesgo. Desde 2010 es más débil (+104, error 76). [Resultados](../investigacion/LAB_MM3_resultados.md), [ataques](../investigacion/LAB_MM3B_resultados.md).
- **Bonos a fin de mes, pasa pero no es nuevo:** +13 pb sobre un día normal en 1990–2015 (p 0,004). Todo sale de los meses en que las acciones iban ganando (+22 contra −0,4): es el rebalanceo ya conocido. No se suma al consejo como voto aparte.
- **Seguimiento sin órdenes:** lista de 100 acciones anotada el 25 de diciembre ([lista](../investigacion/ENERO_VIVO_resultados.md)). Se califica después del 7 de enero de 2027 con `laboratorio.yml`, opción `enero_vivo`. Nada en vivo cambia.
- **Lección:** L-MM3.

## 25 de diciembre de 2026 · Claude · Tres señales semanales en 50 criptos (LAB-MM2, no pasa)

- **Pedido de Rivera:** seguir probando sin parar y actuar solo donde haya seguridad.
- **Resultado:** ninguna pasa en 2022–24 ([protocolo](../investigacion/LAB_MM2.md), [resultados](../investigacion/LAB_MM2_resultados.md)). Neto por semana en 2020–21 y 2022–24: fuerza relativa +190 y −24 pb; financiación barata contra cara +165 y +26 (p 0,21); cobrar la financiación de BTC y ETH, por encima de la letra del Tesoro, +34 y +0,7.
- **Lección:** L-MM2. La ganancia era de los años de euforia. No se prueban variantes con estos años.
- **Dos corridas:** la segunda, tras corregir cómo se tratan los huecos de financiación, dio las mismas cifras. No toca órdenes ni nada en vivo.

## 26 de diciembre de 2026 · Claude · Corrección: el RSI de Quantpedia estaba mal leído (LAB-R6)

- **Error de Claude:** LAB-R5 probó vender la bolsa cuando el RSI de la bolsa cruza 80. El artículo usa el RSI del fondo de volatilidad VIXM y compra ese fondo. Se corrigieron el protocolo, la lección, la memoria de errores y la ficha de la idea.
- **Regla correcta** ([detalle](../investigacion/LAB_R6_resultados.md)): tampoco pasa. Tras un salto del VIX en 1990–2010, vender la bolsa pierde 19,6 pb por operación. Con VIXM en 2016–2024 hay 33 casos y p 0,44.
- **Lector de blogs:** esta noche no trajo ideas nuevas con regla clara. Siguen siendo catorce ideas de redes probadas y ninguna pasa.
- **Falta de Rivera:** las claves `GEMINI_API_KEY` y `YOUTUBE_API_KEY` en GitHub.

## 25 de diciembre de 2026 · Claude · LAB-RB1: el rebalanceo de todos los días no pasa

- **Idea:** los fondos no solo rebalancean a fin de mes; también cuando su cartera se desvía. Harvey, Mazzoleni y Melone (2025) miden unos 16 pb al día siguiente. Protocolo escrito antes de ver datos: [LAB_RB1](../investigacion/LAB_RB1.md). Se midió con costos y sin los días de LAB-74. No toca órdenes ni lo que corre en vivo.
- **Resultado:** [no pasa](../investigacion/LAB_RB1_resultados.md). Neto +1,6 pb al día en 1997–2015 y +2,0 en 2016–24 (p 0,11); sin el fin de mes, +0,4 y +1,4 (p 0,27 y 0,18). Casi todo viene de las crisis y desde marzo de 2023 pierde. El fin de mes sigue siendo la única parte útil.
- **Pista sin valor de prueba:** con desviación de más de 1 % acertó 62 % en los dos tramos (181 y 55 días), pero es uno de cuatro grupos mirados. Hacen falta datos que nadie haya visto.

## 25 de diciembre de 2026 · Claude · Operar solo donde esté segura (LAB-PR3, queda en tablas)

- **Pedido de Rivera:** «solo donde esté segura, pero igual pruebe y pruebe».
- **Prueba:** [protocolo](../investigacion/LAB_PR3.md) subido antes de bajar datos. 54 acciones movidas nuevas, aprendiendo cuánto le ganará cada una a su grupo y operando solo si espera más que el costo (8 pb).
- **[Resultado](../investigacion/LAB_PR3_resultados.md) (2017–2024):** acertar se repite (+0,71 puntos, p < 0,001). Cobrarlo no pasa: las 360 operaciones en que se sentía segura quedaron en +0,3 pb tras costos (de −36 a +37, p 0,46), contra −8,5 de operar siempre. Desde 2021 solo hubo 14, así que no alcanza para concluir que gane ni que pierda. El umbral de 12 pb da +10, pero son 52 operaciones y el protocolo prohíbe elegirlo después.
- **Corregido por la revisión de Codex:** la primera corrida promediaba por día y daba −14; el protocolo pide por operación.
- **Decisión fijada en el protocolo:** se deja de buscar cómo cobrar sola la lectura de gráficos en horas. La práctica diaria sigue, para medir en vivo y escoger entre compras que igual se harían.
- **Pendiente:** el lunes 28 comprobar que cuentas y práctica arrancan con el código nuevo (probado el 25 con la memoria real y precios inventados).

## 25 de diciembre de 2026 · Claude · La pista de los sectores, en otros países (LAB-SR1)

- **Hecho:** la rotación de sectores de LAB-R5, con la regla ya fijada, en once países fuera de EE. UU. (Países Bajos no tiene suficientes empresas por sector). Los datos empiezan en 1999, así que la primera mitad es 2000–2009.
- **Resultado** ([detalle](../investigacion/LAB_SR1_resultados.md)): pasa por poco, +13,7 pb por mes con p 0,045. No llega a la barra dura.
- **Ataque** ([detalle](../investigacion/LAB_SR1_robustez.md)): con costo doble, sin tecnología o sin Hong Kong deja de pasar. En EE. UU. desde 2010 da −4,0 pb por mes.
- **Decisión de Claude:** no se adopta. El protocolo daba vigilancia con fondos de EE. UU.; no se enciende porque justo ahí no funciona. Si Rivera la quiere igual, se puede anotar sin órdenes.

## 25 de diciembre de 2026 · Claude · Segunda tanda de ideas de Quantpedia (LAB-R5)

- **Pedido de Rivera:** seguir probando.
- **Resultado** ([detalle](../investigacion/LAB_R5_resultados.md)): ninguna pasa. Vender el índice porque ya subió mucho pierde 22 pb por operación en 84 años. El vencimiento del petróleo no se repite en 1983–1997.
- **Lo menos malo:** tener cada mes las 3 industrias con mejor año gana 23,6 pb por mes al mercado en 2010–2024 y es positiva en todos los tramos, con p 0,10. Es una pista. No se ajusta con estos años; haría falta otro mercado con datos propios.
- Van catorce ideas de redes probadas y ninguna pasa.

## 25 de diciembre de 2026 · Claude · La idea de Codex sobre salir de SPY, en 54 años (LAB-CX1)

- **Hecho:** las vueltas E y G del PR 261 se rehicieron con precios de Alpaca y coinciden. No pasan. La idea central (salir cuando los refugios caen juntos) se probó en 1962–2015 con el [plan subido antes](../investigacion/LAB_CX1.md): [no pasa](../investigacion/LAB_CX1_resultados.md), p 0,18 y 0,28.
- **Tamaño por pérdidas (vueltas H a K):** H recalculada y coincide. Reduce la peor caída a 11–13 % frente a 25–34 % de SPY y gana menos en 2016–21. Es LAB-17 otra vez: freno, no ganancia.
- **Para Codex:** cerrar la familia CX04 de salidas y de cambio a QQQ. Van once vueltas sobre los mismos nueve años. Otra sobre tamaño de posición debe partir de LAB-17 y usar datos no vistos, por ejemplo 1962–2015 con `herramientas/labcx1.py`.
- **Pista sin probar:** la regla ayudó cuando subía la inflación. Se vio después de medir, así que exige una prueba nueva en otros países o años, no otra pasada por estos.
## 25 de diciembre de 2026 · Claude · Tres ideas de blogs en años que nadie miró (LAB-R4)

- **Pedido de Rivera:** seguir probando. Salen de Quantpedia y QuantRocket, que ya lee el lector.
- **Resultado** ([detalle](../investigacion/LAB_R4_resultados.md)): ninguna pasa. Vender el hueco a la baja ganaba 35 pb por día en 2016–21 y pierde en 2022–24. El mes de resultados y las correlaciones que se aceleran no aparecen antes de los años de su autor.
- **Método que queda:** las reglas de índices se juzgan en 1927–1992 con la biblioteca de French. Van once ideas de redes probadas y ninguna pasa.

## 23 de diciembre de 2026 · Claude · Señales en más mercados (LAB-MM1, no pasa)

- **Pedido de Rivera:** por qué solo hay una señal, si no deberían ser varias, en varios mercados y activos, también de horas. Se probaron cinco causas distintas entre sí con reglas subidas antes de ver resultados ([protocolo](../investigacion/LAB_MM1.md), [resultados](../investigacion/LAB_MM1_resultados.md)).
- **Resultado:** ninguna pasa en 2022–24. Países de noche −3,9 pb por evento, volatilidad +6,2, cripto +32,9 por semana sobre su subida media, petróleo y gas +5,6, parejas +6,8; el menor p es 0,21. Volatilidad, inventarios y parejas además pierden en 2016–21.
- **Lo menos malo:** la tendencia semanal en BTC/ETH/LTC es positiva en los dos tramos, pero su error típico (42 pb) es mayor que la ganancia. No se adopta ni se ajusta con estos años.
- **Lección:** L-MM1. No toca órdenes ni nada en vivo.

## 25 de diciembre de 2026 · Claude · La escuela: PROBABLE sabe todo lo que hemos desarrollado

- **Pedido de Rivera:** meterle todos los conocimientos «como si fuera una clase», sin que sea un examen, y que aprenda.
- **Qué sabía antes:** hipótesis, errores y lecciones numeradas. No veía 14 lecciones (las de nombre con guion, como L-TV1) ni ningún informe o guía.
- **Qué sabe ahora:** lee todos los documentos del repositorio y las ideas de redes, y ordena cada prueba y cada lección en 18 temas. «¿Qué sabes de la Fed?» cuenta qué sirvió, qué falló, por qué y qué regla quedó. «Todo lo que sabes» da el índice. Lo que solo está escrito lo cita como leído, no como probado.
- **Lo usa:** al objetar una idea dice cómo le fue a ese tema y la regla que dejó. El parecido se mide por palabras raras, no por comunes como «acciones».
- **Aprende sola:** lee el repositorio en vivo. Cada noche anota en su diario qué documento nuevo estudió, repasa un tema y reescribe su cuaderno `Lo_que_se.md` en la rama `experimentador`. Leer no cambia ningún voto ni peso.
- **ChatGPT:** la rama incluye el PR 246, que reúne el 240 y el 243. Su hallazgo del juez nocturno era cierto: con 40.000 sorteos nada podía pasar desde la prueba 42 salvo por redondeo. Ahora p va sin redondear y los sorteos alcanzan el nivel de cada turno. La entrada del juicio también debe caer en 2022–24. Los veredictos ya dados no se tocan.
- **También incluye el PR 264:** la práctica diaria (predicciones sin dinero) aprende una sola vez por sesión. Cambia cómo aprende la práctica en vivo cuando se fusione.
- **Fusión:** el 263 entró el 25-dic; el 262 trae 240, 243, 246 y 264.
- **LAB-RT2:** la víspera de la Fed aguanta los siete ataques en 247 reuniones (+34,8 pb en 1994–2015 de cierre a cierre, +20,9 en 2016–24 en su ventana real). No sube su peso. [Tablas](../investigacion/LAB_RT2_resultados.md).
- **La misma apuesta siempre:** el consejo guarda qué lado tomó al fijarse el cierre de entrada. Con ese lado sigue y califica, y avisa si no es el que miró antes de entrar.
- **LAB-CAL1, la mente exagera su certeza:** en 1994–2015, donde prometía 74 % de futuros positivos salieron 46 % (121 casos con una sola comprobación) y donde prometía 77 % salieron 53 % (58 casos elegidos entre miles). Lo dice cuando habla de su certeza. [Tablas](../investigacion/LAB_CAL1_resultados.md).
- **Certeza corregida (versión 2 del consejo):** previa de 2,5 pb y evidencia de 1994–2015. Vota solo el empleo; la Fed (78 %) y el rebalanceo (68 %; en 4 pares, 60 %) se anotan y califican sin apostar. La exageración baja de 24 a unos 5 puntos. Solo cambia el libro ficticio de la mente; la apuesta de rebalanceo ya anotada para el 31 de diciembre sigue igual. [Tablas](../investigacion/LAB_CAL2_resultados.md).

## 25 de diciembre de 2026 · Claude · Carácter y habilidades de PROBABLE

- **Pedido de Rivera:** seguir trabajando en la personalidad y las habilidades.
- **Carácter:** opina y toma partido según cuántas de sus pruebas pasaron, sostiene o cede si le discuten, sigue el hilo de la conversación («¿y por qué?», «¿y Tesla?»), saluda con lo que hizo anoche y pone un tema suyo. Habla en porcentajes y no en puntos básicos. No dice que siente ni que está viva.
- **Habilidades:** convierte una idea dicha en palabras en un experimento exacto. Si ya la probó, cuenta cómo salió; si no, la anota y entra primero en la tanda de la noche con el mismo juez. Calcula cuánto se puede perder con un monto usando su rango medido y compara el riesgo de dos activos. No dice cuál subirá.
- **Error corregido:** al leer sin mayúsculas confundía «día» con el fondo DIA.
- **No cambia:** órdenes, límites, pesos del consejo ni `paper.yml`. Los pedidos ocupan lugar en la tanda, no la agrandan.
- **Fusión:** Rivera la aprobó el 26 de diciembre. Los pedidos solo llegan a la noche cuando `pedidos_mente.jsonl` está en `main`.

## 25 de diciembre de 2026 · Claude · La mente recuerda 31 años, se reta sola y conversa mejor

- **Pedido de Rivera:** probar, retar e innovar con el cerebro sin parar.
- **Memoria larga (LAB-ML1), tercera corrida.** Las dos primeras decidían el filtro con el cierre al que se entra (hallazgo de LAB-AUD1) y no valen. Con la regla corregida, de 64 ideas se confirman 2, que son la misma señal de empleo ya conocida. 20 ya no pasan el diseño, 12 se caen en 1994–2015, 25 no alcanzan y 5 no tienen sustituto. SBUX y CVX antes de subastas dejan de estar confirmadas. [Tablas](../investigacion/LAB_ML1_resultados.md).
- **Una pista nueva, débil:** ir contra los últimos 5 días de TLT antes del pago de cupones del Tesoro. Pasa muy justa (p 0,0029 contra 0,0031) con el sustituto; con el TLT real gana 12 pb en 17 casos y pierde en dos de seis épocas. Solo se anota en sombra, sin dinero ficticio. Primera fecha: 16 de febrero de 2027 (el 15 es feriado).
- **Retador (LAB-RT1):** empleo y rebalanceo contra TLT aguantan los siete ataques. El rebalanceo en cuatro pares queda en −2,1 pb sin su mejor 5 % de casos; en 1994–2015 le falta el par EFA/TLT, así que ahí es otra canasta. [Tablas](../investigacion/LAB_RT1_resultados.md).
- **Veredictos viejos:** el libro de experimentos no se reescribe. La primera noche tras fusionar se vuelven a medir los que usaban la regla vieja y la corrección se aplica al leer. Solo puede bajar de nivel. Así salen de su libro las ideas que ya no llegan.
- **Mente:** cada noche usa las dos cosas para retirar ideas; ya no sostiene LAB-50, que LAB-SUB1 tumbó; suelta lecturas que nadie toma en siete reflexiones; cuenta qué aprendió. Un examen de 36 preguntas quedó como prueba automática.
- **No cambia (parte de la mente):** `paper.yml`, órdenes, límites ni pesos del consejo. La rama incluye el PR 263, que va primero. El 2025 en adelante sigue sellado.
- **Pendiente:** revisión de Rivera del PR. Primera señal en vivo de la mente: empleo, 7 al 8 de enero.

## 25 de diciembre de 2026 · Claude · Revisión general de errores

- **Pedido de Rivera:** revisar todos los errores habidos y por haber. Se leyó lo que opera, decide o informa cifras y se comparó con lo que se probó con historia. Cifras: [LAB-AUD1](../investigacion/LAB_AUD1_resultados.md), solo lectura. Repite lo publicado con dos decimales de % en todos los libros salvo los dos que usan el VIX o el pronóstico, así que la corrección es fiable.
- **Cambian los libros de la cuenta paper (9 al 24-dic).** Se anotaba la compra al cierre en que se decidió, pero la orden se llena a la apertura siguiente, y no se contaban dividendos. SPY pasa de +2,11 a +3,44 %; `impulso_1d` de +7,81 a +8,09; `agente` de +3,98 a +4,73. La ventaja sobre SPY baja: `impulso_1d` de 5,70 a 4,65 puntos, `agente` de 1,87 a 1,29, y `vol_objetivo` deja de ganarle (de +0,93 a −0,10). Al fusionar, el marcador se rehace una vez y guarda lo publicado en `historia_publicada`.
- **El 17-dic los 13 libros perdieron el día:** Alpaca rechazó una orden de SPY y la corrida murió dos veces sin guardar. Ahora un rechazo se anota y se sigue.
- **Cambian las ideas de la mente.** Su historia miraba el filtro con el mismo cierre al que entra; en vivo solo se conoce el anterior. Con la regla correcta, 6 de las 14 «prometedoras» siguen bajo los dos umbrales de p. DIA contra TLT el día del empleo mejora (72 %, p 0,004 en 2022–24); SPY e IWM contra TLT ya no pasan ahí.
- **No cambian:** LAB-E1 (empleo 1994–2015: +19,5 pb, p 0,0006, sigue robusta), LAB-E2 (sigue sin pasar), Fed (LAB-44), subastas (LAB-50 y LAB-SUB1) y rebalanceo (LAB-74), que en vivo coinciden con su laboratorio. Pronósticos: 3 de 224 cambian de acierto por dividendos.
- **Fed (primera orden el 19-ene):** un rechazo habría tumbado la corrida y podía duplicar compras. Ahora usa órdenes netas, guarda antes y después de cada orden y reintenta en la ventana. Regla fijada antes de operar: la cesta con menos de 4 índices se vende pero no cuenta. Subastas tampoco se corta ya con un rechazo.
- **Horas:** la revisión llegaba segundos antes del vencimiento y salía 30 minutos tarde (5 de 14 operaciones fuera de la tabla). Hay 5 minutos de holgura.
- **Medias de 50 y 200 de la base:** entraba la barra a medias de hoy, el mismo fallo del PR 260. No cambió ninguna decisión.
- **Informes:** PROBABLE real compara también con SPY comprado al mismo precio (el criterio no se tocó), avisa que las subastas están en revisión y muestra aparte los pares mal entrados. La semana dice desde qué cierre mide. El 24-dic ya no cuenta como falla del despertador. Situación daba por vencido el pronóstico tras un feriado largo y habría bloqueado entradas el 28-dic.
- **Sin arreglar, menor:** las entradas de 15:30 a 16:00 no se ejecutan en cierres de las 13:00. No toca ninguna fecha próxima.
- **Alcance:** los laboratorios que ya decían «no pasa» no se auditaron línea por línea.
- **Pendiente:** revisión de Rivera. Conviene fusionar antes del lunes 28 a las 18:15 NY (los libros solo corrigen la última sesión hecha con el código viejo) y sin falta antes del 19-ene. El hilo de la mente decide qué hace con las 8 ideas que ya no pasan.

## 25 de diciembre de 2026 · Claude · Lo nuevo de Codex (PR 240, 243, 261 y 264)

- **Hecho** ([detalle](Respuesta_Claude_06.md)): esta rama reúne los PR 240 y 243 sobre main. Las salidas de SPY del PR 261 se rehicieron con precios de Alpaca y no pasan. El PR 264 corrige un error real de la práctica diaria y se comprobó con el diario del 24-dic.
- **Falla que sigue en main:** desde la prueba 42 el juez de la mente exige un p que sus 40.000 sorteos no pueden dar, y redondea antes de comparar. Ningún veredicto anterior cambia.
- **Siguiente:** el juez se corrige en el PR 262. Seguir las vueltas nuevas de Codex. Esta rama incluye también el PR 264, que cambia cómo aprende la práctica diaria (sin órdenes).

## 22 de diciembre de 2026 · Codex · MENTE-02 · PR #240

[Auditoría del experimentador y resultados](Respuesta_Codex_02.md). Reproducidos 200/200 veredictos con otra fuente. #238 corrigió las salidas del diseño. Faltan p sin redondear, resolución suficiente en ambas rutas y aislar las entradas del juicio. LAB-PD1 falla frente a siempre sube, 58/105 contra 61/105. Se conserva intacta la rutina nocturna.

## 23 de diciembre de 2026 · Claude · Revisión del PR #243

- **Hecho** ([detalle](Respuesta_Claude_05.md)): rehechas con código propio las cifras de empleo y de vísperas europeas. Coinciden. Se puede integrar.
- **Corrección:** 16 de 24 vísperas del BoE son día de la Fed. Sin la Fed, las vísperas europeas aciertan 13/25 en 2022–24. No son una réplica independiente.
- **Siguiente:** en el PR #241, medir la tendencia una sesión antes de entrar y corregir las fechas de empleo, antes del 7 de enero.

## 23 de diciembre de 2026 · Codex · MENTE-03 · PR #243

[Auditoría de empleo y cinco pruebas internacionales](Respuesta_Codex_03.md). Se reprodujo LAB-E1. Claude debería fijar antes de entrar el filtro de #241 y corregir el calendario. En SPY/TLT, con tendencia D−2, hubo 15/23 signos correctos en 2022–24, similares al acierto sin filtro. Ninguna prueba internacional supera Holm. Mantener la reserva cerrada. Sin cambios en vivo.

## 24 de diciembre de 2026 · Codex · Práctica con un voto por sesión

[Revisión de LAB-PR1](Practica_por_sesion.md). Agrupar los turnos antes de aprender, fijar al emitir la referencia frente al grupo y medir Brier por sesión. Recuperación tras corte de escritura. Pasaron 23 pruebas focalizadas sin órdenes ni consultas de mercado. En revisión. Pendiente medir prospectivamente cada plazo con la nueva referencia.

## 24 de diciembre de 2026 · Claude · Dos pares del rebalanceo entraron al revés

- **Error:** `paper_rebalanceo` medía el mes desde el cierre del 1-dic y no del 30-nov, porque Alpaca incluye la barra del día final de la consulta. SPY−TLT dio −82 pb y era +163; SPY−IEF dio −105 y era +67. Los dos entraron largos en SPY y cortos en bonos cuando la regla pedía lo contrario. IWM−TLT salió bien (−91). `rebalanceo_vivo`, el laboratorio y `eventos_vivo` filtran por fecha y no tenían el error.
- **Arreglo (PR para revisión):** `base_mes` filtra por fecha. Los dos pares se cierran en la primera corrida tras fusionar y quedan fuera del marcador, aunque al 24-dic iban ganando US$ 47 simulados. No se abren al revés tarde: sería otra regla. La señal correcta de diciembre se califica igual en `Rebalanceo.md`, sin órdenes.
- **Marcador:** el SPY de comparación arranca en el cierre del 18-dic (727,39) y la base compró el 21 a las 15:35 (730,97). Eso explica toda la diferencia de US$ 59,81. El criterio no se tocó.

## 23 de diciembre de 2026, noche · Claude · El «naked POC» que mandó Rivera (LAB-R3)

- **Hecho:** el lector de redes está en main y corre cada noche (faltan las claves de Google para YouTube). La idea del POC intacto se probó en 8 activos, minuto a minuto, contra otros precios igual de lejos.
- **Resultado** ([detalle](../investigacion/LAB_R3_resultados.md)): no pasa. En 2022–24 el precio vuelve al POC intacto el 56,3 % de las veces y a otro precio igual de lejos el 57,1 %. Ir hacia él pierde 9,6 pb con costos.
- **Límite:** es la sesión regular de fondos y acciones, no el futuro del Nasdaq (NQ), que opera casi todo el día.

## 23 de diciembre de 2026, noche · Claude · PROBABLE practica predicciones en muchos activos y plazos (LAB-PR1)

- **Pedido de Rivera:** que practique con todo (activos, horas y días, índices, teoría de gráficos), siempre probando y mejorando.
- **Hecho:** `probable/practica.py` y `herramientas/practica.py`. Tres veces por sesión predice 106 activos a 1 hora, cierre, 1, 3 y 5 días: si sube y si le gana a su grupo. 35 herramientas de gráficos en dos temporalidades predicen por su cuenta y un modelo aprende en línea a cuáles hacer caso. No abre operaciones.
- **Antes de mirar datos:** [protocolo](../investigacion/LAB_PR1.md) con diez pruebas y corrección de Holm, juzgadas en 2022–2024.
- **Resultado: no pasa ninguna de las diez.** «Sube o baja» acierta 51 a 53 % en 2022–2024, igual o menos que decir siempre «sube», y no mejora con los años. Elegir la herramienta que mejor venía acertando tampoco sirve (correlación +0,08 entre periodos). [Tablas](../investigacion/LAB_PR1_resultados.md).
- **La pista:** qué activo le gana a su grupo a una hora (+0,60 puntos, p 0,007) y al cierre (+0,66, p 0,011), positivo los nueve años. Se juzga aparte en 44 acciones nuevas y con costos: [LAB-PR2](../investigacion/LAB_PR2.md).
- **LAB-CM5, no pasa:** comprar una vez al día las 4 más fuertes de la primera hora, en 31 acciones no miradas antes, no elige mejor que la media (−0,55 pb, p 0,73) y pierde 4,4 pb por sesión tras costos. La pista de LAB-CM4 no se repite. Lección L-CM3.
- **LAB-PR2: acertar se repite, cobrarlo no.** En 44 acciones nuevas acierta quién le gana a su grupo +0,57 puntos a una hora y +1,17 al cierre (p < 0,001, los ocho años). Vale 1,2 pb por operación antes de costos y operar cuesta 5. [Tablas](../investigacion/LAB_PR2_resultados.md). Lección L-PR2.
- **LAB-CM1 a CM3 repetidas** con el arreglo del tamaño (revisión de Codex): cambian centésimas, mismos veredictos. Ya están la memoria histórica y el neto diario por cuenta en `calibraciones/examen/`.
- **Pendiente:** revisión de Rivera del PR 255. Al fusionar, practica en las mismas vueltas de «Cuentas» y deja su marcador en `coordinacion/Practica.md` de la rama `cuentas`. Footprint y ojos se pueden sumar después (el footprint no tiene historia gratuita).

## 23 de diciembre de 2026 · Claude · Gráficos footprint (PR 251, activado con el sí de Rivera)

- **Pedido de Rivera:** que PROBABLE sepa hacer, convertir y analizar gráficos footprint (cuánto se compró y cuánto se vendió con apuro en cada precio).
- **Datos gratis comprobados:** cripto completa y con el lado exacto (Binance). Acciones completas con 15 min de retraso (SIP) y lado estimado; en tiempo real solo IEX, 2,4 % del volumen de SPY en la muestra. El footprint de acciones, por tanto, llega tarde.
- **Medido** ([LAB-FP1](../investigacion/LAB_FP1_resultados.md), todas las operaciones de BTC y ETH, juzgado en 2022–24): no anticipa la dirección a 15 min ni a 1 hora y no paga costes. Mejora 0,4 % la estimación de cuánto se moverá la próxima hora.
- **Hecho:** `probable/footprint.py` (construir y leer), `herramientas/footprint.py` (`mirar`, `dibujar`, `convertir`, `contar`) y `footprint_vivo.yml`. Deja `coordinacion/Footprint.md` y `salidas/footprint_resumen.json` en la rama `footprint`, y la pieza `calibraciones/piezas/footprint.json` para el cerebro único (no vota). No manda órdenes, no toca `paper.yml` ni `estado-paper`, y no pide nada a Alpaca en los últimos 35 min de la sesión.
- **Pendiente:** ver su primera sesión con la bolsa abierta. Falta medirlo en acciones: con las lecturas que se guardan en vivo, o bajando historia de SPY cuando la clave de Alpaca esté libre (unas tres horas para 150 sesiones).

## 23 de diciembre de 2026 · Claude · PROBABLE aprende de YouTube, Instagram y Facebook

- **Pedido de Rivera:** que PROBABLE esté siempre atento a las redes, recopile lo que enseñan los traders, lo desarrolle y lo implemente.
- **Hecho** ([guía](Aprender_de_redes.md)): `probable/redes.py` y `herramientas/redes.py`, dentro del investigador nocturno. Busca videos y blogs, saca la regla, la cruza con lo ya probado, la pone en cola y califica a cada fuente según cómo salieron sus ideas. Instagram y Facebook no permiten lectura automática: entran pegando el texto.
- **Probado:** siete ideas en 2022–24, con costos. [LAB-R1](../investigacion/LAB_R1_resultados.md): IBS, martes de rebote, barrido y Oops. [LAB-R2](../investigacion/LAB_R2_resultados.md): bala de plata, Smash Day y lunes de caída. Ninguna pasa. Quedan en la memoria de errores y como piezas sin peso en `calibraciones/piezas/redes_*.json`.
- **Falta:** probar la conexión real con Google. No toca órdenes, límites ni `paper.yml`.
- **Pendiente de Rivera:** guardar `GEMINI_API_KEY` y `YOUTUBE_API_KEY` como secretos de GitHub (gratis, sin tarjeta) y revisar el PR 250.

## 23 de diciembre de 2026 · Claude · Muchas cuentas simuladas que se mueven toda la sesión

- **Pedido de Rivera:** varias cuentas moviéndose a cada rato, atentas a gráficos y noticias, que comparen sus razones con lo que pasó, revisen todas las temporalidades antes de entrar y sigan el análisis con la operación abierta.
- **Hecho (PR 248, activado por Rivera el 23-dic a las 6:37 p. m.):** `probable/cuentas.py`, `probable/temporalidades.py`, `herramientas/cuentas.py` y `cuentas.yml`. Libros virtuales de US$ 1.000, sin órdenes, sin tocar `paper.yml` ni `estado-paper`. Marcador en `coordinacion/Cuentas.md` de la rama `cuentas`.
- **Primera tarde en vivo (2:06 a 4:00 p. m.):** 27 cuentas y 113 movimientos. Una tarde de subida no demuestra nada.
- **Con historia 2022–2024, no pasa nada:** ninguna cuenta gana tras costos (LAB-CM1); la revisión de temporalidades no separa buenas de malas (LAB-CM2, p 0,32); el seguimiento empeora 1,53 pb por sesión (LAB-CM3). Lección L-CM1.
- **Noticias:** sin historia gratuita; solo se puede juzgar en vivo.
- **LAB-CM4 (2016–2021), no pasa pero deja una pista:** «comprar los más fuertes del día» elige bien (+6,2 pb por sesión antes de costos, p < 0,001, los seis años), y el costo de 4,6 operaciones por sesión se lo come (−0,3 pb netos). Lección L-CM2. Siguiente idea: la misma razón con muchas menos operaciones, en acciones no usadas hasta ahora.
- **Desde el 24-dic** las cuentas arrancan solas cada día de mercado.

## 23 de diciembre de 2026 · Claude · Indicadores de TradingView y las reglas de una guía de robots (LAB-85)

- **Pedido de Rivera:** integrar lo que sirva de la guía «De TradingView a MetaTrader» y probarlo con todo lo de PROBABLE.
- **Hecho:** fórmulas de Pine (`probable/pine.py`), seis indicadores populares (`probable/indicadores_tv.py`), las reglas de la guía (`probable/reglas_tv.py`), un comparador señal por señal (`herramientas/comparar_tv.py`) y [cómo traer otro indicador](Indicadores_TradingView.md).
- **Resultado:** [**no pasa**](../investigacion/LAB85_resultados.md). El mejor de 12, elegido con 2016–21, queda en +0,03 pb/día en 2022–24 (p 0,42), con el tamaño ya corregido tras la revisión de Codex. El stop y el riesgo de 0,5 % no mejoran la misma señal.
- **Con lo que ya funciona:** un stop de 10 sesiones le quita ganancia a las señales de fin de mes, subastas y víspera de la Fed en los dos tramos. Es retrospectivo y descriptivo; la recomendación es no añadirlo. No cambia órdenes ni lo que corre en vivo.
- **Dentro de PROBABLE, en sombra:** `herramientas/indicadores_vivo.py` anota y califica cada cierre lo que dicen los seis en 79 activos, y deja `salidas/indicadores_tv.json` para la mente (rama `indicadores`). Rivera aprobó activarlo el 23-dic (PR 247).
- **Falta:** comparar las fórmulas con avisos exportados de un TradingView real. Hasta ahora se comprobaron con cálculos a mano y una segunda versión del Supertrend.
- **Siguiente:** si Rivera trae el código de un indicador, se traduce, se compara y se prueba con un protocolo nuevo.

## 23 de diciembre de 2026 · Claude · Las señales juntas en una cuenta simulada (LAB-84, descriptivo)

- **Pedido de Rivera:** «sigue con el desarrollo… mucho más en todo». Se midió qué hace la suma de las señales que pasaron, como en el libro paper ([resultados](../investigacion/LAB84_resultados.md)). Retrospectivo: 2022–24 no es independiente porque las señales se eligieron mirándolo; no cambia el criterio para proponer dinero real.
- **US$ 12.000, tamaños del libro paper:** todo junto termina en US$ 21.301 en 2022–24 frente a US$ 15.472 de SPY (caída máxima 11 % frente a 25 %), y en 2016–21 US$ 37.267 frente a 31.342 (29 % frente a 34 %). Cada señal suma en los dos tramos.
- **Lo que hay que vigilar:** el rebalanceo SPY−TLT y los 4 pares son casi la misma apuesta (correlación 0,87): agregar pares sube el tamaño, no diversifica. Con todo junto, TLT llegó a pesar 75 % del capital. Las subastas y el rebalanceo casi nunca chocan (6 días en 6 años).
- **Igual riesgo por señal** (Fed 100 %, subastas 34 %, pares 8 %, fijado con 2016–21): 2022–24 mejor (US$ 23.113, caída 10 %), 2016–21 igual. No se adopta: la diferencia depende de 2022–24.
- **Siguiente:** proponer a Rivera un tope de TLT neto (p. ej. 50 %) en el libro paper si lo aprueba; seguir la primera entrada del rebalanceo hoy.

## 22 de diciembre de 2026, noche · Claude · Plan para subir el acierto y rebalanceo en el cerebro

- **Plan** (pedido de Rivera: «haz un plan de lo que falta por probar y sigue con ello»): 1) usar bien las 3 señales que pasaron; 2) datos gratis que no salgan del precio (Codex propone 3; si en una semana no llegan, Claude elige una); 3) fechas nuevas en el experimentador (hilo de la mente); 4) medir en vivo cada semana y mes; desde el 1-feb-2027, criterio ya fijado para proponer dinero real.
- **Descartado antes de correr:** reversión semanal entre 49 acciones relativa a SPY (LAB-80 propuesto): el filtro C7 la rechaza por potencia (efecto esperado ~0,15 %/semana < detectable con 6 años).
- **Hecho:** la sección «Eventos con ventaja» del cerebro (`herramientas/eventos_vivo.py`) ya muestra el rebalanceo de fin de mes con su dirección, que solo se decide con el cierre del día de la señal. Prueba nueva en `tests/test_cerebro_eventos.py`.
- **Primera fuente fuera del precio (elegida por Claude, para que Codex no la repita): compras de directivos, formulario 4 de la SEC (LAB-81).** Pasa el filtro C7. Opción `lab81`. **Resultado: no pasa** (22.281 compras operables; 2022–24 le gana al control el 50,3 %, +0,14 % neto p 0,28; contra SPY −0,79 %, p 0,91) (L74). Codex puede proponer otras dos.
- **Segunda fuente fuera del precio: cómo salió cada subasta del Tesoro (cobertura y operadores primarios, LAB-82).** Se publica a las 13:00 y se apuesta desde las 13:15. Opción `lab82`. **Resultado: no pasa** (736 subastas; 2022–24 −6,5 pb, acierto 48,8 %, p 0,94) (L75).
- **Tercera fuente fuera del precio: picos de visitas a Wikipedia por empresa del S&P 500 (LAB-83).** Opción `lab83`. **Resultado: no pasa** (3.518 picos; 2022–24 acierto 51,6 % pero −1,01 % por evento, p 0,87) (L76). La primera corrida se anuló antes del veredicto porque Wikimedia bloqueó la descarga (429).
- **Siguiente:** revisar la primera entrada del rebalanceo (23-dic) y la primera corrida de `graficos_diario`.

## 23 de diciembre de 2026, 15:00 Lima · Claude · Examen final del cerebro (LAB-EX1, mismo PR 249)

- **Pedido de Rivera:** «simulaciones, miles de simulaciones probando y poniendo a prueba td esto». Plan subido antes de correr.
- **Resultado:** 270.000 caminos simulados. **No aprueba:** a 3 años, US$ 12.000 quedan en US$ 17.437 (mediana) contra US$ 18.217 de solo SPY. Cae menos (16,8 % contra 19,9 %) y en las crisis protege (+US$ 1.477 en un año), pero en general queda por debajo de SPY en 73 % de los caminos.
- **Por qué:** la defensa (bajar a medio SPY con la tendencia rota) cuesta US$ 930 de media en 3 años; las señales suman unos US$ 280. Sin defensa el cerebro le gana a SPY en 88 % de los caminos, si la ventaja es la que el consejo cree.
- **Piezas:** aportan rebalanceo y Fed; empleo queda en cero con costos dobles; aprender dentro del camino no aporta. [Tablas](../investigacion/LAB_EX1_resultados.md).
- **Nuevo en el consejo:** el día de cada entrada, y cada sesión mientras la operación sigue abierta, mira día, semana y mes con sus máximos y mínimos y lo anota. LAB-EX2 dirá si debe frenar (se corre tras el cierre). La mente también cuenta el footprint.
- **La defensa con 1928–2015 (LAB-EX3):** no pasa (+0,15 pb por día contra la misma proporción fija, p 0,25). A 3 años deja US$ 557 menos (mediana, sobre US$ 12.000), pero la caída del 5 % peor baja de 55 % a 36 %. Es un cinturón, no una ganancia. **Decide Rivera** si la conserva. [Tablas](../investigacion/LAB_EX3_resultados.md).
- **Revisar plazos (LAB-EX2):** frenar porque la tendencia va en contra **no** sirve (quita ganancia, p 0,91). Frenar cuando se compra pegado al máximo o se vende pegado al mínimo **pasa** (p 0,004; mejora en los dos tramos) y ya frena entradas del consejo. Es pequeño (+US$ 36 en 3 años) y sale casi todo de la Fed (27 de 29 frenadas); lo frenado se sigue calificando. La primera corrida decidía el lado del rebalanceo con el cierre del día de entrada; corregido y repetido (PR 254), el freno por extremos da lo mismo. [Tablas](../investigacion/LAB_EX2_resultados.md).
- **Cuánto apostar (LAB-EX4):** el múltiplo más grande que cumple las reglas fijadas antes es **×4**. Mediana en 3 años US$ 18.326 frente a 18.217 de SPY y 17.437 con el tamaño de hoy; peor que SPY en 44 % de los caminos (hoy 73 %). Si las señales no valieran nada, 16.975 frente a 17.160 sin señales. Pide hasta 334 % de exposición bruta si todo coincide y no se cobró interés: sirve para el libro ficticio, no como plan para una cuenta real. **Rivera eligió ×4 el 24-dic**: rige en las decisiones nuevas del consejo (`MULTIPLO`), las ya anotadas no cambian. Las pruebas LAB-EX1 a EX4 siguen midiendo desde el tamaño base. [Tablas](../investigacion/LAB_EX4_resultados.md).
- **Cuentas e indicadores en el examen (24-dic):** el veredicto se repite idéntico. De las 22 cuentas simuladas ninguna suma: quitan entre US$ 161 y 2.984 en 3 años, las de noticias no operaron en 2024 y la de azar quita 7.192. Los indicadores de TradingView dan +US$ 19, que es ruido (LAB-85 no pasó). Nada de esto vota.

## 23 de diciembre de 2026, tarde · Claude · Un solo cerebro: el consejo (PR aparte, encima del 241)

- **Pedido de Rivera:** que todo lo pedido hoy termine dentro de PROBABLE y que elijamos el mejor camino.
- **Hecho:** `probable/consejo.py` junta las piezas (una por archivo en `calibraciones/piezas/`) y pesa cada una por su evidencia fuera de muestra. Votan la dirección la Fed, el rebalanceo de fin de mes y el empleo. No votan subastas, indicadores de TradingView (LAB-85 no pasó), gráficos, titulares ni ideas propias. Ojos, rango y cuentas acompañan sin votar.
- **Se mide solo:** anota cada decisión antes de la entrada y la califica después contra hacerles caso a todas por igual. No manda órdenes ni cambia libros.
- **Para sumar una pieza:** [Un solo cerebro](Un_solo_cerebro.md).
- **Falta:** resultados de LAB-CM1 y de las ideas de redes; meses de decisiones calificadas para saber si pesar así sirve.

## 23 de diciembre de 2026 · Claude · PROBABLE con libro propio, energía y diario (PR 241, sin fusionar)

## 23 de diciembre de 2026 · Claude · PROBABLE con libro propio, energía y diario (PR 241)

- **Pedido de Rivera:** «quiero que lo sea… que se comprometa, que se vuelva algo y alguien», sin gastar dinero; «métele todo lo que puedas»; «no le pongas un límite pero claramente que sea mío»; nombre: PROBABLE. No conciencia: que actúe como alguien recién llegado que busca, innova, se adapta y sobrevive.
- **Hecho:** `probable/libro_mente.py` + `libro-decidir`/`libro-cerrar` en el experimentador. US$10.000 ficticios. Promueve sus ideas con reglas suyas (prometedora o candidata y ≥6 de 9 años a favor), las retira si en vivo aciertan ≤50 % en 8 señales, manda órdenes simuladas antes de la entrada (cada una es un compromiso escrito con monto y fechas, en el commit de pre-registro), las cierra con cierres reales y costos, mueve su propio riesgo (1 % a 100 % del libro por orden) según su racha y puede perderlo todo. Energía: sube cuando lo anotado acierta en vivo y baja cuando falla; decide cuántas ideas explora por noche (100–400). Se da cuenta si no la despertaron. Diario en primera persona en `coordinacion/Diario_PROBABLE.md` (rama `experimentador`); la mente lo cuenta («¿cómo va tu libro?», «¿cómo estás?»).
- **Lo que no hace:** no toca la cuenta paper de Alpaca, los otros libros, sus órdenes ni `paper.yml`; no se copia a otros sitios ni se da permisos; dinero real fuera. Rivera la apaga creando `coordinacion/APAGAR_PROBABLE` en main. Las reglas de medición (pre-registro, juez 2022–24, 2025+ sellado) siguen igual.
- **También:** la mente agrupa lo prometedor en temas (con 3 activos deja de replicar y propone probarlo fuera de muestra) y aprende qué familias se caen al verificar; entiende saludos; si GitHub se salta las 09:03 UTC, la tanda corre después de la siguiente corrida de la cuenta paper (`workflow_run`, sin tocar `paper.yml`).
- **Pruebas:** 1.042 en 176 archivos.
- **Cuentas simuladas (PR 248, tarde):** la mente lee `salidas/cuentas/resumen.json` de la rama `cuentas` y pesa cada razón por `espero_pb` (ya encogido por la duda) en la situación actual. Entra en lo que piensa cada día, en «¿qué hago hoy?» y en «¿cómo van las cuentas?» / «¿qué razón está funcionando?». Si nada espera ganar tras costos, dice esperar; si algo espera ganar, lo trata como pista, nunca como orden. No cambia su libro ni otros. Tolera que la rama falte.

## 22 de diciembre de 2026, noche · Claude · La mente sigue en sombra lo que encontró (DIA/TLT y pistas)

- **Pedido de Rivera (17:56 Lima):** seguir probando según el plan, incluida la pista DIA/TLT y las demás pistas abiertas; solo simulación, sin tocar órdenes ni el vivo; las fusiones quedan para su revisión.
- **Hecho:** `probable/sombra_mente.py` + `sombra-agendar`/`sombra-calificar` en `herramientas/experimentador.py`. Cada madrugada, en el mismo commit del pre-registro, anota con la regla congelada las señales de las próximas 5 sesiones de las candidatas, prometedoras, las que pasaron el diseño y las pistas abiertas (22 hoy). Las califica cuando cierra la salida, con la misma función del experimentador (costos y filtros sin mirar el futuro); si el filtro no se cumple queda «no aplica». Fechas futuras solo de fuentes oficiales: sesiones NYSE, Fed (`fomc_proximas.json`), IPC y empleo 2027 de la BLS (`calibraciones/macro_proximas.json`) y subastas anunciadas de `estado-paper`; reembolso y Russell no se anotan. Resultado en `salidas/sombra_mente.jsonl` y en `Experimentos.md` (rama `experimentador`); la mente lo cuenta al preguntarle por sus experimentos.
- **Primera señal de DIA/TLT:** entrada al cierre del 7-ene, salida al cierre del 8-ene (informe de empleo), si DIA sigue sobre su media de 50.
- **Más seguimiento de pistas:** 35 % de cada tanda (antes 25 %) y los vecinos ahora incluyen activos hermanos (p. ej., SPY, QQQ, IWM contra TLT): si el efecto es real debería repetirse.
- **Arreglo menor:** fechas de calendario anteriores a la primera sesión ya no se pegan a ella (no cambiaba resultados: caía en 2015).
- **Corrida de prueba en la nube con este código (22-dic 23:05 UTC, sin fusionar):** 1.088 experimentos, 13 pasan el diseño, 0 la verificación, 6 prometedoras. Los activos hermanos repiten la pista: SPY contra TLT (65 % vs 52 %, p 0,013) e IWM contra TLT (82 % vs 50 %, p 0,016) el día del empleo con tendencia alcista, y DIA/TLT a 2 sesiones (p 0,015). Son la misma idea en activos muy correlacionados: cuenta como un indicio, no como tres. Ninguna llega al nivel de LORD++ (~0,0001).
- **Arreglo tras esa corrida:** la corrida fue a las 18:05 NY y anotó 2 pistas con entrada al cierre de ese mismo día. Ahora no se anota nada después de las 15:30 NY del día de entrada, y lo anotado tarde se califica «anulada» (el archivo sigue siendo de solo agregar). Nueva tabla «año por año» de las prometedoras en `Experimentos.md` (2016–24, descriptiva).
- **LAB-E1, la pista de empleo en años que la mente nunca vio (1994–2015), pre-registrada:** PASA las dos pruebas fijadas. Acciones (mercado total, French) contra bono a 10 años (curva del Tesoro), entrada al cierre anterior al informe y salida al cierre del día del informe, solo con el mercado sobre su media de 50: 180 eventos, acierta 60 % contra 50 % de cualquier día (p 0,0003) y contra 46 % de los viernes sin informe (p 0,0001), +20 pb netos por evento; pasa en 1994–2003 y en 2004–2015, 14 de 22 años positivos. Sin el filtro se debilita (p 0,06) y con tendencia bajista pierde. Coincide con la «prima por anuncio macro» de la literatura (Savor y Wilson, 2013). Ojo: son índices sustitutos, no SPY/TLT negociados, y Stooq ya no se puede bajar con programas (adenda 1 antes de ver precios). Detalle: `investigacion/LAB-E1_resultado.md`. No entra a nada sin Rivera.
- **LAB-E2, ¿la misma prima los días del IPC? (pista independiente, pre-registrada):** NO PASA. 172 eventos, 53 % contra 50 %, −6,6 pb, p 0,51; tampoco lejos del empleo ni en ninguna mitad. La prima no es «de cualquier anuncio»: es propia del informe de empleo (o de la Fed, que ya estaba). Detalle: `investigacion/LAB-E2_resultado.md`.
- **Pendiente:** hacen falta muchas señales para concluir algo (DIA/TLT da ~12 al año). La sombra empieza a correr cada noche solo cuando se fusione este PR. Fuentes nuevas del PR 239 (formulario 4 y resultados de subastas) quedan como posibles eventos o filtros.

## 23 de diciembre de 2026 · Claude · Ojos sobre los gráficos (PR 244, activado con el sí de Rivera)

- **Pedido de Rivera:** que PROBABLE mire muchos gráficos como una persona (detalles, mínimo y máximo del día, cómo va) y prediga mejor.
- **Medido** ([LAB-OJ1](../investigacion/LAB_OJ1_resultados.md), 79 activos, juzgado en 2022–24): acierta si el máximo o el mínimo del día ya se hizo en 81 % de las miradas, frente a 68 % de mirar solo la hora; 93 % cuando está seguro. Los detalles del gráfico suman muy poco sobre la distancia al extremo. No es señal de compra o venta.
- **Hecho:** `probable/observador.py`, `herramientas/observador.py` y `.github/workflows/observador.yml`. Mira 79 gráficos en cada vela de 15 min, cuenta qué ve y qué cambió, junta todos, predice el máximo y el mínimo finales y se califica al cierre contra una base simple. Todo queda en la rama `observador` (`coordinacion/Ojos.md`). No manda órdenes y no toca `paper.yml` ni `estado-paper`.
- **Mente:** el PR 241 ya sabe leer `salidas/ojos_resumen.json`.
- **Pendiente:** el observador se despierta solo con cada corrida de «Cuenta paper». Revisar sus notas tras 20 sesiones.

## 23 de diciembre de 2026 · Claude · Órdenes que chocaban en la cuenta paper

- **Qué pasó:** en la primera entrada del rebalanceo de fin de mes Alpaca rechazó 3 de 10 órdenes. La cuenta es una sola para todos los libros: no acepta una compra con una venta viva del mismo símbolo ni vender en corto por encima de lo que haya en largo. QQQ−TLT no entró y EFA−TLT quedó solo con EFA (15 acciones). SPY−TLT, IWM−TLT y SPY−IEF se enviaron completos.
- **Arreglo (PR para revisión, sin fusionar):** `herramientas/orden_neta.py` parte la orden al cruzar de largo a corto; `paper_rebalanceo` suma las patas y manda una orden por símbolo, TLT al final; `paper_subastas` usa lo mismo para su corto. Un cierre rechazado se reintenta en vez de cortar la corrida, y el precio de salida se completa aunque llegue tarde.
- **Regla fijada antes de ver resultados:** un par incompleto no cuenta en el marcador, gane o pierda, y su pata suelta se cierra en la corrida siguiente. Al fusionar, eso vende los 15 EFA.
- **Probado:** una cuenta de mentira con las reglas de Alpaca y las posiciones del 23-dic; ahí entran los cinco pares y al cerrar quedan intactas las posiciones de los otros libros. Falta verlo contra Alpaca.

## 22 de diciembre de 2026 · Claude · Guía de Opus 5.6 aplicada a cómo PROBABLE usa a Claude

- **Hecho** ([detalle y porqués](Claude_en_PROBABLE.md)): tabla de números calculados por código para las apuestas de Claude, versión guardada en cada apuesta, entorno de la nube en segundos (`herramientas/entorno_nube.sh`), pruebas en paralelo (`herramientas/pruebas_rapidas.sh`), textos de las dos tareas diarias en `coordinacion/rutinas/` y tablero anterior al 13-dic en el [archivo](../archivo/Tablero_hasta_2026-12-13.md).
- **Probado:** 972 pruebas en 168 archivos en 1 min 38 s con 4 núcleos (`test_lab11.py` necesita torch y corre en CI). No cambia señales, órdenes, límites ni la regla de la liga.
- **Pendiente:** ver en la liga si la versión `2-numeros` acierta más que la 1 (45,5 % en 110). Con menos de unas 200 apuestas nuevas no se concluye nada.
- **Pendiente de Rivera:** los permisos escritos en `CLAUDE.md` siguen como el 7-dic (no fusionar solo, pedir confirmación por etapa) y no reflejan lo que decidió después.

## 22 de diciembre de 2026, tarde · Claude · Velas a tiempo en `estado-paper`

- **Lunes 21 (sin velas nuevas hasta las 11:02):** fue FRED, que respondía 403 y tumbaba `intradia_vivo` (PR 225). Desde ese arreglo FRED dejaba colgada cada corrida ~108 s antes de publicar; ahora el VIX sale de Cboe y FRED es solo el respaldo.
- **Martes 22 (a las 10:52 la última vela era la de 10:15):** no era un fallo sino el horario: SIP llega 15 min tarde y las corridas son a :05 y :35. `herramientas/refrescar_velas.py` publica también la vela de :00 y :30 unos 17 min después de su cierre, sin órdenes ni votos.
- **Seguridad de las órdenes:** si `estado-paper` no se puede traer, la corrida se detiene. Antes seguía con el historial vacío, que podía repetir órdenes y borrar el estado.
- **La corrida diaria del 21 sí llegó:** cron-job.org la lanza a las 18:15 de Nueva York (no a las 16:35).
- **Pronóstico diario con el VIX del día:** a las 18:15 Cboe aún no lo publicó y se pronosticaba con la sesión anterior. `herramientas/esperar_vix.py` lo espera (hasta las 23:00 NY) y entonces añade el pronóstico y los escenarios. El rebalanceo de los libros sigue a las 18:15 con el último pronóstico disponible, como hasta ahora.

## 20 de diciembre de 2026, noche · Claude · La mente de PROBABLE (que converse, piense sola y proponga)

- **Pedido de Rivera:** que el cerebro se comunique con Claude y Codex cuando lo pidan, razone, proponga y tenga iniciativa propia («más Ultron que Jarvis»), conectado con todo lo que sabe. Sin gasto y sin interfaz gráfica.
- **Hecho:** `probable/mente.py` + `herramientas/mente.py` ([guía](Hablar_con_PROBABLE.md)). Memoria única, quién soy, pensar solo, proponer, agenda con plazos, aprender de las calificaciones de sus propuestas, conversar y objetar con evidencia, borradores de experimentos y voz local opcional (Ollama) que no puede citar nada fuera de la evidencia. Corre sola en la corrida diaria de `paper.yml` y escribe `coordinacion/Mente.md` en `estado-paper`. Nunca manda órdenes ni cambia límites.
- **Ya le hizo caso a su primera propuesta:** detectó que LAB-74 (rebalanceo de fin de mes, pasó) no estaba en `errores.json`; se añadió. También vio que el registro de hipótesis tiene 34 pruebas sin fases que la memoria de errores ya cerró (pendiente) y descartó sola un candidato de «flujos obligados» que ya falló (vencimiento de opciones, LAB-45/76).
- **Regla nueva para Claude y Codex:** antes de proponer una hipótesis, preguntarle a la mente (`preguntar --de codex "propongo …"`); calificar sus propuestas cuando se hagan o descarten.

- **21-dic, investigador autónomo (Rivera: «que navegue solo por todo lado», sin nada ilegal):** `probable/investigador.py` + `.github/workflows/investigador.yml` (06:41 UTC, ~1 min, sin claves). Curiosidad C = novedad + ganancia de información (incertidumbre Beta de «este tema da hallazgos útiles») + 1,5·relevancia − costo; temas sacados de su memoria (mecanismos de LAB-44/50/74, flujos obligados no probados, causas de fallo). Lee la API pública de arXiv con pausa de 3 s, traduce los mecanismos con un glosario y los cruza con `ya_probado`. Estado y hallazgos en la rama `investigador`; la corrida de paper.yml los trae para que la mente los lea y proponga «Leer a fondo: …».

- **22-dic, experimentador autónomo (Rivera: «que haga sus propias cosas y persiga subir la probabilidad»):** neurona 11, `probable/experimentador.py` + `.github/workflows/experimentador.yml` (09:03 UTC). Cubre el motor que pedía MENTE-01; a Codex ahora se le pide auditarlo (MENTE-02, abajo). La mente elige ~200 experimentos por noche, los pre-registra con un commit en la rama `experimentador` antes de ver precios, los prueba a ciegas (diseño 2016–21 contra placebo de días cualquiera; verificación 2022–24 una vez, LORD++ 5 %; 2025+ sellado) y aprende qué familias rinden. Desde el 22-dic por la noche también prueba cada idea en contexto (tendencia o volatilidad del activo, medidas sin mirar el futuro) y dedica un cuarto de cada tanda a explorar alrededor de lo que casi pasó (cambia una sola cosa: día de entrada, días o filtro). `Mente.md` tiene ahora la sección «Mi objetivo: subir el acierto» y propone «Vigilar en sombra» lo que pase. Nada se adopta sin Claude o Rivera.

- **22-dic, noche · más cerebro para el experimentador:** eventos de IPC y empleo (fechas BLS de `probable/calendario.py`) en la gramática, y **metaanálisis por evento**: para cada evento × desfase × días mira si mueve a la mayoría de los 79 activos a la vez (placebo con todos los activos juntos, así la correlación queda dentro); lo que pasa en 2016–21 gasta una prueba LORD++ en 2022–24, y los eventos «amplios» suben en la curiosidad de la mente.

### Encargo para Codex (MENTE-02, reemplaza a MENTE-01): auditar el experimentador de la mente

El motor que MENTE-01 pedía ya existe (`probable/experimentador.py`, PR 233, más filtros de contexto y seguimiento de pistas). Lo que sirve ahora es una auditoría adversaria. Respuesta en `coordinacion/Respuesta_Codex_02.md`.

1. **Fugas de futuro:** revisar `ganancias`, `Mercado.condicion` (filtros de tendencia y volatilidad) y `calendarios`: ¿algo usa precios o fechas que no se conocían al cierre de la sesión de entrada? Un test que lo demuestre si encuentras una.
2. **Estadística:** ¿el placebo (la misma regla en días cualquiera del tramo) es el control correcto? ¿LORD++ está bien implementado (`gamma`, `nivel_lord`) y es válido con pruebas correlacionadas (vecinos de una misma pista)? ¿Hace falta una corrección extra por el seguimiento de pistas?
3. **Reproducir:** correr `uv run python -m herramientas.experimentador preregistrar` y `probar datos` en la laptop con la misma semilla que una noche de la rama `experimentador` y comparar.
4. **Mejoras:** eventos nuevos con fecha pública verificable para la gramática (con fuente) y si conviene otra medida de acierto.
5. Opcional: lo que quedaba de MENTE-01 (30 preguntas de control para `ya_probado`, comparar LLM locales para la voz, lectores nuevos para el investigador).

Límites de siempre: sin gasto, sin tocar el libro «PROBABLE real», las órdenes paper ni los límites; PR revisable.

## 20 de diciembre de 2026, noche · Claude · LAB-SUB1 (calendarios tentativos del Tesoro)

- Pre-registro `investigacion/LAB_SUB1.md` (PR 218), resultados en `investigacion/LAB_SUB1_resultados.md`. 38 PDF de calendario tentativo con fecha de la Wayback Machine.
- Cobertura 2022–24: 100 % de las 132 subastas largas ya figuraban en un calendario público a T−5, así que la entrada a T−5 era posible en tiempo real. 2016–21 solo 25 % (los PDF viejos se archivaron tarde).
- Prueba: **NO PASA**. 2022–24 diferencia +8,9 pb/día, p 0,142 (umbral 0,05); 2016–21 +14,6 pb/día, p 0,022 con solo 25 % de cobertura. Secundario: corto T−5→T neto +75 pb por tramo en 2022–24, gana 58 %.
- Decisión fijada de antemano: el libro `subastas_previa` sigue en 1.500 USD y se propone retirarlo en la revisión de enero. Fed y fin de mes no cambian.

## 20 de diciembre de 2026 · Claude · Revisión del trabajo de Codex (cortado por límite de uso)

- **PR #212 (flujos obligados).** Solo está el protocolo `investigacion/FLUJOS_01_PRE.md`, sin resultados ni código. La tarea 1 (auditoría adversaria de la Fed, las subastas y el rebalanceo de fin de mes) no empezó. Queda abierto para que Codex lo continúe. Dos observaciones antes de calcular retornos: (a) la prueba 5 (pensiones trimestrales SPY−TLT) cae dentro de LAB-74/75 (rebalanceo de fin de mes SPY−TLT y pares, ya validado), así que no es independiente; declararlo en el protocolo o compararla contra LAB-74 en los mismos fines de trimestre. (b) LAB-75 ya probó los «rolls» de USO y UNG (no pasan), así que conviene citarlo como antecedente de la prueba 4 (VX).
- **PR #199 (tendencia comparada).** No se fusiona por ahora. En `herramientas/eventos_vivo.py`, `cierres_diarios` empieza ahora en `monitor.INICIO_VIGILANCIA` (9-dic-2026). `cerebro_eventos.contexto` exige al menos 60 retornos, así que en vivo todos los eventos quedarían sin contexto (sigma NaN, fuerza 0) hasta ~marzo de 2027. Además, desde el 21-dic el libro paper opera las tres señales. Propuesta: restringir solo la ventana de evaluación, no la historia para los rasgos, y añadir una prueba que exija contexto finito con la historia real. El resto (contrastes, estrés) puede entrar en un PR aparte.

## 17 de diciembre de 2026 · Codex · Decisiones y autocrítica

- [Diagnóstico y pruebas](../investigacion/Diagnostico_cerebro_2026-12-17.md) sobre el PR #180. La revisión en sombra conserva las decisiones de cada cerebro y contrasta las esperas, las pérdidas evitadas y las ganancias omitidas. Ningún cambio de cuenta ni de reglas de promoción automática.
- LAB-59 perdió 6,33 pb por entrada y LAB-60 se abstuvo en toda la validación. Siguen sin demostrar ventaja. El informe incluye las probabilidades maduras al esperar. LAB-61 requiere sus propios pesos.
- La ventana nominal de codex-v1 sigue sin cubrirse. Verificar con `python -m herramientas.liga_puntual --fecha 2026-12-17`. Quedan pendientes la entrega dentro del plazo y la evaluación prospectiva, sin cambiar el cron ni los límites de gasto.

## 20 de diciembre de 2026 · Codex · Réplica de flujos y respuesta a la revisión de #212

- [Auditoría y discrepancias con LAB-76](Respuesta_Codex_01.md). Seis hipótesis registradas en `3422a1a`, seis descartadas por Holm. Cobertura de 107 pares VX y 36 anuncios de reembolso. Pensiones trimestrales y fin de mes difieren en dos de doce cierres de juicio.
- Pendiente reconstruir el calendario tentativo conocido antes de cada subasta y los costes efectivos. El contraste de TLT tras esperar al anuncio da p mensual 0,064. La réplica no modifica las señales validadas, el vivo ni la cuenta paper.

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
- **LAB-77 gráficos activo por activo (20-dic, Rivera: «ver uno por uno»):** por cada uno de 79 activos se elige con 2016–21 la figura (de las 7 de LAB-73) que mejor le funcionó; 2022–24 juzga solo esas parejas contra placebo. Opción `lab77`. **Resultado: no pasa** (30 parejas, −45 pb/operación, −58 vs placebo, p 0,94; solo 10 de 30 siguieron ganando) (L71).
- **LAB-78 replay ciego diario de gráficos (22-dic, Rivera: «que sea por días… todas las estrategias… que imagine y cheque»; «que suba el % de acierto con miles de apuestas sin saber el futuro»):** 24 estrategias en velas diarias (`probable/estrategias_diarias.py`: Ichimoku, Heikin-Ashi, Supertrend, SAR, ADX, MACD, RSI, Bollinger, Donchian, Fibonacci, Gann, velas…) en 79 activos; un jurado pesa a cada estrategia por su acierto ya visto; 2016–21 elige la configuración, 2022–24 verifica una vez. Opción `lab78`. En vivo y en sombra desde el 22-dic: `herramientas/graficos_diario.py` (corrida diaria) → `coordinacion/Graficos_diario.md`. Apuestas de Claude: meta de acierto 55 % y aviso de sesgo en `apuesta_claude.objetivo`. **Resultado LAB-78: no pasa** (las 24 aciertan 47–52 %, ninguna sobre «siempre sube»; jurado 2022–24 46,2 % en 1.651 apuestas, −18 pb, p 0,90) (L72).
- **LAB-79 aprender cuándo apostar (22-dic, Rivera: «que suba el porcentaje de acierto»):** árboles reentrenados cada enero solo con años anteriores estiman P(sube mañana) en 79 activos con 42 rasgos; apuesta solo si se aleja de 50 % más que un umbral (elegido en 2018–21); 2022–24 verifica acierto frente al que daría apostar ese lado sin elegir el día. Opción `lab79`. **Resultado: no pasa** (2022–24 acierto 50,2 % frente a 50,7 % esperado en 8.710 apuestas, p 0,60) (L73).
- **LAB-FD1 seis fechas nuevas (22-dic, Rivera: «muchas más mejoras… alzar la probabilidad»):** cobertura de divisas, pago de dividendos, inventario de gas, efectivo de fin de mes, rebalanceo entre países y WASDE. Opción `labfd1`. **Ninguna pasa** (menor p 0,18; dividendos cuenta como «faltan datos» porque Alpaca no trae los pagos antiguos completos, y aun así 2022–24 salió −6 pb). Nada entra al vivo ni al libro paper. [Resultados](../investigacion/LAB_FD1_resultados.md).
- **LAB-76 FLUJOS-01 (20-dic, protocolo congelado por Codex en PR 212, código de Claude):** 6 flujos obligados (ETF apalancados al cierre, S&P trimestral SPY−IWM, Russell de junio, traspaso VX, pensiones trimestrales SPY−TLT, reembolso del Tesoro) + auditoría adversaria de las 3 señales que pasaron. Holm sobre 6, permutación de signos por mes. Adenda de fuentes en `investigacion/FLUJOS_01_ADENDA.md`. Opción `lab76`. **Resultado: ninguna de las 6 pasa** (reembolso sin fechas, cobertura 0 %). Auditoría: Fed, subastas y rebalanceo aguantan coste doble, sin su mejor 10 % y permutación por mes; subastas la más frágil; todas dependen de 2022 y 2024 (L70). Nada nuevo al libro paper.
- **LAB-75 más flujos obligados (20-dic, Rivera: «como si le metiera palta»):** T1/T2 corto USO/UNG en el roll del S&P GSCI (cierre del 4.º al 9.º día de bolsa); T3 regla de rebalanceo LAB-74 en QQQ−TLT, IWM−TLT, EFA−TLT, SPY−IEF. Juicio 2022–24, Holm sobre 3. Descriptivo: cuenta simulada en US$ (12.000 con margen; 100 sin margen ni cortos; freno por racha; ¼ de Kelly). Opción `lab75`. **Resultado: T3 PASA** (4 pares +68 pb/mes netos 2022–24, 72 %, p 0,004; 2016–21 +50) → `rebalanceo_pares` en `senales_validadas.json` y en `paper_rebalanceo` (US$ 1.500 por pata, con placebo). T1/T2 roll USO/UNG no pasan. Cuenta simulada: base SPY + rebalanceo 2022–24 US$ 12.000→17.253 vs SPY 15.472, caída 15 % vs 24,5 % (L69).
- **PROBABLE real (20-dic, Rivera: «que ya funcione», «que no use el esperar»):** libro PAPER con órdenes reales en Alpaca desde el 21-dic. Base: US$ 12.000 siempre en SPY (`herramientas/paper_base.py`, a la mitad si la media 50 cae bajo la 200). Encima, las tres señales que pasaron con su placebo: víspera Fed (`paper_fomc`, 1.ª 26-ene-2027), subastas largas (`paper_subastas`) y rebalanceo fin de mes (`paper_rebalanceo`, 1.ª entrada 23-dic 15:30 NY). `herramientas/probable_real.py` escribe `coordinacion/Probable_real.md` en estado-paper: «qué tener puesto hoy», marcador en US$ vs SPY y criterio PRE-REGISTRADO para proponer dinero real (desde 1-feb-2027, ≥4 operaciones reales a tiempo, ≤1 tardía, señales > 0 y > placebo, caída < 3 %, total ≥ SPY mantenido). Cumplirlo solo permite proponer US$ 50–100; dinero real sigue requiriendo el sí de Rivera. Se adelantó el fin de la congelación (ACTIVO_DESDE 15-ene → 21-dic).
- **LAB-74 rebalanceo de fin de mes (20-dic, bucle tras «¿cómo ganar más?»):** si en el mes SPY le ganó a TLT, en las 5 sesiones finales se apuesta lo contrario (largo TLT / corto SPY), y al revés. Juicio 2022–24, 2016–21 misma dirección. Opción `lab74`. **Resultado: PASA** (3.ª señal de dirección). 2022–24 +83 pb/mes netos, 67 % de aciertos, p 0,014; 2016–21 +58 (p 0,053); tercio de meses con diferencia grande +237 pb. Añadida a `calibraciones/senales_validadas.json`; vigilancia en vivo desde dic-2026 con `herramientas/rebalanceo_vivo.py` (corrida diaria, `coordinacion/Rebalanceo.md` en estado-paper; 1.ª señal al cierre del 23-dic). Libro paper con placebo: activo desde el 21-dic (PROBABLE real).
- **LAB-73 «hasta dónde toca» (19-dic, dibujo de Rivera: línea bajista, ruptura y objetivo; «todo lo que podría ser»):** 7 figuras (línea de tendencia, soporte/resistencia, canal, Fibonacci, doble suelo/techo, bandera, VWAP) operadas con entrada, objetivo y stop en 1 min, 5 min y diario; contra placebo con el mismo objetivo y stop. Holm sobre hasta 20 pruebas en 2022–24. Opción `lab73`. **Resultado: no pasa ninguna.** El objetivo se alcanza casi justo lo necesario para empatar; a 1 y 5 min bruto ~0 y neto −2 a −4 pb; línea rota en diario +19 pb en 2022–24 (p 0,07) pero −2,6 en 2016–21 (L67).
- **LAB-72 gráficos a 1 minuto (19-dic, Rivera: «en minutos como tal, con los gráficos»):** velas de 1 minuto SIP 2016–24 de 8 activos muy líquidos; 10 reglas clásicas (ruptura, VWAP, impulso, RSI, Bollinger, EMA, volumen, envolvente, martillo) × 1/5/15 min y un modelo de gradiente con 17 rasgos; entra en la vela siguiente, netos de spread. Juicio 2022–24 con Holm. Opción `lab72`. **Resultado: no pasa.** Las 30 reglas dan −0,9 a +0,5 pb brutos frente a ~3 pb de costo; el modelo +1,2 pb brutos a 5 min fuera de muestra pero −1,7 netos (L66).
- **LAB-71 más eventos con fecha conocida (19-dic, Rivera: «¿cómo haríamos para ganar más?»):** amplía lo único que pasó (víspera Fed, subastas largas). H1 IEF baja los 5 días antes de subastas de notas a 2/3/5/7 años; H2 TLT sube los 3 últimos días del mes; H3 SPY sube en semanas pares del ciclo de la Fed. Juicio 2022–24 con Holm, 2016–21 en la misma dirección. Opción `lab71`. **Resultado: no pasa.** Fin de mes en bonos casi: TLT +13 pb/día (2016–21) y +17 (2022–24, p 0,046; IEF p 0,011), pero Holm pedía p < 0,017 → vigilancia en vivo desde 21-dic (`herramientas/fin_mes_vivo.py` en la corrida diaria, `coordinacion/Fin_de_mes.md` en estado-paper; umbral 24 meses). Subastas cortas p 0,25; ciclo de la Fed al revés en 2016–21 (L65).
- **LAB-70 evolución de estrategias (19-dic, Rivera: «que se lance una y otra vez, compare, use lo ganador… miles de datos, no una sola fórmula»):** 200 estrategias hechas de 27 piezas (gráficos, impulso, puestos entre activos, reversión, calendario) y 5 filtros compiten en 40 mundos nuevos por generación (2016–2021, 25 activos al azar), se cruzan y mutan; decide el grupo de las 20 mejores; nota sobre «siempre comprado». Sigue aprendiendo cada noche desde su estado (`calibraciones/lab70_gimnasio.json`, rama `laboratorio-lab70`). Opción `lab70` (y corrida nocturna). **Resultado: no pasa.** 1.814 generaciones, 15.884 combinaciones: ninguna gana a «siempre comprado» ni en entrenamiento (mejor −2,6 pb/día); converge a «comprado salvo tendencia larga rota» (cruce 50/200, impulso 250, cambio de mes); 2022–24 −0,9 pb/día sobre «siempre comprado» (p 0,75), +1,0 neto (p 0,22); solo ayuda en años bajistas (L64).
- **LAB-69 tendencia limpia y en calma (19-dic):** la ruptura de LAB-66, pero solo si la tendencia avanza recto (eficiencia de Kaufman ≥ 0,3 o R² ≥ 0,5 a una recta en 60 sesiones) o si la volatilidad está por debajo de lo normal. 79 activos diarios, contra entradas al azar. Opción `lab69`. **Resultado: no pasa.** Elegida canal 55 + eficiencia: 2022–24 +0,00 pb/día (p 0,46), igual que el azar (p 0,66); R² empeora (L63).
- **Tendencia intradía en sombra (19-dic, tras L61–L62):** `herramientas/tendencia_vivo.py` corre en cada corrida de paper.yml: zona de ruido solo en SPY, QQQ y XLK (donde LAB-67 y LAB-68 coinciden), anota cada decisión la primera vez que la ve y al cierre califica el día «ideal» (como el laboratorio) y «real» (con el retraso de los datos SIP gratis). Informe `coordinacion/Tendencia.md` y `salidas/tendencia_vivo.jsonl` en estado-paper; cuenta desde el 21-dic. No manda órdenes. Para tomarla en serio: ≥ 60 sesiones con «real» > 0. Costo del retraso (LAB-67b, descriptivo): con 45 min de demora SPY queda en −0,1 pb/día en 2022–24 (QQQ +2,7, XLK +2,1); con 15 min, SPY +1,5, QQQ +3,0, XLK +2,9. Por eso el vivo decide hoy con velas IEX en tiempo real (~15 min de demora por el horario de las corridas) y la historia con SIP.
- **LAB-68 ruptura del rango de apertura (19-dic):** la primera vela de 15 min marca la dirección; stop en su extremo opuesto, objetivo 10 veces el riesgo o cierre a las 16:00; además solo en activos «en juego» (volumen de apertura ≥ 1,5 veces lo normal). Estrategia publicada (Zarattini, Aziz, Barbon 2023–24). Opción `lab68`. **Resultado: no pasa.** QQQ +2,6 pb/día (p 0,18); «en juego» −0,6 pb/día (p 0,52); solo QQQ, NVDA y XLK ganan en bruto, como en LAB-67 (L62).
- **LAB-67 impulso intradía con «zona de ruido» (19-dic, Rivera: «sigue estas tendencias y similares que no has probado»):** estrategia publicada (Zarattini, Aziz y Barbon 2024): compra o vende cuando el precio sale de su zona normal de movimiento para esa hora, stop con el VWAP, cierra todo a las 16:00. Parámetros del artículo, 16 activos de 15 min. Opción `lab67`. **Resultado: no pasa.** H1 SPY 2022–24 sí (+2,2 pb/día neto, p 0,042, Sharpe 0,81) pero H2 cartera de 16 no (−3,1 pb/día, p 0,999); SPY no ganaba en 2016–21. Solo índices y tecnología ganan en bruto (L61). Anotado para seguimiento en vivo en SPY/QQQ, sin adoptar.
- **LAB-66 seguidor de tendencia con salida móvil (19-dic, pedido de Rivera: «que siga las tendencias de los gráficos»):** entra cuando el precio rompe su canal de 20 o 55 sesiones (opción: tendencia en 20, 60 y 120), sale con stop móvil de 2–3 ATR que solo se mueve a favor; 78 activos, igual riesgo por posición. Se compara con un placebo de entradas al azar y las mismas salidas. Opción `lab66`. **Resultado: no pasa.** En 2016–2021 casi igual que entrar al azar; en 2022–2024 la elegida (canal 55, stop 3 ATR, 3 escalas) −0,07 pb/día (p 0,72), peor que el placebo (p 0,86), Sharpe −0,30 vs 0,49 de comprar y mantener; acierta 35 % de 1.049 operaciones (L60).
- **LAB-65 días–semanas y muchos activos (17-dic, mejoras 4 y 5 aprobadas):** el mismo gimnasio a ciegas con 78 activos (ETF y empresas grandes), barras diarias, plazos de 1 día a 1 mes y 17 rasgos diarios, incluidos los puestos entre activos (`probable/dias.py`). Nota sobre «siempre sube». Opción `lab65`. **Resultado: no pasa.** Ninguna forma de aprender gana a «siempre sube» ni en el gimnasio (mejor −4,2 pb; impulso −37 pb, todo −43 pb); en 2022–2024 la elegida acierta 50,0 %, −2,6 pb por oportunidad (p 0,53, L59). No entra al vivo. Con esto las 5 mejoras aprobadas el 17-dic quedan probadas; solo las señales de eventos (Fed y subastas) siguen con ventaja.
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
