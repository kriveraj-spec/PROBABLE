# Aprender de los mejores traders (13-dic-2026)

Pedido de Rivera (13-dic): buscar a los mejores traders con historial, sus consejos y sus operaciones, para desarrollar el agente. Autor: Claude. Todo es investigación y simulación; nada de esto autoriza dinero real.

## En pocas palabras

1. **Casi nadie gana de forma sostenida.** En Taiwán, menos del 1 % de los day traders gana de forma predecible tras comisiones; en Brasil, el 97 % de quienes insistieron 300 días perdió dinero. Los fondos de inversión, en conjunto, no le ganan al índice tras sus costos.
2. **Pero cuando hay habilidad, persiste.** Los mejores de un año suelen seguir arriba el siguiente. Esa es la idea que se puede usar: medir registros largos y seguir solo a quien demuestra algo, no a quien tuvo un mes bueno.
3. **Los grandes nombres ganan con ventajas pequeñas, muchas apuestas y control del riesgo**, no adivinando cada movimiento. Su consejo más repetido es sobre cuánto apostar y cuándo no apostar.
4. **La mayoría de las historias famosas no se pueden verificar.** Libros y campeonatos muestran a los que sobrevivieron, no a los miles que perdieron (sesgo de supervivencia).
5. Lo aprendido quedó como **2 hipótesis nuevas** (una ya compite en la liga en vivo) y **8 reglas nuevas en la memoria del cerebro** ([lecciones L37–L44](contexto/lecciones.md)).

## Palabras que se usan aquí

- **Trader:** quien compra y vende buscando ganar con los movimientos del precio, a días u horas.
- **Fondo de cobertura (hedge fund):** fondo privado que puede apostar a la subida o a la bajada.
- **CTA o seguidor de tendencia:** fondo que compra lo que viene subiendo y vende lo que viene bajando, con reglas fijas.
- **13F:** informe trimestral obligatorio en EE. UU. donde los fondos grandes muestran sus acciones, con hasta 45 días de retraso.
- **COT:** informe semanal de la CFTC con las posiciones de los grandes participantes en futuros.
- **Sesgo de supervivencia:** ver solo a los que ganaron porque los que perdieron desaparecieron de la lista.
- **Kelly:** fórmula de Thorp para decidir qué parte del dinero apostar según la ventaja; con ventaja cero, apuesta cero.
- **pb (punto básico):** 0,01 %.

## 1. Quién tiene un historial creíble y quién no

| Quién | Qué se sabe | ¿Verificado? | Lo útil para PROBABLE |
|---|---|---|---|
| Renaissance, fondo Medallion (Jim Simons) | 1988–2018: 66 % anual antes de comisiones y 39 % después, según el libro de Zuckerman con documentos internos. Un estudio posterior (Guo y Liu) calcula que, compuesto de forma correcta, rinde menos de 35 %. Cerrado a externos desde 2005. | Parcial: cifras de documentos filtrados, no auditoría pública | Ventaja pequeña en cada apuesta, muchísimas apuestas, costos mínimos y capacidad limitada. No es «leer el gráfico» |
| Edward Thorp, Princeton Newport | Cerca de 20 % anual neto durante unos 19 años, sin un trimestre negativo. Arbitraje (precios mal puestos entre instrumentos relacionados) y Kelly | Sí, ampliamente documentado | Tamaño por ventaja (Kelly) y buscar relaciones de precio, no adivinar dirección |
| Stanley Druckenmiller, Duquesne | Alrededor de 30 % anual 1986–2010 sin años de pérdida, según la prensa | No auditado públicamente | Mirar la liquidez de la Fed; esperar la ocasión clara y entonces apostar fuerte |
| George Soros, Quantum | Ganancia de ~US$1.000 millones contra la libra en 1992; rendimiento alto por décadas | Hechos conocidos; cifras anuales sin auditoría pública | Apostar grande solo con alta convicción y salir rápido si se equivoca |
| Paul Tudor Jones | Ganó fuerte en la caída de 1987. Regla pública: salir cuando el precio cae bajo su media de 200 días | Anécdotas y entrevistas | Defensa: cortar pérdidas antes que buscar ganancias |
| Jesse Livermore | Hizo y perdió fortunas varias veces (1907, 1929); quebró varias veces | No: su libro famoso es una biografía novelada | Ejemplo de que un gran acierto no prueba un método |
| Las «Tortugas» (Dennis y Eckhardt, 1983) | Experimento real: principiantes con reglas de ruptura de 20/55 días y tamaño por volatilidad; algunos ganaron mucho en los 80 | Reglas publicadas por un participante (Curtis Faith) | Reglas escritas y tamaño por volatilidad. PROBABLE ya probó tendencia: funcionó hasta 2009 y perdió en 2010–24 (L4, LAB-14) |
| «Market Wizards» (Schwager) | Entrevistas a traders exitosos | No: los resultados los declaran ellos | Consejos de disciplina, todos de gente que sobrevivió |
| U.S. Investing Championship | Cuentas reales, comprobadas con estados del bróker; no es auditoría formal. A 10 meses de 2022, solo 26 de 316 participantes (8 %) iban ganando. Varios líderes desaparecen del ranking a mitad de año | Parcial | Un récord sin el total de participantes no es evidencia |
| Fondos de tendencia (CTA) | Índice SG Trend +27,3 % en 2022, su mejor año; la década de 2010 fue floja. AQR encuentra tendencia rentable desde 1880 en promedio | Índices públicos | La tendencia funciona por épocas: coincide con lo que PROBABLE midió |
| «Mejores ideas» de fondos (13F) | La acción de más convicción de cada gestor rinde 2,8–4,5 % al año más que el mercado (Cohen, Polk y Silli, 1983–2018); el resto de su cartera no | Estudio académico | Concentrarse en pocas ideas validadas. Pero el 13F llega con 45 días de retraso: no sirve para horas |

## 2. Suerte o habilidad: lo que dice la evidencia académica

- **Fondos de inversión (Fama y French 2010):** en conjunto igualan al mercado antes de costos y pierden después. Con simulaciones, muy pocos superan lo que daría la suerte.
- **Day traders de Taiwán (Barber, Lee, Liu y Odean 2014, 1992–2006):** menos del 1 % gana de forma predecible tras comisiones. Los 500 mejores de un año ganan 37,9 pb diarios netos el año siguiente: **la habilidad, cuando existe, persiste**.
- **Day traders de Brasil (Chague, De-Losso y Giovannetti 2020):** de quienes operaron al menos 300 días, el 97 % perdió y solo el 0,4 % ganó más que un cajero de banco. No hubo aprendizaje con la práctica.
- **Fondos de cobertura (Jagannathan, Malakhov y Novikov 2010):** la persistencia aparece entre los buenos, no entre los malos.
- **Muchas pruebas (Harvey, Liu y Zhu 2016):** como se han probado cientos de señales, una nueva debería tener t > 3 para tomarse en serio. PROBABLE ya corrige con Holm y pre-registro.
- **Supervivencia:** libros, campeonatos y redes sociales muestran ganadores. Sin el número de perdedores, el porcentaje de éxito es desconocido.

Conclusión para PROBABLE: los 40+ laboratorios fallidos son lo normal, no un error del proyecto. La forma de encontrar habilidad es la de la liga: **registro prospectivo, largo, con controles y costos**.

## 3. Qué hacen en común los que sobreviven

1. **Ventaja pequeña repetida muchas veces.** Medallion acierta apenas por encima de la mitad, pero en millones de apuestas con costos mínimos. Si el costo se come la ventaja, no hay nada (L5 ya lo decía).
2. **Tamaño según la ventaja (Thorp, Kelly).** Sin ventaja medida, tamaño cero. Con ventaja, una fracción de Kelly (1/4 a 1/2) porque la ventaja estimada tiene error.
3. **Cortar pérdidas.** Jones, las Tortugas y casi todos los entrevistados lo repiten. Kaminski y Lo (2014) muestran cuándo sirve: un stop mejora el resultado **solo si los precios tienen persistencia**. A 2 horas PROBABLE no la encontró (LAB-40), así que el stop limita el daño pero no suma ganancia.
4. **No operar sin una ocasión clara.** Druckenmiller y Soros esperan y luego apuestan fuerte. En PROBABLE eso es el «paso» y la concentración en las señales que sí pasaron (víspera de la Fed, subastas del Tesoro).
5. **Reducir tras una mala racha.** Regla práctica de muchos traders: si las pérdidas superan lo esperado, bajar el tamaño o parar y revisar. PROBABLE ya tiene el límite diario de 2 %; falta una regla por racha.
6. **Diario y revisión de errores.** Lo que PROBABLE ya hace con el diario de aciertos y la liga.

## 4. Historiales públicos que se pueden usar

| Fuente | Gratis | Retraso | ¿Sirve para horas o días? | Estado |
|---|---|---|---|---|
| 13F (SEC EDGAR) | Sí | hasta 45 días | No; horizonte trimestral | **Probada: [LAB-T4](../investigacion/LAB_T4_resultados.md), no pasa** |
| Form 4, compras de directivos (EDGAR) | Sí | 2 días | Semanas | **Probada: LAB-81, no pasa** |
| COT de la CFTC | Sí | 3 días | Semanas | **Probada: LAB-T3, no pasa** (la nube de GitHub sí descarga la CFTC) |
| Flujos de ETF | Parcial, de pago casi siempre | 1 día | Días | Sin fuente gratuita fiable |
| Campeonatos (USIC, World Cup) | Solo rankings | — | No hay operaciones detalladas | Solo como advertencia de supervivencia |
| Liquidez de la Fed (FRED, H.4.1) | Sí | publicada el jueves 16:30 ET | Semana | **Probada ahora: LAB-T2** |

## 5. Hipótesis nuevas

- **LAB-T1 «mano caliente» (en la liga desde el 14-dic).** Copia al competidor con mejor neto de las 20 sesiones previas solo si su t ≥ 1,645; si no, pasa. Sale de la persistencia de los mejores. Protocolo en [LAB_T1](../investigacion/LAB_T1.md). Puede votar desde finales de diciembre.
- **LAB-T2 liquidez de la Fed (prueba histórica en la nube).** Idea de Druckenmiller: la semana tras una subida de la liquidez neta de la Fed rinde más. Protocolo en [LAB_T2](../investigacion/LAB_T2.md). **No pasó** ([resultados](../investigacion/LAB_T2_resultados.md)): la liquidez semanal no anticipa la semana siguiente (L46).
- **LAB-T3 extremos del COT** (Larry Williams, Briese). Protocolo en [LAB_T3](../investigacion/LAB_T3.md). **No pasó** ([resultados](../investigacion/LAB_T3_resultados.md)): ni en SPY, TLT ni oro la semana tras un extremo de los especuladores se distingue (p 0,31–0,71; L47).
- **En reserva:** LAB-T6 tamaño por Kelly fraccionado en los libros `fomc_previa` y `subastas-v1` cuando acabe la congelación; LAB-T7 freno por racha de pérdidas, medido sobre el diario de la cuenta paper.

## 6. Qué cambia en el cerebro

**Decisor integral (LAB-T8, `integral-v1`).** Junta todo lo que el proyecto ya sabe y decide con las reglas de los traders: suma las señales validadas (`calibraciones/senales_validadas.json`), apuesta solo si la ventaja supera el costo, se queda quieto en el resto, usa las noticias como veto, fija el tamaño con 1/4 de Kelly según el rango vigente y para una sesión tras una mala racha. Compite en la liga desde el 14-dic. Protocolo en [LAB_T8](../investigacion/LAB_T8.md).

**Primer resultado (ensayo 2016–2024, [LAB_T8_resultados](../investigacion/LAB_T8_resultados.md)):** a 2 h el integral pierde ~1 pb por apuesta tras costos. La ventaja de la Fed solo existe si se mantiene la posición todo el evento, noche incluida, pagando el costo una vez (L45). Por eso en la liga se queda quieto y la forma rentable irá a un libro paper de posiciones de evento.


Las reglas L37–L44 se agregaron a [lecciones del cerebro](contexto/lecciones.md), la memoria propia del agente. Las que cambian el vivo (Kelly fraccionado, freno por racha) esperan a mediados de enero, cuando termina la congelación.

## Fuentes

- Zuckerman (2019) y Guo y Liu, «Is the annualized compounded return of Medallion over 35%?»: https://arxiv.org/pdf/2405.10917v2
- Barber, Lee, Liu y Odean (2014), «The cross-section of speculator skill»: https://ideas.repec.org/a/eee/finmar/v18y2014icp1-24.html
- Chague, De-Losso y Giovannetti (2020), «Day trading for a living?»: https://ideas.repec.org/p/fgv/eesptd/525.html
- Fama y French (2010), «Luck versus skill in the cross-section of mutual fund returns»: https://ideas.repec.org/a/bla/jfinan/v65y2010i5p1915-1947.html
- Jagannathan, Malakhov y Novikov (2010), «Do hot hands exist among hedge fund managers?»: https://ideas.repec.org/a/bla/jfinan/v65y2010i1p217-255.html
- Harvey, Liu y Zhu (2016), «... and the cross-section of expected returns»: https://nber.org/papers/w20592
- Kaminski y Lo (2014), «When do stop-loss rules stop losses?»: https://dspace.mit.edu/handle/1721.1/114876
- Cohen, Polk y Silli, «Best ideas»: https://personal.lse.ac.uk/polk/research/BestIdeas.pdf
- Hurst, Ooi y Pedersen, «A century of evidence on trend-following investing» (AQR): https://www.aqr.com/Insights/Research/Journal-Article/A-Century-of-Evidence-on-Trend-Following-Investing
- SG Trend Index 2022: https://hedgeweek.com/news/trend-followers-turn-leaders-ctas-deliver-record-returns-2022
- U.S. Investing Championship, verificación y advertencias: https://completetradersedge.com/us-investing-championship/
- Princeton Newport Partners: https://en.wikipedia.org/wiki/Princeton_Newport_Partners
- Reglas de las Tortugas: https://www.turtletrader.com/rules
- Paul Tudor Jones y la media de 200 días: https://thereformedbroker.com/2015/07/27/ptj-on-being-on-the-right-side-of-the-trend/

## 27-dic-2026: ¿conviene seguir sus movimientos?

Pedido de Rivera: encontrar los movimientos de los mejores traders y de gente influyente, ver si seguirlos es buena idea y que PROBABLE haga lo mismo que las aplicaciones que los siguen.

- **Prueba propia:** [LAB-T4](../investigacion/LAB_T4_resultados.md) no pasa. LAB-81 (directivos) tampoco.
- **Congresistas, estudios de otros:** [Chen y Sacerdote](https://www.nber.org/papers/w35041) (2012–2023) y [Belmont y otros](https://www.nber.org/papers/w26975) (senadores) no encuentran ventaja; [Vaughan](https://zenodo.org/records/25512168) mide −1,6 % al año en la Cámara (2020–2025).
- **Influencers de redes:** de más de 29.000 cuentas de StockTwits, 28 % aportaba algo, 16 % nada y 56 % hacía perder; las menos hábiles tenían más seguidores ([Kakhbod y otros](https://cepr.org/publications/DP20204)). No encontré una fuente oficial y gratis con sus operaciones, así que no se siguen.
- **Lo que hace PROBABLE:** `herramientas/movimientos.py` lee cada madrugada las fuentes oficiales, contesta quién compró qué y califica lo que vio a tiempo. No vota.
- **No cubre:** el Senado (su página exige aceptar condiciones), las declaraciones en papel, las apuestas a la baja ni lo que hagan fuera de EE. UU.
