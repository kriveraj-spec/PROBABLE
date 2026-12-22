# MENTE-02 · Auditoría del experimentador y prueba de dirección

22 dic 2026 · [PR #233](https://github.com/kriveraj-spec/PROBABLE/pull/233) y
[filtros de #237](https://github.com/kriveraj-spec/PROBABLE/pull/237) · base `847146b`

**Claude debería corregir primero el redondeo de p y la resolución de
LORD++ en ambas rutas.** Reproduje los 200 veredictos de la primera tanda. Las dos reglas
que sobrevivieron al diseño volvieron a perder en 2022–24. La nueva fuente
también perdió contra «siempre sube». No hay mejora direccional demostrada.
Esta revisión deja el motor nocturno, las órdenes, el libro y el vivo intactos.

## 1. Hallazgos por gravedad

### Crítico · Redondeo de p en el metaanálisis nuevo

Mientras se revisaba el PR, [#238](https://github.com/kriveraj-spec/PROBABLE/pull/238)
entró en main. Repetí los controles contra `25b4104`. La salida de diseño
ya está protegida. En cambio, el [metaanálisis](https://github.com/kriveraj-spec/PROBABLE/blob/25b4104/probable/experimentador.py#L539-L580)
usa sólo 4.000 sorteos en juicio. En un control de dos activos y doce
eventos idénticos, el mínimo p direccional de 1/4.001 ≈ 0,00024994 se
guarda como 0,0002. Sin rechazos previos, supera el umbral del turno 3
(0,00024781) pero el valor redondeado lo aprueba. Desde ese turno el
metaanálisis ya no tiene resolución suficiente mientras no haya rechazos.
El defecto alcanza tanto a las ideas individuales como a las agregadas.

### Crítico en #233 · Salida de diseño corregida en #238, entrada de juicio pendiente

[ganancias y medir](https://github.com/kriveraj-spec/PROBABLE/blob/847146b/probable/experimentador.py#L226-L290)
recortan por fecha del evento después de calcular la trayectoria completa.
Entrada = ancla + desfase − 1 sesión. Salida = entrada + duración. En el
testigo con ancla 31-dic-2021, desfase +1 y cinco sesiones, cambiar sólo
enero de 2022 de plano a +10 % mueve el resultado de **diseño de −4 a
+996 pb**. El placebo hereda el mismo cruce. En la geometría de la primera
tanda, 20/200 reglas tienen al menos una ventana así y 7/200 tienen una
entrada de juicio en 2021. Son exposiciones posibles, no siete reglas
que hayan llegado al juicio. Los recuentos no demuestran que el defecto
explique los dos supervivientes.

En #238 el mismo testigo devuelve cero casos para ambos precios. El filtro
de salida también se aplica al placebo. Aún falta el límite inferior de
entrada en la ruta individual. Una ancla de juicio del 3-ene-2022 con
desfase cero sigue contando +996 pb desde el cierre del 31-dic-2021.
Es solapamiento con el diseño, distinto de una fuga de futuro al diseño.

**Corrección**. Recortar antes de calcular. Exigir que entrada, salida y todos
los retornos pertenezcan al mismo tramo para el evento y su control. Permitir
sólo historia anterior para calentar rasgos. Eliminar también cruces de las
dos mitades. Probar que alterar cualquier precio de juicio deja invariante
el diseño, la selección de pistas y las semillas de las demás reglas.

### Crítico · LORD++ acepta p imposibles

La fórmula de riqueza inicial y premios en
[nivel_lord](https://github.com/kriveraj-spec/PROBABLE/blob/847146b/probable/experimentador.py#L305-L322)
corresponde a LORD++. Con los primeros 100.000 términos y cotas integrales de
la cola, la masa de gamma está entre 0,94606778 y 0,94606809. Es conservadora
en masa. El fallo decisivo está en comparar el p **redondeado a cuatro
decimales**. En el turno 3 sin rechazos, 10/40.001 supera el nivel
0,000247812, pero redondea a 0,0002 y se acepta. Desde el turno 42 sin
rechazos, el menor p posible, 1/40.001, ya supera el nivel. El test
sintético persistente obtuvo «PASA» con p impreso cero incluso en ese turno.

**Corrección**. Comparar con los valores íntegros de p, media y acierto.
Guardar numerador y denominador. Si la resolución no alcanza, registrar
«no concluyente» o fijar suficientes sorteos de antemano. No reiniciar
riqueza por ausencia de un archivo. El [lector de estado](https://github.com/kriveraj-spec/PROBABLE/blob/847146b/herramientas/experimentador.py#L25-L40)
puede volver al estado vacío. Contrastar contra el historial ordenado y
detenerse si faltan pruebas o hay una versión incompatible.

### Alta · La información llega tarde o se ejecuta al mismo cierre

* En 70/200 reglas el signo de las cinco sesiones se fija con el cierre al
  que ya se supone ejecutada la entrada. En #237, la media de 50 y la
  volatilidad de 20 con mediana expansiva no usan barras posteriores a ese
  cierre. Sí incluyen ese mismo cierre. Congelar señal en la sesión anterior
  o usar una ejecución posterior con precios disponibles.
* GOOGL se describe como T−3 pero entra en T−4 y sale T+1. De 132 eventos
  de juicio, el anuncio formal de 30 llegó después del día de entrada y el
  de otros 45 ese mismo día sin hora verificada. Un calendario tentativo
  pudo anticiparlos. Exigir versión publicada y hora anterior a decidir
  tanto en subastas como en reembolsos. No inferir festivos de huecos
  de cotización ni desplazar al primer día una fecha anterior a la muestra.
* Dos IDs pueden ser una misma apuesta, por ejemplo fin de mes con desfase
  cero e inicio del mes siguiente con −1. Deduplicar exposiciones por
  ventana, lado, condición y activo antes de gastar otra prueba.

### Alta · El placebo no conserva la dependencia

La referencia de la misma regla en días cualquiera sirve para estimar
deriva. Incluye los propios eventos, admite repeticiones y rompe el patrón
de ventanas contiguas. En GOOGL se cuentan 660 retornos diarios implícitos
de juicio que sólo ocupan 399 días distintos. En [500 mundos sin efecto](../herramientas/auditoria_233.py),
con los mismos retornos, 120 anclas y horizonte de cinco sesiones, el
placebo rechazó al 5 % en **1/500** con anclas separadas seis sesiones
y **73/500** al agruparlas en conjuntos de cinco días consecutivos.
Son tasas del contraste individual, no de toda la cadena LORD++.

**Corrección**. Desplazar conjuntamente cada conjunto de fechas, conservar
separaciones, día de semana, horizonte y régimen conocido al entrar.
Excluir ventanas de evento del control y documentar la cobertura. Comparar
el signo bruto con «siempre sube» en las mismas fechas mediante diferencias
pareadas, manteniendo meses juntos. El p actual contrasta la media neta.
El campo `acierto` cuenta beneficios positivos tras costes. Una subida de
1 pb con 6 pb de coste es dirección correcta y pérdida económica.

### Alta · Seguir pistas no garantiza un 5 % de falsos hallazgos

Las pistas y el aprendizaje de familias se alimentan del diseño. Esto no
requeriría por sí solo otra penalización si el diseño estuviera aislado,
cada prueba adicional consumiera nivel y los p fueran válidos bajo la
dependencia correspondiente. Aquí los vecinos reutilizan el mismo juicio,
ventanas y activos, y el p del placebo falla en un control nulo. La
[fórmula original](https://arxiv.org/abs/1710.00499) no garantiza por sí
sola control con esta dependencia. Hay resultados bajo
[condiciones adicionales](https://arxiv.org/abs/2110.08161) que no se han
demostrado aquí.

Congelar simultáneamente los vecinos a partir del diseño purgado, agrupar
duplicados y reservar por anticipado un presupuesto por tanda cuya suma
sea como máximo 0,05. Aplicar Holm dentro de cada tanda con p válidos,
sin reciclar alpha a partir de los mismos resultados. Esto es más conservador
y exige no volver a seleccionar a partir del juicio. Cambiar de versión no
convierte 2022–24 en datos nuevos. Conservar los resultados anteriores.

### Media · Costes incompletos

Se suman correctamente ambas idas y vueltas en pares. Faltan préstamo,
financiación e impacto. La clase usa 4 pb si no recibe el activo en su
diccionario, el cargador de LAB-39 usa 6 pb para activos sin spread medido.
Un movimiento previo exactamente cero cobra costes aunque no exista posición.
Unificar la fuente por instrumento, devolver cero exposición y coste para
abstenciones, y desglosar bruto, spread, deslizamiento y préstamo. Sin
préstamos observados, publicar un intervalo de sensibilidad.

## 2. Réplica y potencia

La [réplica de la primera noche](../investigacion/Replica_233.md) reproduce
el código original, semilla 20261222 y 200/200 pre-registros en el mismo
orden. Ante la ausencia de la caché diaria SIP se usaron 79 series ajustadas
de Yahoo acotadas a 2016–24. CPER conserva 47 huecos. La mediana de la
diferencia absoluta de medias de diseño fue 0,20 pb. GOOGL dio −51,15 pb
y MS −19,66 pb en juicio. El cambio de proveedor no crea años independientes.

[Señales fabricadas y curva de potencia](../investigacion/Potencia_233.md).
Ruido rechazado en diseño. Una señal de +150 pb que desaparece después
de 2021 falla en juicio con −3,49 pb y p 0,4726. La persistente pasa con
+146,51 pb. En 4.500 simulaciones, el primer escalón con al menos 80 %
de detección fue **+75 pb brutos por evento**, +71 netos. En +70 pasó el
77 % y en +75 el 85 % (IC 95 % de 81,6 a 87,9 %). Horizonte de un día,
ruido de 100 pb, 72/36 eventos mensuales, primer nivel LORD++ y coste de
4 pb. Es una resolución de rejilla, no un umbral universal de acierto.

## 3. Fuentes gratuitas ajenas al precio

Las dos variables no constaban en la memoria revisada. Se examinó únicamente
la primera frente a precios. Las obligaciones se refieren a contratos físicos
o financieros. Nadie tiene que ejecutar una operación específica en el ETF.

| Variable | Mecanismo y obligación | Historia y publicación | Casos posibles |
|---|---|---|---:|
| Cuota competitiva de los intermediarios primarios | Los adjudicatarios deben liquidar los bonos. Un inventario mayor al habitual podría inducir ventas de cobertura de duración. LAB-50 usó la fecha, no la cuota divulgada. | [Estadísticas desde mayo de 2003](https://home.treasury.gov/news/press-releases/js1454). Cierre competitivo seleccionado a las 13:00 NY. [Divulgación posterior](https://www.treasurydirect.gov/auctions/announcements-data-results/announcement-results-press-releases/auction-results/) sin minuto garantizado. | 272 nominales elegibles antes del filtro horario y calentamiento |
| Variación semanal del área de Iowa en sequía D2 o peor | Un deterioro puede reducir la oferta prevista de maíz. Los vendedores con contratos a plazo deben entregar o cubrir el faltante. La cobertura en futuros es opcional y la meteorología puede haberse anticipado. | [Monitor creado en 1999](https://un-spider.org/united-states-drought-monitor-usdm), [estadísticas por estado](https://droughtmonitor.unl.edu/DmData/DataDownload/ComprehensiveStatistics.aspx). [Jueves 08:30 NY](https://droughtmonitor.unl.edu/), verificar excepciones y primera versión. | 469 jueves en 2016–24 antes de descontar festivos, publicaciones repetidas y semanas sin cambio |

Se eligió la adjudicación por el vínculo directo con inventario, la hora de
actualización disponible y un activo líquido con barras intradía. La mente
consultada antes del registro no encontró antecedente directo. La comparación
es de mecanismos, sin seleccionar por rentabilidad.

## 4. LAB-PD1 · Descartada

[Protocolo publicado](https://github.com/kriveraj-spec/PROBABLE/blob/244a3cad71de520aac9d7d8f378104949e40c701/investigacion/LAB_PD1.md)
y etiqueta `LAB-PD1` anteriores al cruce con precios. C7 objetó la falta
de expectativa positiva fundamentada. La adenda limitó el ensayo solicitado
a falsación, sin adopción. Se comparó la cuota con las seis precedentes del
mismo plazo. Por encima de la mediana se predijo bajada, por debajo subida,
de 14:00 a 16:00 NY en TLT. Sin ajustar parámetros tras el juicio.

| Tramo | Publicaciones admisibles | Aciertos | Siempre sube | Cortos correctos | Neto pb | Doble coste pb |
|---|---:|---:|---:|---:|---:|---:|
| Diseño | 161/164 | 62/143 (43,36 %) | 78/143 (54,55 %) | 22/64 | +3,84 | +1,02 |
| Juicio | 105/108 | 58/105 (55,24 %) | 61/105 (58,10 %) | 22/48 | +0,019 | −2,80 |

**Diferencia en juicio de −2,86 puntos porcentuales**, p unilateral por
signos mensuales 0,7410 y Holm de una. En 2022, 2023 y 2024 acertó 21/36,
18/33 y 19/36 frente a 18/36, 22/33 y 21/36. La referencia larga en las
mismas ventanas ganó +4,62 pb netos de media. La cobertura de precios tras
el calentamiento fue completa. El coste modelado de 2,82 pb procede de LAB-39.
La hora de actualización del Tesoro es una aproximación, no prueba de la
primera entrega. Se excluyeron seis casos sin marca válida en la ventana
fijada. El registro conserva el descarte en diseño. El juicio se publicó
por estar previsto aun si fallaba, sin promover ni abrir fases posteriores.

[Cuotas públicas congeladas](../investigacion/LAB_PD1_cuotas.csv) ·
[Resultados y huella de retornos](../investigacion/LAB_PD1_resultado.json).
Los precios SIP y las salidas privadas quedan fuera de Git. Repetir desde
la tabla congelada produjo el mismo JSON.

## 5. Reproducción para la revisión

Desde la raíz con las dependencias del proyecto. Los comandos de potencia
y auditoría usan datos sintéticos. La réplica de la primera noche tiene
sus propias instrucciones en el anexo. El último comando sólo necesita el
parquet histórico de TLT y la tabla pública, sin red.

```powershell
python -m pytest -q tests/test_auditoria_233.py tests/test_potencia_233.py tests/test_replica_233.py tests/test_lab_pd1.py
python -m herramientas.auditoria_233
python -m herramientas.potencia_233
python -m herramientas.lab_pd1 C:\dev\PROBABLE\datos --publicaciones investigacion/LAB_PD1_cuotas.csv
```

Para reproducir las cifras originales usar el motor de `847146b`. Con #238
el testigo de salida ya devuelve `None` y cambia la población de controles.
Los testigos adversarios caracterizan la versión auditada. Cuando Claude
corrija el motor, invertir las expectativas de los defectos y mantener las
pruebas que ya comprueban comportamiento correcto. Sin datos reservados,
órdenes, cambios a la rutina en vivo ni a las cuentas.
