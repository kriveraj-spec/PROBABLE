# Lecciones del cerebro (reglas que aplica al decidir)

Versión estructurada de las lecciones de la [memoria compartida](../Memoria_compartida.md). Cada regla dice de dónde sale.

| # | Regla | Evidencia |
|---|---|---|
| L1 | Un efecto solo cuenta después de costos, a igual riesgo que el mercado y con corrección por todas las variantes probadas | LAB-1 a LAB-13 |
| L2 | Un porcentaje de acierto sin los controles "siempre sube" y frecuencia histórica no significa nada | Diagnóstico de decisiones (PR #41) |
| L3 | Leer el gráfico (CNN, LSTM, GBM con 60 días de precio) no anticipa la dirección más allá de la deriva alcista | LAB-11, LAB-12, diagnóstico |
| L4 | La tendencia simple no le gana al mercado, aunque se mueve al revés que él (correlación −0,3) | LAB-8, LAB-13 |
| L5 | Operar a diario se come la ventaja en costos; el horizonte mínimo útil es semanal | LAB-11, LAB-13 |
| L6 | El régimen anticipa el **riesgo** del mes siguiente, no su **dirección** | [regimenes.md](regimenes.md) |
| L7 | 2010–2024 fue un mercado excepcional; un resultado de ese periodo no se generaliza sin otro periodo | LAB-10, LAB-12 |
| L8 | Un diseño que pasa y una validación que falla es lo normal: la previa escéptica (≈ 5–10 %) está justificada | LAB-10 |
| L9 | Sin hipótesis validada, la única decisión permitida es "no operar"; el agente de riesgo la impone | C4 (`riesgo.py`) |
| L10 | En 65 mercados diarios, la reversión de corto plazo pierde tras costos; a semanas y meses domina la persistencia | LAB-15 |
| L11 | Entre industrias y mercados, el bajo riesgo (volatilidad o beta) no gana a igual riesgo; la anomalía vive en acciones individuales | LAB-16 |
| L12 | Reducir la exposición al mercado cuando sube la volatilidad controla pérdidas pero no gana más a igual riesgo; se usa para el tamaño, no como fuente de ganancia | LAB-17 |
| L13 | Tamaño por riesgo, tendencia de 200 sesiones y su combinación mejoran el Sharpe del mercado en 1991–2009 sin significancia; el agente usa el tamaño por riesgo solo para controlar pérdidas | LAB-18 |
| L14 | La estructura del VIX (VIX/VIX3M) a horizonte diario reduce caídas pero no gana más a igual riesgo; apostar al rebote tras el pánico pierde | LAB-19 |
| L16 | Promediar dos modelos de riesgo muy correlacionados (0,92) diluye al mejor; combinar solo vale con información distinta | LAB-21 |
| L17 | El diferencial de crédito no mejora P(caída) sobre la volatilidad; las series mensuales clásicas ya están en la volatilidad | LAB-22 |
| L18 | Ejecutar a la apertura mejora poco las peores semanas (CVaR 5 % −2,52 % frente a −2,59 %); el primer golpe de un crash no se evita con el momento de ejecución | LAB-23 |
| L19 | En reportes de resultados el rango de acciones individuales falla 1 de cada 4 veces; ensancharlo no mejora el puntaje global de forma significativa (p 0,25) | LAB-24 |
| L20 | La volatilidad realizada de barras de 15 minutos mejora el rango a 1 día en 13 de 16 activos (p 0,0003, efecto pequeño) | LAB-25 |
| L21 | El impulso intradía de media hora no predice en 2022–2024 (acierto 50 %, neto −2,4 pb/día) | LAB-26 |
| L22 | La deriva tras reportes en 59 empresas grandes es pequeña y no significativa (+0,43 % en 20 días, p 0,10) | LAB-27 |
| L23 | El HAR no mejora a la media exponencial de la RV de 15 minutos (p 0,35) | LAB-29 |
| L24 | Mezclar VIX y volatilidad realizada mejora el rango de los ETF de acciones 1,7 % (p < 0,001) | LAB-30 |
| L25 | En cripto (Alpaca) la realizada de 15 minutos es peor que la media diaria (p 0,90) | LAB-31 |
| L26 | A 5 sesiones la mezcla mejora el puntaje (p 0,0003) pero no se adopta: cobertura 86,999 % < 87 % pre-registrado | LAB-32 |
| L27 | Recalibrar con los últimos 750 z empata con la calibración fija (p 0,37) | LAB-33 |
| L28 | La búsqueda autónoma de 9.254 reglas intradía no encuentra ventaja (Reality Check p 0,158; 0/10 en prueba); lo que persiste es lo que pierde | LAB-34 |
| L29 | ACI empata con la escala aprendida (p 0,81); la escala aprendida ya da 89,2 % de cobertura a 5 sesiones | LAB-35 |
| L30 | Con la escala aprendida en ambos, la mezcla a 5 sesiones ya no mejora (p 0,18) | LAB-36 |
| L31 | Una estimación mejor de los fallos de un intervalo no da la dirección del precio. Conservar las exclusiones en el ajuste y distinguir el modelo base de la mezcla. | [F1 en 16 activos](../../investigacion/Replica_F1_16_resultados.md) |
| L32 | Comparar umbrales de fracciones con conteos enteros. Repetir la prueba de recaída y de estrés moderado antes de retirar alertas. | [F2 y F3 descartadas](../../investigacion/Replica_F1_16_resultados.md) |
| L33 | Un salto sobre una vela ausente no equivale a un retorno de 15 minutos. Interrumpir el aprendizaje de volatilidad y conservar el vencimiento exacto del pronóstico previo. | [Continuidad SIP](../../investigacion/Revision_rango_F1_resultados.md) |
| L34 | Una mejora acumulada puede ocultar errores recientes. Contrastar las dos referencias y los dos periodos antes de interpretar el resultado. | [Revisión de apertura](../../investigacion/Revision_rango_F1_resultados.md) |
| L35 | Medir el neto tras costos junto con el acierto. En el escenario sintético de cola, 25 aciertos de 29 decisiones produjeron una pérdida media de 23,97 pb. | [Dirección en sombra](../../investigacion/LAB42_Codex_v1_resultados.md) |
| L36 | Puntuar también las abstenciones al medir probabilidad. Separar el costo de adaptarse tras un giro del resultado del periodo completo. | [Inversión de patrón](../../investigacion/LAB42_Codex_v1_resultados.md) |
| L37 | La habilidad de trading casi nunca existe (menos del 1 % de day traders gana de forma predecible; 97 % pierde), pero cuando existe persiste entre los mejores. Se reconoce con un registro largo y prospectivo, nunca con un mes bueno | [Aprender de traders](../Aprender_de_traders.md), LAB-T1 |
| L38 | Un récord sin el número total de participantes no es evidencia: libros, campeonatos y redes muestran sobrevivientes (USIC 2022: 8 % ganaba a los 10 meses) | [Aprender de traders](../Aprender_de_traders.md) |
| L39 | Una ventaja real suele ser pequeña y vive de repetirse muchas veces con costo bajo (Medallion). Si el costo supera la ventaja por apuesta, no hay ventaja | Medallion; L5 |
| L40 | El tamaño sale de la ventaja medida (Kelly, Thorp): ventaja cero → tamaño cero; con ventaja, solo 1/4 a 1/2 de Kelly porque la ventaja estimada tiene error | Thorp; pendiente LAB-T6 |
| L41 | Un stop-loss suma ganancia solo si los precios tienen persistencia (Kaminski y Lo 2014). A 2 h no la hay (LAB-40): el stop sirve para limitar el daño, no para ganar más | Kaminski y Lo; LAB-40 |
| L42 | Concentrar el tamaño en las pocas señales que pasaron (víspera de la Fed, subastas) y pasar en el resto: las «mejores ideas» de los gestores ganan, el resto de su cartera no | Cohen, Polk y Silli; LAB-44, LAB-50 |
| L43 | Tras una racha de pérdidas mayor que la esperada por la volatilidad, bajar el tamaño a la mitad y revisar antes de volver: es un freno, no una señal | Práctica de traders (Market Wizards); sin prueba en PROBABLE, pendiente LAB-T7 |
| L44 | 13F, COT y compras de directivos llegan con días o semanas de retraso: sirven como contexto de semanas, no para decidir a horas | [Aprender de traders](../Aprender_de_traders.md) |
| L45 | Una ventaja de evento se gana manteniendo la posición todo el evento (noche incluida) y pagando el costo una vez. Cortar la víspera de la Fed en ventanas de 2 h la convierte en pérdida (−1 pb por apuesta tras costos) | [LAB-T8](../../investigacion/LAB_T8_resultados.md) |
| L46 | La liquidez semanal de la Fed (activos y liquidez neta) no anticipa la semana siguiente de los índices (p 0,31 y 0,99; signos que cambian por época). Usarla como contexto de meses, no como señal | [LAB-T2](../../investigacion/LAB_T2_resultados.md) |
| L47 | Los extremos del COT (especuladores muy cortos o muy largos) no anticipan la semana siguiente en SPY, TLT ni oro (p 0,31–0,71; correlación ≈ 0). Contexto de posicionamiento, no señal | [LAB-T3](../../investigacion/LAB_T3_resultados.md) |
| L48 | Un aprendiz en línea con paso grande y 16 activos que vencen a la vez persigue el último movimiento del mercado y queda peor que una moneda (AUC 0,48). Aprender despacio y por lotes lo arregla, pero tampoco encuentra dirección a 2 h (AUC 0,51; Brier apenas peor que la tasa base). Velas y volumen no suman | [LAB-54](../../investigacion/LAB54_resultados.md), [LAB-55](../../investigacion/LAB55_resultados.md) |
| L49 | Las figuras clásicas del manual (HCH, doble techo o suelo, triángulo, bandera, Fibonacci, Gann, RSI y Bollinger para revertir, soportes y resistencias) no anticipan las 2 h siguientes en 16 activos 2022–2024: 0/13 pasan y todas pierden tras costos. Pista post-hoc solo para el vivo: lo que sí se inclina es la tendencia de la sesión (pendiente, media 50, pivote del día y RSI alto → sube; AUC 0,52) | [LAB-56](../../investigacion/LAB56_resultados.md) |
| L50 | Explorar con muestreo de Thompson entre 130 ideas simples (rasgos de velas, volumen, gráficos y mezclas al azar) no gana: −1,6 pb sobre la deriva y −4,7 pb neto en 2022–2024 (p 0,98). Su confianza va al revés (≥60 % acierta 49 %): las ideas con pocos datos y racha de suerte suben al tope. Explorar sirve si alguna idea tiene ventaja real; con precios de 15 min ninguna la tiene | [LAB-57](../../investigacion/LAB57_resultados.md) |
| L51 | Diagnosticar y corregir cómo aprende (acierto neto de costos, previa contra rachas, condición del mercado, memoria de errores) no crea señal: explorador-v2 acierta 49,9 % y pierde 5,1 pb en 2022–2024, en las cuatro condiciones. La causa de fondo de casi todas las pérdidas de dirección a 2 h es ruido + costo: con ~4 pb de costo y movimientos de ~25 pb, hay que acertar ~56 % para no perder | [LAB-58](../../investigacion/LAB58_resultados.md) |
| L52 | Juntar en un solo cerebro todos los rasgos que por separado no sirvieron (63: gráficos, velas, volumen, diario, otros mercados, Fed) y dejarle elegir plazo y esperar no crea señal: acierta 50,1 % y pierde 6,3 pb en 2022–2024. Peor: entra el 98 % de las veces porque su «convicción» mide solo la incertidumbre de los pesos, que se achica con muchos datos aunque no haya señal; esperaba +15 a +126 pb y obtuvo ~0. Una convicción útil tiene que medirse contra resultados reales (autocalibración, LAB-60) | [LAB-59](../../investigacion/LAB59_resultados.md) |
| L53 | Un cerebro que se mide a sí mismo descubre que sus 63 rasgos predicen al revés: β entre −0,22 y −0,54 en los 4 plazos al cierre de 2024. Por eso no entró nunca en 2022–2024 (solo en 2016 y 2018). Medirse contra resultados reales sí sirve para saber cuándo NO entrar (evita las −6,3 pb de v1), pero no crea señal. No usar el «contrario» de β < 0: es sobreajuste visto después, no una regla pre-registrada | [LAB-60](../../investigacion/LAB60_resultados.md) |
| L54 | Cuando cada rasgo tiene que ganarse el voto acertando antes (jurado con error agrandado por datos solapados), ninguno de los 24 rasgos de gráficos entra en ningún plazo en 2016–2024, y el cerebro nunca apuesta. Las tres versiones del cerebro integrado coinciden: lo honesto con estos datos es esperar. Hace falta información nueva (eventos validados, noticias en vivo) o evidencia prospectiva, no otra forma de mezclar los mismos precios | [LAB-61](../../investigacion/LAB61_resultados.md) |
| L55 | Las dos señales de eventos siguen ganando fuera de muestra en 2022–2024 tomadas todas (+61 pb por evento, p 0,01): víspera de la Fed y TLT antes de las subastas. Un segundo modelo que decida la fuerza con el contexto (metaetiquetado) no mejora a tomarlas todas (p 0,78) con ~240 eventos. Mejor tamaño fijo y evidencia prospectiva que filtrar con pocos datos | [LAB-62](../../investigacion/LAB62_resultados.md) |
| L56 | La venta en corto diaria de FINRA no anticipa la dirección: en 2022–2024 acierta 50,4 % a 1 sesión (−1,4 pb, p 0,68) y a 5 sesiones no supera a «siempre sube» (p 0,66). Casi todo ese volumen es liquidez de creadores de mercado, no apuestas bajistas informadas. La información «fuera del precio» también tiene que demostrar que es información nueva | [LAB-63](../../investigacion/LAB63_resultados.md) |
