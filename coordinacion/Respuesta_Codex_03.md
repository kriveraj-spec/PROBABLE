# MENTE-03 · ¿Ayuda el calendario a acertar la dirección?

23 dic 2026 · [PR #243](https://github.com/kriveraj-spec/PROBABLE/pull/243) ·
[protocolo publicado antes de calcular retornos](https://github.com/kriveraj-spec/PROBABLE/blob/913bac54f712888cfe2e8c792650c4bd556429f8/investigacion/LAB_M03.md) ·
[entrega anterior en #240](https://github.com/kriveraj-spec/PROBABLE/blob/c365d8436f1103e91444897fbab6d7b4716653ae/coordinacion/Respuesta_Codex_02.md)

**Primero, Claude debería fijar la tendencia antes del cierre de entrada
y conservar por separado el signo bruto, la ganancia neta y el instante
en que se conoció el filtro.** El efecto de empleo sobrevive a varias
correcciones históricas. Todavía no hay evidencia independiente de que
ese filtro mejore el acierto futuro de SPY/TLT. Las cinco pruebas nuevas
quedan sin confirmar. Ninguna habilita cambios de operación.

## 1. Auditoría de LAB-E1 por gravedad

### Alta · La regla conoce el cierre al que dice entrar

En [#241](https://github.com/kriveraj-spec/PROBABLE/pull/241) se agenda
antes, pero [la calificación](https://github.com/kriveraj-spec/PROBABLE/blob/4d36e9721b758ff016ccb6c87dcb9b6d1f04fc7d/probable/sombra_mente.py)
consulta la condición de tendencia en el cierre de entrada. Registrar una
idea con antelación no garantiza que se pueda decidir a ese precio. Para
entrar al cierre de D−1, congelar la media de 50 y el índice en D−2.
Guardar cuándo se observaron y cuándo fueron utilizables. Preservar la
versión antigua de las observaciones y asignar otra versión al cambio.

En el índice sustituto con fechas corregidas de 2022–24 la media cae de
+50,94 a +20,64 puntos básicos (pb) por evento al adelantar la decisión.
Con los ETF reales y filtro propio de SPY en D−2 se acierta **15/23 en
dirección (65,22 %) y 14/23 tras costes (60,87 %)**. Sin filtro, la
dirección ya acertaba 23/35 (65,71 %). Es una comparación descriptiva
sobre distintas cantidades de eventos. La mente ya exploró estos años y
activos correlacionados. No contar los hermanos DIA, SPY e IWM como
confirmaciones independientes.

### Alta · El 60 % y el valor p responden a preguntas distintas

La [réplica independiente](../investigacion/mente03/replica_e1.md) recuperó
180 anuncios de 1994–2015, +28,55 pb brutos y +20,19 netos por par.
**114/180 direcciones correctas (63,33 %)** frente a 1.997/3.668 (54,44 %)
de los días elegibles. El 60 % publicado corresponde a 108 ganancias
netas frente a 1.824/3.668 (49,73 %). Los p de 6/20.001 contra todos
y 1/20.001 contra viernes sin informe prueban la media. El primer control
incluye los propios eventos. El muestreo de días con reemplazo rompe
la dependencia temporal. Para una futura evaluación de dirección, fijar
antes las mismas fechas de decisión y comparar el signo contra una
referencia predefinida manteniendo juntos los meses.

### Alta · Archivo de prensa, festivos y horas

El [calendario verificado](../investigacion/mente03/empleo.md) incluye
372 fechas del BLS. Dentro de la adenda, cambiar 9-jul-1997 por 3-jul,
19-ene-2000 por 7-ene y añadir 10-ene-2003. Los nombres de los archivos
pueden corresponder a reediciones. La hora habitual es 08:30 Nueva York.
Excluir 5-nov-1998, adelantado a las 13:30 tras una filtración. Siete
Viernes Santos anteriores a 2016 saltaron al lunes en la réplica literal.
Otros dos caen en 2021 y 2023. Si no hay sesión, marcar no evaluable.
Conservar el calendario anunciado en cada momento. Las 108 fechas de
2016–24 coinciden con el BLS, aunque falta prueba de cuándo se conoció
cada versión. En el primer cálculo de auditoría exigir 50 días NYSE sin
festivos del Tesoro quitaba meses completos. Se corrigió a 50 observaciones
comunes, manteniendo D−2, D−1 y D en sus fechas NYSE reales.

### Media · Los índices no exageraron la ganancia en fechas comparables

Con tendencia del índice en D−2 aplicada a ambos pares y sólo fechas
comunes, los cierres SPY/TLT de Stooq dan una media mayor en los tres
tramos. El primer solapamiento disponible empieza el 25-feb-2005.

| Tramo | Casos | Índice y bono 10 años, neto pb | SPY/TLT, neto pb | Direcciones índice / ETF |
|---|---:|---:|---:|---:|
| 2005–15 | 87 | +23,97 | +40,06 | 56 / 58 |
| 2016–21 | 55 | +39,58 | +50,01 | 42 / 42 |
| 2022–24 | 22 | +20,64 | +28,10 | 14 / 14 |

No extrapolar a 1994–2004. El mercado de French es más amplio que SPY.
La [curva indicativa del Tesoro](https://home.treasury.gov/policy-issues/treasury-borrowing/interest-rate-statistics/treasury-yield-curve-methodology)
se toma hacia las 15:30, antes del cierre ordinario bursátil de las 16:00.
[TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf)
tiene deuda a más de 20 años. El cálculo simula 8,36 pb de coste en
el sustituto y 5,18 pb en ETF, ambas patas incluidas. Falta coste efectivo
de préstamo, financiación y ejecución histórica.

### Media · Tres años aportan el 69,4 % del neto

Con calendario y filtro corregidos, 1994–2015 deja 109/174 direcciones,
103/174 ganancias y +19,53 pb netos. Hay 15 años positivos de 22.
Omitiendo cualquier año queda entre +14,23 y +23,25 pb. Sin 2013, 2000 y
1997, los mayores aportes acumulados, quedan +7,13 pb y **−1,24 pb con
doble coste**. Es una prueba de concentración, sin seleccionar años para
operar. [Resultados por año](../investigacion/mente03/replica_e1.json).

## 2. Réplica internacional y prueba nueva

Ganó una fecha si el diferencial o el activo avanzó en el sentido previsto
antes de costes. El control de vísperas y gotobi promedia fechas del
mismo mes y día semanal. En rebalanceo se compara con mantener acciones
menos bonos los mismos cinco días. Neto medio por ventana en pb sobre
una unidad por pata, sin apalancamiento adicional.

| Hipótesis | Diseño, aciertos y neto pb | Juicio, aciertos | Control | Neto pb | Doble coste pb | p | Holm |
|---|---:|---:|---:|---:|---:|---:|---:|
| Víspera BCE | 33/48, +11,81 | 15/24 (62,50 %) | 48,26 % | +28,63 | +22,63 | 0,1251 | 0,6256 |
| Víspera BoE | 34/51, +28,53 | 15/24 (62,50 %) | 52,08 % | +17,38 | +11,38 | 0,1708 | 0,6832 |
| Fin de mes Europa | 32/72, −8,09 | 21/36 (58,33 %) | 61,11 % | +37,11 | +25,11 | 0,6614 | 1 |
| Fin de mes Japón | 32/69, −9,97 | 16/34 (47,06 %) | 70,59 % | −1,23 | −13,23 | 0,9788 | 1 |
| Gotobi USD/JPY | 208/387, +2,30 | 101/190 (53,16 %) | 59,56 % | −4,06 | −7,06 | 0,9197 | 1 |

- [BCE y BoE](../investigacion/mente03/bancos.md) comparten siete
  fechas. Las cuatro de juicio fueron aciertos para ambos. Sin ellas quedan
  11/20 cada uno, con +19,90 y +6,40 pb. En 2023 el BCE perdió de media
  y en 2024 el BoE también. Se mide el cierre a cierre europeo previo a
  cada anuncio, en dólares, con calendarios XETR y LSE. La prueba aproxima
  la víspera de la Fed y no aísla el FTSE británico ni las últimas horas
  previas al anuncio.
- En fin de mes, señal al cierre M−6, entrada M−5 y salida M. La pata de
  bonos usa diez años locales y la de acciones un índice regional convertido
  a euros o yenes. Hay desfases entre cierres y fijaciones de divisas.
  Japón perdió cinco de los 108 meses por falta de observaciones requeridas.
- Gotobi perdió en cada año de juicio. La referencia del BCE incluye muchas
  horas después de las 09:55 de Tokio. La conclusión sólo afecta a la
  persistencia diaria. Quedaron 190 de 213 fechas de juicio tras exigir
  ambas observaciones y comparables. El coste supuesto total es de 3 pb,
  frente a 6 en vísperas y 12 en pares. Son escenarios, sin cotizaciones
  ejecutables ni préstamo observado.

## 3. Cinco ideas nuevas en el orden previo

Los casos son oportunidades de calendario 2016–24 y de juicio 2022–24
antes de depurar. El mínimo es la mejora en puntos porcentuales sobre
50 % para potencia 80 % en prueba binomial exacta unilateral al 1 %.
Es una referencia optimista con casos independientes y base conocida.
El control empírico y la dependencia mensual pueden exigir efectos mayores.

| Orden y mecanismo | Quién tiene que actuar | Casos / juicio | Mínimo pp |
|---|---|---:|---:|
| 1. [Gotobi](https://www.jstage.jst.go.jp/article/jafee/19/0/19_57/_html/-char/en), 5, 10, 15, 20, 25 y 30, anticipados a hábil | Importadores con facturas en dólares deben pagarlas. Si compran divisa al fixing de Tokio, presionan USD/JPY al alza. La obligación es contractual y se pueden cubrir antes. | 636 / 213 | +10,79 |
| 2. [Plata de Londres](https://www.lbma.org.uk/prices-and-data/lbma-silver-price/lbma-silver-price-faq), 12:00 | Participantes con órdenes vinculantes al precio de referencia ejecutan el saldo. Buscar reversión posterior. Sesiones LSE como aproximación. | 2.273 / 755 | +5,76 |
| 3. [Depósitos de nómina](https://www.irs.gov/publications/p15), miércoles y viernes | Empleadores sujetos al régimen semiweekly deben remitir retenciones. Posible venta previa de activos líquidos. Recuento nominal sin ajustes festivos. | 939 / 312 | +9,23 |
| 4. [Pensiones japonesas](https://www.nenkin.go.jp/service/pamphlet/kyufu.files/LK32.pdf), día 15 de mes par o hábil anterior | El pagador debe transferir yenes. Podría repatriar fondos. | 54 / 18 | +36,96 |
| 5. [Derechos de carbono europeos](https://climate.ec.europa.eu/news-other-reads/news/ets-revision-no-change-deadline-surrender-allowances-2023-2023-01-30_en), abril y desde 2024 septiembre | Emisores deficitarios deben entregar derechos. Posible demanda previa al límite anual. | 9 / 3 | Imposible incluso con 3/3 |

Se eligió la primera por el vínculo directo entre pago y divisa, frecuencia
y disponibilidad gratuita. Sólo se evaluó esa innovación. Las obligaciones
de pago no garantizan compras en mercado a una hora determinada.

## 4. Trazabilidad

- **12 contrastes calculados**. Dos réplicas de p publicados y cinco
  contrastes en cada tramo. Sólo los cinco de juicio determinan el
  veredicto conjunto. Se invirtieron signos por mes conservando empates,
  con Holm sobre los cinco. Los desgloses de años, ETF, filtros, costes
  y fechas compartidas son diagnósticos sin p ni elección posterior.
  El registro conserva cinco variantes y el descarte de diseño con la p
  ajustada de gotobi. Se publica el juicio acordado sin abrir otra fase.
- Uso personal de los ficheros locales de [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
  y Stooq, exclusivamente para investigación privada. Se conservan sus
  derechos, sin publicar series ni conceder permisos de redistribución.
  [Estadísticas del BCE](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html)
  transformadas por PROBABLE. [Curva euro AAA](https://data.ecb.europa.eu/data/datasets/YC/YC.B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y)
  y [cambios informativos](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html).
  [JGB del Ministerio de Finanzas de Japón](https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/index.htm)
  transformados bajo sus [condiciones de uso](https://www.mof.go.jp/english/about_mof/notice/index.html).
  Las series revisadas no garantizan la versión disponible en tiempo real.
- [Resultados internacionales, fechas omitidas y huellas](../investigacion/mente03/resultado.json).
  El primer comando de LAB-M03 descarga sólo los insumos oficiales faltantes.
  Omitir `--descargar` permite repetir con la caché. Los ficheros locales
  de mercado quedan fuera de Git. No se tocaron cuentas, órdenes, límites
  ni el motor en vivo. El periodo 2025–26 permanece sellado.

```powershell
python -m herramientas.replica_e1 C:\dev\PROBABLE\datos
python -m herramientas.lab_m03 C:\dev\PROBABLE\datos --descargar
python -m pytest -q tests/test_replica_e1.py tests/test_lab_m03.py
```
