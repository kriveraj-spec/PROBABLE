# Memoria compartida de PROBABLE (Claude ↔ Codex)

Fuente única de contexto para los dos asistentes. El rumbo está en el [plan maestro](Plan_maestro.md) y el estado de cada hipótesis en `registro_hipotesis.json` (`uv run python -m probable.cerebro`). Quien cierre un trabajo actualiza este archivo en el mismo PR. Las entradas son breves y enlazan al documento con el detalle.

## Reglas fijas (decididas por Rivera)

- Solo simulación. Sin dinero real, órdenes reales ni gastos sin consultar.
- Consultar a Rivera antes de: gastar, usar dinero real, cambiar permisos, acciones destructivas o cambiar decisiones fundamentales.
- Autonomía para mejoras reversibles. Rivera aprobó (8 dic 2026) fusionar lo que el asistente considere una mejora.
- Claves solo en `.env`. Los precios de Alpaca (`datos/`, `salidas/`) no se suben.
- **La prueba final desde el 2 ene 2025 está sellada.** Solo se abre con un protocolo fijado y etiquetado antes.
- Cada experimento se pre-registra con una etiqueta git antes de mirar rendimientos.
- Diseño 2016–2021, validación 2022–2024, prueba final 2025+.
- Con varias variantes, contraste conjunto (Reality Check max-t) y umbral p ajustado < 0,05.

## Registro de experimentos

| Etiqueta | Qué probó | Resultado | Detalle |
|---|---|---|---|
| G01-v1 | Rechazo de nivel en velas de 15 min, SPY | No cumple: validación p = 0,20, IEX cambia de signo | [resultados](../investigacion/G01_v1_resultados.md) |
| G01-v2 | G01 sin la vela de 9:30, 10 ETF | No cumple: coef. −0,009 %, p = 0,65. Familia cerrada | [resultados](../investigacion/G01_v2_resultados.md) |
| LAB-1 | 24 reversiones diarias con filtros de régimen | Ninguna pasa (p ajustado ≥ 0,99) | [resultados](../investigacion/Laboratorio_resultados.md) |
| LAB-2/3 | 36 variantes intradía de momentum y rupturas (Codex) | Ninguna pasa tras costos (p ajustado ≥ 0,86) | [revisión](Impulso_revision.md) |
| LAB-4 | 12 variantes mensuales: rotación, tendencia, cambio de mes, víspera | Ninguna pasa (p ajustado ≥ 0,67) | [resultados](../investigacion/LAB4_resultados.md) |
| LAB-5 | Cambio de mes y momentum de industrias, French 1926–2024 | Pasan el diseño; ninguna supera la validación. TOM −4/+3 sigue vivo (+0,37 %, p 0,046 frente al umbral 0,0167) | [resultados](../investigacion/LAB5_resultados.md) |
| LAB-6 | Solo TOM −4/+3: internacional (French) y 8 ETF reales (Stooq) | Internacional pasa (p 0,029); ETF queda en p 0,059. No supera; familia TOM cerrada. Prob. del cerebro 20,5 % | [resultados](../investigacion/LAB6_resultados.md) |
| LAB-7 | Predicción mensual del mercado con VIX, prima de varianza (VRP), tasas, crédito y estructura del VIX (FRED + French) | Ninguna pasa el diseño. Mejor: VRP (R² OOS 5,2 %, t CW 1,74, p ajustado 0,21), con la ganancia concentrada en 2008–09 y 2011. Validación sin abrir. Prob. del cerebro 3 % | [resultados](../investigacion/LAB7_resultados.md) |
| LAB-8 | Seguimiento de tendencia en 16 mercados (acciones, divisas, petróleo, bonos), 6 variantes | Diseño 1975–2009: las 6 pasan (t 3–5). Validación 2010–2024: ninguna; la mejor rinde 0 % neto. Prob. del cerebro 1,1 % | [resultados](../investigacion/LAB8_resultados.md) |
| LAB-9 | Aprendizaje automático walk-forward (ridge, boosting, bosque, ensamble) en los 16 mercados | Diseño 1990–2009: pasan 3 de 4. Validación 2010–2024: los 3 pierden; redescubren la tendencia (corr. 0,6–0,7). Prob. 1,2 % | [resultados](../investigacion/LAB9_resultados.md) |
| LAB-10 | Primas de riesgo (acciones, plazo, carry, venta de varianza) en igual riesgo, frente a solo acciones | Diseño 1994–2009: las 3 pasan (Sharpe 0,9–1,1 frente a 0,33). Validación 2010–2024: no superan a unas acciones excepcionales (Sharpe 0,86), pero RP_IGUAL rinde 3,5 % con caída de −10 %. Se corrigió y declaró un hueco de datos tras ver la validación | [resultados](../investigacion/LAB10_resultados.md) |
| LAB-11 | Lector de mercado propio: CNN, LSTM y boosting leen el gráfico de 60 días de 65 mercados (1,4 M de ejemplos, GPU) y deciden sube o baja a 1 y 5 días | Diseño 1995–2009: ninguna supera al mercado a igual riesgo. La mejor es GBM a 5 días (7,6 % anual, Sharpe 0,88 frente a 0,33; t 2,0; p ajustado 0,11). Aciertan 51–54 %: hay señal, pero los costos se la comen a 1 día | [resultados](../investigacion/LAB11_resultados.md) |
| LAB-12 | Réplica fuera de muestra (2010–2024) de la mejor variante de LAB-11, GBM a 5 días, sin cambios | Falla: 1,5 % anual con Sharpe 0,21, frente a 13,4 % y 0,76 del mercado (t −2,4). Acierta el 54 % (el 58 % a 20 días) pero no le gana al mercado. Se cierra la familia de lectura de gráficos | [resultados](../investigacion/LAB12_resultados.md) |
| LAB-13 | Fábrica de tendencias: 198 reglas (momentum, cruces, rupturas; rebalanceo de 1, 5 y 20 días; 3 universos) en 65 mercados diarios | Diseño 1995–2009: ninguna supera al mercado (mejor t 0,96; p ajustado 0,56). La tendencia tiene correlación −0,3 con el mercado: candidata como complemento, no como reemplazo | [resultados](../investigacion/LAB13_resultados.md) |
| LAB-14 | Mercado de EE. UU. + tendencia lenta de 65 mercados a igual riesgo (complemento, no reemplazo) | Diseño 1995–2009: Sharpe 0,70 frente a 0,32, pero p = 0,056 (no pasa por poco); la validación no se abre. Propuesto: vigilancia en vivo y consulta a Codex sobre una réplica | [resultados](../investigacion/LAB14_resultados.md) |
| LAB-15 | Reversión de corto plazo: 108 reglas en 65 mercados (primer lote automático, `herramientas/lote.py`) | Diseño 1995–2009: ninguna pasa (mejor t 0,30). La reversión diaria pierde tras costos; cierra la familia | [resultados](../investigacion/LAB15_resultados.md) |
| LAB-16 | Bajo riesgo: 64 reglas de volatilidad y beta en 65 mercados (segundo lote automático) | Diseño 1995–2009: ninguna pasa (mejor t 0,89). Las industrias tranquilas son casi el mercado (corr. 0,92); el largo-corto pierde | [resultados](../investigacion/LAB16_resultados.md) |
| LAB-17 | Mercado de EE. UU. gestionado por volatilidad (1/varianza, 1/volatilidad, terciles), 1937–1975 | Ninguna pasa: 1/varianza rinde menos que el mercado a igual riesgo (t −1,2). La volatilidad sirve para controlar pérdidas, no para ganar más | [resultados](../investigacion/LAB17_resultados.md) |
| LAB-18 | Cuenta del agente: tamaño por riesgo, tendencia de 200 sesiones y su combinación, 1991–2009 | Ninguna pasa: Sharpe 0,49–0,54 frente a 0,43, sin significancia (mejor t 1,16). El agente en vivo usa el tamaño por riesgo | [resultados](../investigacion/LAB18_resultados.md) |
| LAB-19 | Estructura del VIX (VIX/VIX3M) a horizonte diario: curva, rebote tras pánico y gradual, 2008–2015 | Ninguna pasa (mejor t 0,33). Reduce caídas pero no gana más a igual riesgo; el rebote pierde | [resultados](../investigacion/LAB19_resultados.md) |
| LAB-21 | Promedio del simulador y la logística para P(caída mensual > 5 %), 1970–2024 | No pasa: Brier 0,08613 frente a 0,08573 del simulador solo (p 0,84). Correlación 0,92 entre ambos. El simulador sigue solo | [resultados](../investigacion/LAB21_resultados.md) |
| LAB-22 | Diferencial de crédito Baa−Aaa añadido a la volatilidad para P(caída mensual > 5 %), 1970–2024 | No pasa: nivel p 0,82, cambio p 0,44. Lo que sabe el crédito ya está en la volatilidad | [resultados](../investigacion/LAB22_resultados.md) |
| LAB-23 | Ejecutar las decisiones a la apertura siguiente en vez del cierre siguiente (SPY, 2010–2024) | Pasa por poco (p 0,03): CVaR 5 % semanal −2,52 % frente a −2,59 %, mismo rendimiento. Se valida en vivo con una cuenta simulada paralela | [resultados](../investigacion/LAB23_resultados.md) |
| LAB-24 | Ensanchar el rango de acciones individuales en ventanas con reporte de resultados (5 acciones, 2022–2024) | No pasa (p 0,25): el puntaje global apenas mejora, aunque en las ventanas de reporte la cobertura sube de 76 % a 94 %. La ficha avisa del reporte sin cambiar el rango | [resultados](../investigacion/LAB24_resultados.md) |
| LAB-25 | Volatilidad realizada con barras de 15 minutos frente a la de cierres diarios (16 activos, 2022–2024) | Pasa (p 0,0003): el rango a 1 día mejora 0,6 % en el puntaje, en 13 de 16 activos, con la misma cobertura. Adoptada en el diario a 2 horas y en la ficha | [resultados](../investigacion/LAB25_resultados.md) |
| LAB-26 | Impulso intradía: la noche y la primera media hora predicen la última media hora (SPY, 2022–2024) | No pasa (p 0,97): acierto del signo 50 %, neto −2,4 pb por día; también pierde en QQQ, IWM y DIA | [resultados](../investigacion/LAB26_resultados.md) |
| LAB-27 | Deriva tras la reacción al reporte de resultados (59 empresas grandes, 2022–2024) | No pasa (p 0,10): +0,43 % en 20 días, casi todo tras caídas; en 2016–2021 fue casi nula | [resultados](../investigacion/LAB27_resultados.md) |
| LAB-28 | Deriva tras reportes evaluada solo con reportes futuros | En curso: vigilancia diaria; se evalúa con 300 eventos o el 2028-12-31 | [vivo](Reportes_vivo.md) |
| LAB-29 | Volatilidad HAR (día, semana, mes) frente a la media exponencial de la RV de 15 minutos | No pasa (p 0,35): empate, −0,1 % de puntaje | [resultados](../investigacion/LAB29_resultados.md) |
| LAB-30 | Mezcla 50/50 del VIX y la volatilidad realizada en 8 ETF de acciones | Pasa (p < 0,001): rango a 1 día 1,7 % mejor, 7 de 8 ETF, cobertura más pareja (84–92 % frente a 81–95 %). Adoptada en el diario a 2 horas y la ficha | [resultados](../investigacion/LAB30_resultados.md) |
| LAB-31 | Volatilidad realizada de 15 minutos en BTC/USD y ETH/USD | No pasa (p 0,90): es peor (+2,3 % de puntaje) en ambos y también a 2 horas; probable ruido de microestructura de una sola plaza | [resultados](../investigacion/LAB31_resultados.md) |
| LAB-32 | Mezcla VIX + realizada en el rango a 5 sesiones de 8 ETF | H1 pasa (p 0,0003, −1,9 % de puntaje) pero la cobertura quedó en 86,999 % < 87 % pre-registrado: no se adopta. Con solo el VIX la cobertura a 5 sesiones también se queda corta (86,7 %) | [resultados](../investigacion/LAB32_resultados.md) |
| LAB-33 | Cuantiles del rango con los últimos 750 z cerrados frente a calibración fija (10 activos, 5 sesiones) | No pasa (p 0,37): empate; arregla XLK pero empeora QQQ, DIA, XLF y XLV | [resultados](../investigacion/LAB33_resultados.md) |
| LAB-34 | Búsqueda autónoma: 9.254 reglas intradía en 16 activos, 3 rondas de aprendizaje con validación | No pasa: Reality Check p 0,158; 0 de 10 elegidas pasan Holm en 2022–2024. Lo que persiste son las perdedoras (las que operan más) | [resultados](../investigacion/LAB34_resultados.md) |
| LAB-35 | Rango que corrige su nivel tras cada acierto o fallo (ACI) frente a la escala aprendida vigente | No pasa (p 0,81): empate. La escala aprendida ya lleva la cobertura a 5 sesiones a 89,2 % | [resultados](../investigacion/LAB35_resultados.md) |
| LAB-36 | Mezcla VIX + realizada a 5 sesiones con la escala aprendida en ambos (8 ETF) | No pasa (p 0,18): la ventaja baja de 1,9 % a 0,4 %; ambos cubren 89,7 % | [resultados](../investigacion/LAB36_resultados.md) |
| PR106-réplica | Mezcla escala fija + memoria del rango a 2 horas (Codex) en 16 activos, 2018–21 y 2022–24 | Pasa de forma consistente: la mezcla mejora el Winkler frente a la base en 30 de 32 casos y frente a la memoria sola en 30 de 32 (efectos pequeños). **Integrada en vivo** | [Respuesta_Claude_04](Respuesta_Claude_04.md) |
| PR84-réplica | 7 estudios de dirección y entradas a 2 horas de Codex en 15 activos (CPER sin liquidez a 15 min) | Ninguno gana al efectivo ni al azar de igual frecuencia; los 30 dictámenes de autocrítica dicen «esperar». PR 84 queda como investigación | [Respuesta_Claude_04](Respuesta_Claude_04.md) |
| LAB-37 | Mezcla base + memoria del PR 106 en el rango diario a 5 sesiones (10 activos, 2022–24) | No pasa (p 0,92): empeora el puntaje y baja la cobertura a 87,4 % (XLK 78,9 %). Con un voto por día y ventanas solapadas, el peso se va a la escala fija en años tranquilos. Se queda la escala aprendida | [resultados](../investigacion/LAB37_resultados.md) |
| LAB-38 | Rango de 2 horas cuya escala suma lo que ya se movió la sesión (λ = fracción del perfil transcurrida), 15 activos, 2022–24 | **Pasa** (p < 0,0001): −3,7 pb de Winkler (−1,4 %), mejora en 15 de 15, cobertura 88,9 %. **Adoptado en vivo** para acciones y ETF | [resultados](../investigacion/LAB38_resultados.md) |
| LAB-39 | Noche frente a día: comprar al cierre y vender a la apertura (cartera de 8 ETF, 2022–24) | **No pasa** (H1 p 0,71: −1,1 pb/día neto; H2 p 0,51). La noche dominó en 2016–21 (+123 % frente a +13 %), se invirtió en 2022 y volvió en 2024: sin patrón estable | [resultados](../investigacion/LAB39_resultados.md) |
| LAB-40 | Tras romper el rango de 2 h (primera ruptura del día), apostar a la reversión las 2 h siguientes, 15 activos, 2022–24 | **No pasa** (H1 p 0,86: −2,0 pb neto por fecha; H2 p 0,29). Revierte el 48 % de las veces en ambos periodos: romper el rango no dice hacia dónde sigue | [resultados](../investigacion/LAB40_resultados.md) |

## Lecciones acumuladas

1. Con ETF líquidos y US$1.000, el costo de ida y vuelta es ≈ 0,02–0,03 %. Cualquier señal intradía necesita una ventaja bruta mayor que eso, y ninguna la tuvo.
2. Las señales que solo miran el precio pasado del mismo activo (reversión, momentum, velas, rupturas) no mostraron ventaja en 2016–2021.
3. Más tiempo en la posición no ayudó en intradía (1 h > 2 h).
4. El volumen no aportó en G01 ni en LAB-2/3.
5. Comparar contra "operar todos los días" premia operar menos. El control correcto opera con la misma frecuencia.
6. Los datos reales tienen huecos (p. ej. QQQ y TLT el 2016-02-22). El código debe omitir sesiones incompletas sin inventar precios.
7. En baja frecuencia los costos dejan de importar, pero con 6 años solo se detectan efectos grandes. El cuello de botella ahora es la cantidad de datos.
8. El cambio de mes fue positivo en 8 de 10 ETF (t = 0,80): candidato para LAB-5 con datos diarios largos.
9. El laboratorio sí detecta efectos reales: la réplica del cambio de mes 1926–1987 dio t = 6,85. Los fracasos anteriores no se deben a un método que lo rechaza todo.
10. Las anomalías publicadas decaen: la ventana clásica −1/+3 del cambio de mes murió después del 2000.
11. La ventana ancha −4/+3 aparece con tamaño parecido en 4 regiones y 8 ETF, y no en bonos ni oro, pero no llegó al umbral en ETF. Es la mejor pista hasta ahora. Propuesta: vigilarla en simulación en vivo (sin la prueba final) para acumular meses nuevos.
12. Los errores de programación se detectan mejor con salvaguardas de entrada (p. ej., rechazar precios donde van rendimientos) que revisando a ojo.
13. Vigilar en vivo un efecto mensual pequeño es lentísimo: con δ = 0,25 % y σ = 2,8 % por cambio de mes, la prueba secuencial necesita ≈ 470 meses de media para decidir. La vigilancia del cambio de mes es un registro honesto, no una vía rápida.
14. La información que no sale del precio tampoco basta por sí sola. La prima de varianza fue la mejor pista (R² 5 %), pero su ventaja aparece casi solo en crisis, y seis variantes diluyen el umbral. Una prueba futura debe ser de una sola hipótesis y condicionada a régimen.
15. Una anomalía publicada no es una ventaja disponible. El seguimiento de tendencia se replica con t = 5 antes de 2010 y no rinde nada después. El laboratorio funciona; lo que se acabó es el efecto.
16. El aprendizaje automático no crea información: con 16 mercados mensuales redescubre la tendencia y falla igual que ella. El boosting sobreajusta con tan pocos datos. Más modelos sobre la misma información no ayudan; hace falta información nueva o cambiar el objetivo (primas de riesgo).
17. Las primas de riesgo existen, pero "ganarle a las acciones" depende del periodo: en 2010–2024 las acciones de EE. UU. rindieron el doble de su promedio. Una cartera de primas da menos caída, no necesariamente más retorno. Un solo dato faltante puede borrar años de una ventana móvil: auditar los huecos después de construir cada serie, no solo en los datos de entrada.
18. Un modelo propio que lee gráficos aprende algo real (acierto de 51–54 %) en índices y carteras, pero no lo suficiente para ganarle al mercado después de costos y de corregir por comparaciones múltiples. En datos diarios, cada activo debe usar su propio calendario: unir mercados con feriados distintos borró casi la mitad de los ejemplos.
19. La mejor variante de un diseño casi siempre rinde menos fuera de muestra: GBM_h5 bajó de 7,6 % a 1,5 % anual. Desde LAB-12, todo pre-registro se hace con `herramientas/etiquetar.py`, que bloquea la etiqueta si C7 objeta y la adenda no responde.
20. Un porcentaje de acierto no significa nada sin controles. En las posiciones que tomaron LAB-11 y LAB-12, el modelo acertó lo mismo que "siempre sube", y sus probabilidades no fueron mejores que la frecuencia histórica de cada activo ([diagnóstico](../investigacion/Diagnostico_decisiones.md), guía de Codex del PR #39). El "aprendió algo real" que se le dijo a Rivera queda corregido: lo que aprendió fue la deriva alcista.
23. Dos modelos de riesgo independientes (el simulador de escenarios y la logística progresiva de Codex, PR #49) superan a la frecuencia histórica al anticipar una caída de más de 5 % en 1970–2024 (Brier 0,0857 y 0,0868 frente a 0,0905), en los tres subperiodos. El simulador queda como principal y la logística como segunda opinión ([revisión](Revision_PR49.md)).
24. El pronóstico diario a 5 sesiones (rango escalado por el VIX) acierta ≈ 90 % en calma, normalidad y tensión en 2010–2024, mientras un rango fijo baja a 84 % en tensión; y su P(caída > 3 %) gana a la frecuencia fija en SPY, QQQ, IWM y DIA ([validación](contexto/pronostico_validacion.md)). Desde el 2026-12-09 corre en vivo con diario de aciertos que corrige su escala con los errores.
25. Un freno que aprende de sus peores errores (reduce el tamaño si las caídas bajo el p05 pasan más del 5 % prometido) se activa en los años malos 2018, 2020 y 2022 y deja las semanas malas en 3–5 % en vez de 6–9 %, casi sin costo en los años normales. Las reglas se fijaron antes de evaluarlo ([freno por colas](contexto/freno_colas.md)).
26. Combinar modelos de riesgo que leen la misma información no mejora nada: el simulador y la logística (correlación 0,92) promediados son peores que el simulador solo (LAB-21). Una mejora de riesgo necesita una fuente de información distinta, no otro modelo sobre la volatilidad.
27. El crédito corporativo (nivel o cambio del diferencial Baa−Aaa) no añade información de riesgo a la volatilidad del mes (LAB-22). Curva, crédito, VIX y su estructura ya se reflejan en la volatilidad. Las mejoras de riesgo deben venir de la evidencia en vivo o de otro horizonte, no de otra serie mensual.
28. Pruebas de estrés (pronóstico calibrado solo antes de cada crisis): el agente con tamaño por riesgo pierde como máximo −12 a −14 % en 2008, 2020 y 2022, frente a −46 %, −34 % y −25 % de mantener SPY. Su punto débil es el primer golpe de un crash rápido (peor semana −6 a −7 %), porque decide al cierre y ejecuta al día siguiente ([estrés](contexto/estres.md)).
29. Ejecutar a la apertura en vez del cierre siguiente amortigua un poco las peores semanas (LAB-23, efecto pequeño), pero no resuelve el primer golpe de un crash: ese daño llega sin aviso previo y ninguna regla de ejecución lo evita.
30. En acciones individuales el rango falla casi 1 de cada 4 veces cuando hay reporte de resultados (73 % de acierto a 1 día). Ensancharlo no mejora el puntaje global de forma significativa porque esos días son pocos: la respuesta práctica es avisar y reducir la exposición alrededor del reporte, no rehacer el modelo.
31. Medir mejor el riesgo con datos que ya teníamos sí ayuda: la volatilidad realizada de 15 minutos gana poco pero en casi todos los activos (LAB-25). Las mejoras que sobreviven son de medición del riesgo, no de dirección.
32. El impulso intradía publicado (primera media hora → última) no sobrevive en 2022–2024 ni antes de costos. Una señal de dirección conocida y publicada tiende a desaparecer; la ventaja a corto plazo, si existe, no estará en reglas de manual.
33. Ni el evento con información nueva (reporte de resultados) da una señal de entrada fiable en empresas grandes: la deriva va en la dirección esperada pero es pequeña y no significativa. Elegir a posteriori el lado que funcionó (ventas tras caídas) sería sobreajuste.
34. Con la RV de 15 minutos, la escala de riesgo está cerca de su techo: el HAR no mejora a la media exponencial (LAB-29). Las pruebas de dirección a 1 día con 3 años de prueba no tienen potencia para efectos de unos pocos pb (el revisor bloqueó «mantener solo de noche»); la dirección corta solo se podrá juzgar acumulando datos en vivo.
35. Combinar información distinta gana donde refinar la misma no gana: el VIX (hacia adelante, del mercado) más la realizada (hacia atrás, del propio activo) mejora 1,7 % (LAB-30), mientras que el HAR sobre la misma realizada empató (LAB-29).
36. Lo que sirve en un mercado no se traslada solo: la realizada de 15 minutos mejora acciones (LAB-25) pero empeora la cripto de Alpaca (LAB-31), quizá por el ruido de una sola plaza poco líquida. Cada adopción se prueba por mercado.
37. Las reglas de adopción se cumplen aunque falle por una milésima (LAB-32): cambiarlas tras ver el dato sería sobreajuste. El hallazgo útil es otro: el rango a 5 sesiones de los ETF cubre menos de lo prometido (86,7 %) en 2022–2024, con o sin mezcla.
38. La falta de cobertura a 5 sesiones en 2022–2024 no se corrige recalibrando la forma (LAB-33 empata): lo que falló fue la escala en algunas semanas, no los cuantiles.
39. Buscar a fuerza bruta entre miles de reglas intradía no crea ventaja (LAB-34): la mejor de 9.254 no supera a la suerte, y lo único que se repite entre periodos es qué pierde (operar seguido, vender en mercados alcistas). Una correlación positiva entre periodos puede venir solo de los perdedores: hay que mirar los deciles altos.
40. Antes de atacar un problema, medirlo con el sistema tal como corre en vivo (LAB-35): la falta de cobertura a 5 sesiones ya la corregía la escala aprendida, que LAB-32 y LAB-33 no incluían.
41. Una mejora medida contra el sistema sin sus correcciones en vivo puede desaparecer al compararla con el sistema real (LAB-36: de −1,9 % a −0,4 %). El rango diario ya cubre 89–90 %; ahí queda poco por ganar con esta información.
42. Desde el 2026-12-10 la rutina manda órdenes de práctica a la cuenta **paper** de Alpaca (autorizado por Rivera: «si, tienes mi permiso compleamnte», «hazlo de muchisimas maneras»). Lo hace `herramientas/cuenta_paper.py` con 10 libros virtuales de 9.000 USD, contrastados contra solo SPY y contra uno al azar. Solo opera en paper: se niega si la clave no empieza con PK. Para detenerlo, crear `salidas/PARAR_PAPER`. Nada de esto está validado.
43. Corto plazo en la cuenta paper (2026-12-10, pedido por Rivera: «integra algo para corto plazo, osea ns horas dias»):
44. La cuenta paper puede correr en la nube (`.github/workflows/paper.yml`; Rivera: «automatiza esta baina osea por si se apaga que siga chambeando»).
    - **Cuándo:** cada 30 minutos en horario de mercado (horas) y a las 21:30 UTC (diaria).
    - **Activación:** cuando Rivera guarda los secretos ALPACA_API_KEY y ALPACA_SECRET_KEY de paper.
    - **Estado:** vive en la rama `estado-paper`.
    - **Traspaso:** desde que esa rama existe, la laptop no manda órdenes (`cuenta_paper.nube_activa`).
    - **Activa desde el 10-dic-2026 17:15 Lima.** La rama `estado-paper` se creó con el estado de la laptop (libros, órdenes y 2 posiciones de horas que quedaron abiertas porque la laptop se detuvo a las 13:02 NY). Prueba manual intradía y rutina diaria corridas en la nube con éxito: las claves paper funcionan y se mandaron órdenes reales a la cuenta paper (cierre de esas 2 posiciones, en cola para la apertura, y el rebalanceo del día 2).
    - **Cierre al cierre (10-dic).** En la nube la última corrida con mercado abierto es a las 15:35 de Nueva York (invierno) y el cron puede llegar tarde, así que `dia_completo` y `ultima_hora` habrían quedado abiertas de noche. Ahora toda posición de horas que vence a partir de las 15:40, o que sigue abierta desde las 15:00, sale con una orden al cierre (MOC, Alpaca la acepta hasta las 15:50). Por eso las órdenes de horas usan acciones enteras (Alpaca no acepta fracciones al cierre). `dia_completo` sale a las 16:00 en vez de las 15:45.
    - **El cerebro también aprende en la nube (10-dic).** Antes, la corrida diaria en la nube operaba sin el pronóstico (vive en `salidas/pronosticos.jsonl` de la laptop): el libro `agente` quedaba en efectivo y el diario de aciertos no se calificaba. Ahora la corrida diaria ejecuta `pronostico_diario` antes de `cuenta_paper` y guarda el diario en `estado-paper`. La calibración (datos locales de Stooq y FRED hasta 2024) se guarda como distribución ordenada y sin fechas en `salidas/calibracion_pronostico.npz`; los pronósticos salen idénticos (comprobado: diferencia 0 en los 24 del diario).
    - **Pronóstico a dos horas reparado y en la nube (10-dic).** `intradia_vivo` fallaba en cada rutina desde el 9-dic (`TypeError: Object of type bool is not JSON serializable`: booleanos de numpy en el diario), así que el diario de aciertos a 2 horas estaba vacío. Arreglado (tipos de Python y prueba que serializa). Como cada corrida pronostica y califica toda la historia desde el 9-dic, no se perdió nada. La corrida diaria en la nube ahora también ejecuta `intradia_vivo` y `cuenta_simulada`. La rutina de la laptop copia primero el estado de la nube (`rutina.traer_nube`), para que el panel y el informe local muestren lo mismo.
    - **Choque entre libros (10-dic).** La corrida diaria cancelaba todas las órdenes «probable-» pendientes, también las ventas de horas en cola (las 2 posiciones que dejó la laptop): la cuenta diaria las absorbió y vendió en su rebalanceo. Ahora la diaria no toca las «probable-h-», y si una salida de horas se cancela, rechaza o vence, se vuelve a mandar el mismo día; si es de otro día queda marcada `salida_estado` y no cuenta en las estadísticas.
    - **Situación (11-dic).** `herramientas/situacion.py` (lógica en `probable/situacion.py`) corre tras cada revisión en la nube y escribe `coordinacion/Situacion.md` en `estado-paper`: primero las posiciones abiertas (horas y libros), luego la vigilancia; cada línea con estado simulado, motivo, acción, invalidación (escenario malo del pronóstico) y próxima revisión en hora de Lima. Bloquea entradas si el pronóstico diario está vencido o si la cuenta paper no cuadra con los libros (pendiente de conciliación). Alertas en `salidas/alertas.jsonl`, solo cuando cambia el estado de un activo.
    - **VIX del mismo día (11-dic).** FRED publica el VIX al día siguiente, así que el pronóstico «a 1 día» salía ya vencido (cubría una sesión que había terminado). `vix_vivo` agrega de Cboe (VIX_History.csv) solo los días que FRED aún no tiene; si Cboe falla, sigue con FRED. La situación usa el ancho del pronóstico a 1 día sobre el último cierre (`lastday_price`), no el cierre viejo del pronóstico.
    - **La nube es la principal.** En la laptop `PROBABLE_rutina` sigue útil (auditoría, panel) y su paso de cuenta paper se salta solo. `PROBABLE_intradia` ya no hace nada; para apagarla: `schtasks /Change /TN PROBABLE_intradia /DISABLE`. Ojo: si se borra la rama `estado-paper`, la laptop vuelve a mandar órdenes; los archivos `salidas/paper_*` de la laptop ya no se actualizan (el estado vigente está en `estado-paper`).
    - **Costo:** unos 600–750 minutos de Actions al mes, dentro de los 2.000 gratis de un repositorio privado. Desde el 11-dic `intradia_vivo` corre también una vez por hora en sesión (+~150 min/mes) para que haya rango de 2 h vigente.
    - **Cierre del día aún sin publicar (auditoría 11-dic).** A las 16:50–17:00 NY Alpaca todavía no tenía la barra diaria SIP del 11-dic (a las 17:32 sí). `cuenta_paper` rebalanceaba igual, con el cierre anterior arrastrado, y marcaba el día como hecho. Ahora espera si falta algún cierre (`incompletos`) y el respaldo de GitHub pasa a las 23:15 UTC. Además: el VIX del día (Cboe) tampoco estaba a las 17:32 NY, así que el pronóstico del 11-dic sale en la corrida siguiente. GLD, TLT y los activos concretos no tienen rango de 2 h hasta juntar 5 sesiones de volatilidad realizada (~17-dic), porque la vigilancia empieza el 9-dic.
    - **Horas:** `herramientas/paper_intradia.py` con 6 estrategias de horas (control `azar_horas`), que abren y cierran el mismo día. Corre con la tarea PROBABLE_intradia a las 9:20 y el informe queda en `coordinacion/Paper_intradia.md`.
    - **1 día:** 3 libros en `cuenta_paper` (`rebote_1d`, `impulso_1d` y el control `azar_1d`).
    - **Capital:** los libros diarios bajaron a 6.000 USD. Las 10 órdenes del primer plan, de 9.000 USD, se cancelaron antes de ejecutarse.
22. Toda decisión del cerebro separa la predicción, la decisión simulada y el resultado económico, con horizonte, cobertura, versión, motivo de abstención y próxima revisión ([evaluación de la guía de Codex](Evaluacion_guia_LAB12.md)).
21. El régimen de mercado (volatilidad, tendencia y curva) y los meses análogos no anticipan la dirección del mes siguiente (1970–2024, R² fuera de muestra negativo), pero sí su riesgo: tras un mes de tensión, la probabilidad de una caída de más de 5 % es de 16,5 %, frente a 2,3 % tras un mes de calma ([contexto](contexto/LEEME.md)). El contexto sirve para dimensionar, no para apostar.

## Revisión cruzada de Codex

8 dic 2026. [Rutina, controles y revisión del cerebro](Revision_automatizacion.md). La revisión de los puntos siguientes está hecha en código y con escenarios sintéticos. Falta contrastar los informes adicionales con los archivos locales de Claude. Se conservan los dictámenes históricos y la reserva final.

Integrado en main el 8 dic 2026, con un arreglo de Claude: el cerebro acepta números de numpy. Claude corrió los diagnósticos con los datos locales y confirman las conclusiones previas. Ver "Respuesta de Claude" en el mismo documento. Pendiente para Codex: el campo `umbral_protocolo` y la cobertura del control intradía.

## Discrepancias originales de Claude

| Tema | Estado | Dónde |
|---|---|---|
| Costo multiplicativo (laboratorio) vs aditivo (comparador) | Menor, sin resolver | [Comparador_revision](Comparador_revision.md) §1 |
| Escenario B del comparador con otra exposición o frecuencia | Importante; propuesta: B aleatorio con la misma frecuencia | [Comparador_revision](Comparador_revision.md) §2, [Impulso_revision](Impulso_revision.md) §3 |
| "Mejor día relativo" mide días evitados por B | Abierto | [Impulso_revision](Impulso_revision.md) §4 |
| `referencia` de LAB-2/3 es neta, no bruta | Abierto; propuesta: renombrar | [Impulso_revision](Impulso_revision.md) §2 |

## Encargos originales para revisión y seguimiento

- **Codex:** responder las observaciones de `Impulso_revision.md` y `Comparador_revision.md`.
- **Codex:** revisar la propuesta de inteligencia central ([Inteligencia_central.md](Inteligencia_central.md)).
- **Codex:** revisar `probable/cerebro.py` (C1 y C2) y el [plan maestro](Plan_maestro.md).
- **Rivera:** la pérdida diaria máxima del agente de riesgo es 2 % (US$20 ficticios) por defecto y se puede ajustar; es una propuesta que puede cambiar.
- **Claude:** registrar cada cambio de mes desde ahora como evidencia nueva de TOM −4/+3 (vigilancia simulada, sin operar ni tocar 2025+).
- **Codex:** cuestionar el [criterio para operar](Criterio_operar.md) y la contaminación declarada de la validación de LAB-9.
- **Codex:** cuestionar [Debilidades.md](Debilidades.md), sobre todo los puntos 4 a 7.
- **Codex:** LAB-2/3 no tenía etiqueta git; en el registro figura como `PR-19`. En adelante, etiquetar antes de mirar.

## Historial de decisiones

- 2026-12-08: Rivera pide que PROBABLE tenga **su propio modelo**, distinto de un modelo de lenguaje, que lea gráficos y decida sube o baja, y autoriza usar su GPU (RTX 4050). Se instala PyTorch con CUDA solo en el entorno uv del proyecto. LAB-11 queda descartado en el diseño.
- 2026-12-08: PR #36 de Codex (automatización y auditoría) integrado en main por pedido de Rivera, con el arreglo de numpy en el cerebro. Los diagnósticos nuevos, corridos con datos reales, confirman las conclusiones de LAB-1 y LAB-2/3.

- 2026-12-08, Codex. Se incorporan auditoría del registro, comprobación temporal de la vigilancia y controles de comparación. El siguiente paso de Claude es revisar la rutina y ejecutar los diagnósticos locales de la [guía](Revision_automatizacion.md).

- 2026-12-08: **Rivera fija la meta: "ganar más" que solo acciones** (no solo caer menos). LAB-10 queda descartada frente a esa meta. Claude decide no registrar la versión apalancada (risk parity): el contraste de LAB-10 ya era la versión escalada a la volatilidad de las acciones, y el financiamiento la empeora. La prueba final sigue sellada.

- 2026-12-08: **Cambio de objetivo aprobado por Rivera** ("prosigue, y si no está mal"). Además de buscar anomalías (ganarle al mercado), el proyecto busca **cobrar primas de riesgo con riesgo controlado**: acciones, plazo, carry de divisas y volatilidad. La vara de comparación es "solo acciones". Todo sigue en simulación, y el dinero real es una decisión aparte. Primer estudio: LAB-10.

- 2026-12-08: LAB-9 (aprendizaje automático) pasa el diseño y falla la validación. Se escribe el criterio para operar en [Criterio_operar.md](Criterio_operar.md).

- 2026-12-08: Rivera pide generalizar (sin nicho fijo de mineras). LAB-8 de tendencia multiactivo: pasa el diseño y falla la validación; familia cerrada. Se agrega un panel visual local (`uv run python -m probable.panel`).

- 2026-12-08: LAB-7 (VIX, VRP, tasas y crédito) cerrado en diseño, sin abrir validación. COT excluido: la CFTC bloquea las descargas automáticas con una verificación anti-robots, que no se salta.

- 2026-12-08: G01 cerrada. LAB-1 y LAB-2/3 cerrados en diseño, sin abrir validación.
- 2026-12-08: fusionados #12–#20 en `main` con aprobación de Rivera.
- 2026-12-08: se crea esta memoria compartida.
- 2026-12-08: LAB-5 con datos de French (autorizados por Rivera). Stooq bloquea las descargas automáticas con una verificación anti-robots, que no se salta.
- 2026-12-08: LAB-4 cerrado en diseño. Se crea el plan maestro y el cerebro C1+C2 (registro con fases obligatorias y motor "sin ventaja por defecto").

- Codex, entrenamiento progresivo del riesgo mensual. El decisor incorpora en su evidencia la probabilidad experimental de una caída del exceso superior al 5 %, los meses aprendidos y el Brier frente a la frecuencia histórica suavizada. Cada etiqueta actualiza los parámetros al mes siguiente. La evaluación empieza tras 24 etiquetas. Reproducción local con `uv run --locked python -m herramientas.entrenar_riesgo`. La opción `--muestra-sp500` usa el índice de precios distribuido con Matplotlib y volatilidad anualizada de doce retornos mensuales. En 2016–2021 hubo 6 caídas en 72 meses, Brier 0,07731 y referencia 0,07665. Es un diagnóstico retrospectivo de diseño. La variante requiere evaluación con el exceso de mercado y datos independientes antes de plantear su promoción.
