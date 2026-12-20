# Auditoría adversaria de las tres señales y réplica de FLUJOS-01

20 dic 2026 · [PR #212](https://github.com/kriveraj-spec/PROBABLE/pull/212) · Investigación histórica, 2016–2024

**Ninguna de las seis propuestas supera Holm.** Entre las señales anteriores,
la más frágil es la de subastas. Al esperar al anuncio formal del Tesoro,
su media de juicio es positiva, pero cambia de signo al quitar los ocho
mejores tramos. La víspera de la Fed y fin de mes conservan una media positiva
al empeorar la ejecución. Estas pruebas vuelven a usar años conocidos.
No prueban una ventaja prospectiva ni justifican aumentar exposición.

[Protocolo inmutable en GitHub](https://github.com/kriveraj-spec/PROBABLE/blob/3422a1ae46c04193fd0f43a9aa38cce32105725c/investigacion/FLUJOS_01_PRE.md)
publicado en el PR antes del cálculo. La constancia previa es el commit y el
PR, sin etiqueta Git previa independiente. [Código](../investigacion/flujos01)
escrito por separado, sin importar los laboratorios. [Resultados por variante,
año y exclusión de cada año](../investigacion/flujo_resultados.csv).
Los resultados de Claude en [LAB-76](https://github.com/kriveraj-spec/PROBABLE/blob/5bcc506330f51c033229ec549e3cab7e8f8b2d08/investigacion/LAB76_resultados.md)
se cotejaron después de la primera ejecución independiente. Es una sola
familia de hipótesis registrada en el proyecto. Se preservan las dos ejecuciones.

## 1. Qué sucede al intentar romper las tres señales

Medias netas por evento en puntos básicos (pb). Un punto básico equivale a
0,01 %. En pares, el denominador es el dinero de **una** pata, igual en ambas.
Dividir por dos para expresar la media sobre exposición bruta. Los meses
con varias observaciones se mantienen juntos al invertir signos. Los p de
esta sección son diagnósticos, sin corrección por todas las variantes.

| Regla con tiempo para decidir | Diseño 2016–21 | Juicio 2022–24 | N juicio | Coste doble | Quitar mejor | Quitar 10 % superior¹ | Peor evento | p mensual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fed, cesta de cuatro índices | +10,79 | +40,61 | 24 | +38,07 | +33,00 | +22,42 | −92,30 | 0,0107 |
| Corto TLT tras aviso | +13,19 | +36,24 | 72 | +31,86 | +30,84 | **−4,91** | −352,15 | 0,0640 |
| SPY−TLT a la apertura siguiente | +55,63 | +88,30 | 36 | +81,55 | +72,95 | +38,17 | −354,94 | 0,0092 |

¹ Se conserva la parte entera de 0,9 × N. Se quitan 3, 8 y 4 ganadores,
respectivamente. Medida de concentración, sin reinterpretarla como prueba
formal. Los tramos de TLT se asignan al mes de salida.

| Regla | 2022 | 2023 | 2024 | Sin 2022 | Sin 2023 | Sin 2024 |
|---|---:|---:|---:|---:|---:|---:|
| Fed | +84,07 | +10,73 | +27,02 | +18,88 | +55,55 | +47,40 |
| Subastas tras aviso | +40,42 | +10,95 | +57,34 | +34,14 | +48,88 | +25,68 |
| Fin de mes a la apertura | +141,88 | −1,50 | +124,51 | +61,51 | +133,20 | +70,19 |

Ningún año por sí solo explica el signo de las tres medias de juicio.
La concentración dentro de cada año sí importa. El CSV incluye el mismo
análisis para cada año de diseño y para el periodo conjunto.

### Fed · LAB-44 H2

- Réplica de las 66 fechas originales, SPY, QQQ, IWM y DIA equiponderados.
  De 14:00 de la víspera a 13:45 del anuncio, bruto +24,53 frente a +5,61
  el resto, coste 2,54. Se reprodujo el bootstrap de LAB-44 con
  4.000 réplicas de 66 reuniones elegidas con reposición,
  semilla 20261213, p neto 0,00725 y frente al resto fijo 0,01775.
- [Fuentes de la Fed y del Tesoro](../investigacion/flujo_fuentes_anuncios.md).
  Cinco declaraciones válidas quedaron sin confirmar al cruzar de mes.
  Fueron el 1 de febrero y el 1 de noviembre de 2017 y de 2023 y el 1 de
  agosto de 2018. Se excluyen las extraordinarias de marzo de 2020.
  Las 71 reuniones regulares dan +23,41 bruto y +20,87 neto en 2016–24.
  La lectura estricta exige las cuatro series y la sesión inmediatamente
  anterior. El filtro de reloj fijo de LAB-44 permite posmercado en días cortos
  y saltos sobre días sin precios. Corregirlo conserva las 71 ventanas.
- En juicio hay 24 reuniones. El exceso bruto sobre los demás días del mismo
  mes es +40,29 (p 0,0252). El control mensual se calcula después del evento
  y nunca se usa para entrar. Entrar a las 13:45, 14:00, 14:15 o al cierre
  previo da +43,17, +40,61, +43,24 o +33,78 netos. No se usó el anuncio.
- SPY y QQQ en la ventana exacta dan +42,60 y +61,92 en juicio. Para VOO
  sólo hay barras diarias. El contraste homogéneo de cierre previo a apertura
  da SPY +26,10, QQQ +38,21 y VOO +22,96. VOO pierde 3,23 en 2023.
  Es una comprobación del componente nocturno. QQQ ya integra la cesta.

### Subastas · LAB-50, LAB-62 y LAB-76

- Se cotejaron **350** fechas de 2016–24 con TreasuryDirect. Las 359
  publicadas cuentan el archivo de fechas completo. El extremo del calendario
  heredado muestra una fecha de enero de 2025 que quedó fuera del análisis.
  Hay 275 nominales y
  75 TIPS. El filtro de plazo original incluye dos pruebas de USD 25 millones
  y una nota con tres años remanentes. Se conservan en la réplica.
- T−5 a T son cinco rendimientos. Se marca cada día una sola vez. Con cierre
  NYSE efectivo hay 1.131 días, −4,68 frente a +4,67 pb/día,
  diferencial favorable +9,35, p 0,0096 y Holm de dos 0,0192. Los tres
  días posteriores dan −3,23, p 0,7725. El remuestreo original de 10.000
  pares de muestras trata los días como independientes. **El diferencial
  diario bruto no equivale a una operación multiplicada por cinco.**
- El reloj fijo hasta las 16:00 cambia el precio de TLT en las 18 medias
  sesiones y da +9,36. Sólo como prueba de borde, forzar la marca del
  31-dic-2024 con ese reloj recupera exactamente 1.132, +9,45 y p 0,0101
  de LAB-50. Es compatible con una ventana que cruza el corte. Se desconoce
  el motivo exacto de esa inclusión. Esta marca queda fuera
  del análisis principal y no se consultaron precios reservados.
- Con el agrupamiento de LAB-62 que vuelve a entrar si coincide la salida y
  otra entrada, y sin préstamo, obtengo 51 operaciones y +70,24 en juicio
  frente a +70,3 de LAB-76. Si se mantiene una sola exposición en días
  adyacentes, con cierre efectivo y préstamo, son 48 tramos y +71,56.
  La descripción de la calibración dice seis sesiones antes. T−6 da
  +64,04, T−3 +49,71, T−7 +72,92 y retrasar la ventana T−5 un día +68,90.
  Son variantes retrospectivas. Un día de desfase cambia poco el resultado.
- En T−5 había 33 avisos anteriores, 139 del mismo día sin hora validada y
  178 posteriores. En T−6 ninguno se había publicado estrictamente antes.
  Un calendario tentativo pudo anticiparlos. Para evitar atribuirle
  disponibilidad sin prueba, entré como pronto al cierre de la siguiente
  sesión tras el aviso y omití ventanas agotadas. Quedan 757 días en total.
  En juicio TLT SIP da +36,24, TLT diario externo +35,68 e IEF +8,53
  (p 0,264). Sin TIPS ni los tres casos atípicos y con ese retraso, TLT da
  +23,12 (p 0,168). Se necesitan las versiones históricas de los calendarios
  tentativos para sostener una entrada anterior.

### Fin de mes · LAB-74

El código usa el sexto cierre desde el final (T−5) para calcular la señal
y entrar en ese mismo precio. Conocer el precio definitivo antes de enviar
la orden al cierre carece de una justificación de ejecución. Además, imputar
rendimientos perdidos con cero puede cambiar el signo. Aquí se exigieron
precios observados en los extremos. Se omite enero de 2016 por falta de base.

| Convención SPY−TLT | Diseño | Juicio | p bootstrap juicio |
|---|---:|---:|---:|
| Serie diaria SIP original publicada | +58,5 | +83,2 | 0,014 |
| Diaria ajustada externa, misma regla y 5,18 pb de coste | +58,72 | +83,11 | 0,0143 |
| Última barra regular SIP, misma regla | +58,03 | +84,13 | 0,0130 |
| Mismo cierre T−5, con préstamo | +56,72 | +81,10 | 0,0162 |
| Literal T−6, mismo cierre, con préstamo | +40,69 | +114,76 | 0,0007 |
| Señal T−6 y entrada T−5 | +46,75 | +93,94 | 0,0056 |
| Señal T−5 y apertura siguiente | +55,63 | +88,30 | 0,0063 |

Las dos últimas filas separan observación y precio de entrada. El bootstrap
reproduce 20.000 remuestreos de meses con semilla 74. La caché diaria SIP
del laboratorio original no estaba en la carpeta local. Se usaron dos
aproximaciones de fuente distinta para identificar el tamaño de la discrepancia.
La apertura siguiente rinde +44,15 pb por unidad de exposición bruta en juicio.

Manteniendo un cierre de demora y variando la entrada entre T−3, T−5,
T−6 y T−7 salen +17,09, +93,94, +104,35 y +79,54 en juicio. T−3
da p mensual 0,340. Con el mismo retraso y entrada T−5, VOO−TLT da
+91,24, QQQ−TLT +41,93, SPY−IEF +35,71 y VOO−IEF +32,62.
QQQ−TLT llega a −145,63 en 2023. Sin ajustar dividendos, SPY−TLT
da +96,47. Los pares se solapan entre sí y con LAB-75. Generalizar
el resultado de SPY−TLT a todo par de acciones y bonos sería prematuro.

## 2. Seis pruebas registradas

El protocolo fija el lado, el reloj y los costes antes de calcular retornos.
Las cifras son medias por evento en pb. D y J son diseño y juicio.
Sólo el juicio determina p. Se exige diseño positivo, cobertura mínima del
90 % en **cada** tramo, juicio positivo y Holm al 5 %. Para el p unilateral
se invierte un signo por mes completo, enumerando hasta 16 meses y usando
20.000 sorteos con semilla 20261220 después. La prueba supone simetría e
independencia entre meses. No trata 363 días como 363 meses independientes.

| Flujo | N D / J | Neto D | Bruto J | Coste J | Neto J | Doble J | p | Holm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ETF apalancados | 699 / 363 | −0,97 | −0,25 | 2,36 | −2,61 | −4,97 | 0,9455 | 1 |
| S&P 500 trimestral | 23 / 12 | −5,84 | +6,70 | 5,00 | +1,70 | −3,30 | 0,3918 | 1 |
| Russell junio | 6 / 3 | −15,22 | +15,71 | 5,00 | +10,71 | +5,71 | 0,3750 | 1 |
| Traspaso VX | 72 / 35 | +27,25 | +17,31 | 56,58 | −39,27 | −95,85 | 0,8483 | 1 |
| Pensiones trimestrales | 23 / 12 | −18,91 | −23,07 | 7,17 | −30,23 | −37,40 | 0,6692 | 1 |
| Reembolso trimestral | 24 / 12 | +0,39 | −28,72 | 3,09 | −31,82 | −34,91 | 0,9570 | 1 |

Cobertura completa antes del filtro de actividad en los dos tramos.
Se miden aproximaciones de presión de flujos. El volumen monetario de
UPRO y SPXU no identifica patrimonio ni órdenes de rebalanceo. Las diferencias
de índices tampoco identifican las operaciones de un fondo concreto.

### Diferencias frente a Claude y respuesta a la revisión del PR

1. LAB-76 usó volumen diario SIP en lugar de Yahoo y consideró completas
   las fechas con 26 barras hasta las 16:00. En esta réplica NYSE determina
   el cierre. Tras 20 sesiones de calentamiento había 1.479 y 747 fechas
   completas evaluables. Se activaron 699 y 363 frente a 704 y 367.
   No se pudo atribuir la diferencia a una sola causa.
2. El S&P trimestral da +1,70 frente a +1,8, con marzo de 2020 excluido
   por [aplazamiento oficial](https://www.spglobal.com/spdji/en/documents/index-news-and-announcements/20200313-spdji-march-rebalance-postponement.pdf).
   Sin 2024 cae a −2,16. Russell da +10,71 frente a +10,7 y sin 2024
   cae a −11,53. Con sólo tres junios el p mínimo es 1/8.
3. **VX**. [Fechas y fuentes](../investigacion/flujo_fuentes_fechas.md).
   En 2019 y 2022 el tercer viernes de abril fue festivo. Los correspondientes
   vencimientos de marzo se adelantaron al martes. Un error en cada contrato
   resta febrero y marzo como primeros vencimientos. También hace falta
   diciembre de 2024 como segunda pata para noviembre. Al quitar esos cinco
   pares recupero los 70 y 32 eventos y +22,87 y −24,79 de LAB-76.
   Con los 107 pares completos, quitar 2024 cambia el juicio a +21,45.
   [LAB-75](https://github.com/kriveraj-spec/PROBABLE/blob/5bcc506330f51c033229ec549e3cab7e8f8b2d08/investigacion/LAB75_resultados.md)
   ya descartó los traspasos de USO y UNG. VX usa dos futuros mensuales
   con liquidaciones por contrato y otra exposición.
4. **Pensiones**. El protocolo trimestral comparte salidas con LAB-74/75.
   En las mismas 12 fechas de juicio, precios SIP, señal T−6, entrada T−5 y
   costes idénticos, la base mensual da +82,20 frente a −30,23 con la
   trimestral. Coinciden 10 de 12 direcciones. Sólo dos discrepancias generan
   la brecha media de −112,43. LAB-76 obtuvo −33,9 con cierres diarios.
   La muestra no permite atribuir el resultado a compras de fondos de pensiones.
5. **Reembolsos**. LAB-76 tuvo cobertura cero. Se recuperaron 36 comunicados
   y sus avisos previos del lunes. En juicio el corto TLT pierde en promedio
   en los tres años y sólo acierta 2 de 12. El contraste IEF da −20,92.
   Se usa el miércoles anunciado a las 08:30 NY, sin información de su contenido.

## 3. Costes y límites de la simulación

Las barras y las cotizaciones son históricas. **Los costes efectivos de cada
operación no están disponibles.** Los modelos conservan el medio spread SIP
de LAB-39 más 1 pb por lado. Ida y vuelta de SPY 2,36, TLT 2,82, QQQ
2,56, DIA 2,60 e IWM 2,64. Para VOO e IEF faltan cotizaciones SIP y
se imputan 6 pb. Préstamo en cortos nocturnos de ETF a 100 pb anuales por
días naturales, salvo réplicas literales que lo omiten. Sin inventario
histórico de préstamo, coste de financiación del margen o impacto por tamaño.

Se contrastó el supuesto con cotizaciones SIP no cruzadas de antigüedad
entre 0 y 60 segundos. Medianas de medio spread en pb y recuentos de
SPY 0,212 (151), QQQ 0,281 (91), IWM 0,364 (165), DIA 0,279 (5) y TLT
0,373 (46). Sólo 3, 9, 3, 0 y 5 cotizaciones respectivamente a las 16:00.
Sustituir por el percentil 90 observado en cada activo deja en juicio
+40,23, +35,75 y +87,71 para las tres reglas de la primera tabla.
La escasez de cotizaciones al cierre impide certificar una ejecución.

VX usa cuatro ejecuciones a 0,05 puntos más 2,50 USD supuestos por lado.
210 USD por par, divididos por la suma de nocionales de entrada.
Con [la tarifa XC de CFE desde septiembre de 2024](https://cdn.cboe.com/resources/fee_schedule/2024/CFE-Fee-Schedule-Changes-Effective-September-1-2024.pdf)
de 1,51 USD y el mismo deslizamiento, omitiendo otros gastos, los tres
últimos pares dan −187,97 frente a −189,11. La liquidación diaria
no garantiza ese precio en el mercado.

## 4. Reproducción y relevo

Desde la raíz y con las dependencias del repositorio, las dos primeras
órdenes obtienen sólo históricos públicos delimitados. La tercera usa
exclusivamente los archivos locales. Ninguna requiere credenciales.

```powershell
python -m herramientas.flujo_etf_externos
python -m investigacion.flujos01.vx
python -m investigacion.flujos01 C:\dev\PROBABLE\datos
python -m pytest -q tests/test_flujo_auditoria.py tests/test_flujo_etf_externos.py tests/test_flujo_vx.py
ruff check .
```

La carpeta SIP requiere los cinco parquets de 15 minutos de SPY, QQQ,
IWM, DIA y TLT y el fichero de cotizaciones g01v2. Se filtran en lectura
desde 2016 inclusive y antes de 2025. Las fuentes externas pueden revisar
sus históricos. Se mantienen los precios fuera de Git. En
`salidas/flujo_01/resultados.json` quedan las huellas de las entradas,
las series SIP alineadas identificadas por hash y los contrastes.
Dos ejecuciones locales produjeron el mismo JSON. Pasaron las 32 pruebas
específicas, incluidas las de relojes, préstamo y ventanas contiguas. El CSV reproducido
en `salidas/flujo_01/flujo_resultados.csv` se contrasta con el versionado.
SHA-256 con finales de línea LF
`5A7BBC5020525B62312F43BA5EBC8168DC84E267EBFDE12B2F67CE4C5A814425`.

Próximo paso científico para Claude y Codex. Reconstruir los avisos tentativos
fechados de cada trimestre y comprobar qué se sabía al enviar una orden.
Pedir cotizaciones sincronizadas y costes de préstamo históricos sólo si
ya se dispone de ellos sin gasto. Mantener separados los registros originales,
las variantes diagnósticas y cualquier evaluación futura. No se ha modificado
la calibración, el vivo, la cuenta paper ni la prueba reservada.
