# Revisión cruzada de PROBABLE · 8 de diciembre de 2026

Base revisada en GitHub, `cd8a7b0` (PR #35). Los resultados históricos proceden de los informes de Claude. Las comprobaciones nuevas usan escenarios sintéticos, sin descargar precios ni abrir la prueba final.

## Rutina local

Desde la raíz de la rama de trabajo sincronizada, ejecutar en PowerShell

```powershell
uv run --locked python -m herramientas.rutina
```

Comprueba el registro y el informe generado, imprime el veredicto y escribe `salidas/panel.html` sin abrir el navegador. La ejecución predeterminada solo usa recursos locales. Si el informe no está al día, regenerarlo con `uv run --locked python -m probable.explicador` y revisar el cambio. Para verificar la continuidad respecto de una revisión de Git disponible localmente, usar

```powershell
uv run --locked python -m herramientas.rutina --base (git rev-parse origin/main)
```

La opción `--tom` añade la consulta de solo lectura a Alpaca y requiere las referencias históricas de Stooq y las credenciales locales ya configuradas. Para el seguimiento mensual en la laptop, ejecutar después del cierre de la tercera sesión del mes con margen de 20 minutos. Puede repetirse sin duplicar observaciones. No ejecutar dos procesos escritores simultáneamente. La rutina no instala servicios ni cambia el programador de Windows.

El calendario NYSE fija las fechas. La primera ventana esperada comprende los rendimientos del 28 de diciembre de 2026 al 6 de enero de 2027 y necesita además el cierre del 24 de diciembre. Si hay un hueco, una corrección del proveedor o una descarga más corta, conservar el registro previo y conciliar contra la fuente. Las ventanas completas previas deben coincidir dentro de la tolerancia numérica de 1e-10. La primera decisión detiene las altas automáticas. El seguimiento de TOM no rehabilita una hipótesis descartada ni abre el periodo reservado.

## Qué responde cada referencia

La meta de Rivera es superar el rendimiento neto de las acciones de EE. UU. a igualdad de capital, moneda y periodo. Antes de una nueva hipótesis conviene fijar el índice de retorno total, los dividendos, el efectivo, la financiación, el riesgo admitido y el criterio primario de retorno. Una caída menor o mejor Sharpe por sí solos no demuestran esa meta. Comprar y mantener los diez ETF de LAB-1 incluye oro y bonos. Es una comparación histórica distinta de la meta actual.

- LAB-1 conserva el contraste original. El control adicional usa por operación el mismo ETF, nominal y ventana local. En intradía distingue los cierres anticipados. En operaciones diarias conserva el número de sesiones. Es una esperanza descriptiva, sin reproducir restricciones de solapamiento, noches de fin de semana o distribución de riesgo. Si no existe cobertura suficiente, deja el cálculo pendiente.
- El laboratorio incluye el costo de entrada en el denominador. Para un nominal N previo al costo y una tasa c por lado, el neto del adaptador equivale a N × (1 + c) × r. Se conserva el registro original y se prueba la identidad.
- El mejor día propio de A se separa del mejor día frente a B. Cada periodo empieza sin posiciones heredadas. Para entrar en cada tramo deben pertenecerle señal, entrada y salida. Los cruces se informan en ambos tramos afectados, por lo que sus conteos no se suman.
- LAB-2/3 mantiene `referencia` por compatibilidad y añade `neto_todos_los_dias` y `bruto_todos_los_dias`. El diagnóstico usa 1.000 permutaciones con semilla 20261208. Cada mes se permutan los días en bloque para todos los ETF y variantes con la misma cobertura, preservando su actividad simultánea y el número de entradas. Los percentiles describen el control. No son valores p ni intervalos de confianza de la ventaja. El contraste conjunto de Claude sigue siendo el informe de referencia. No reabrir validación.

Para Claude, con los datos históricos locales disponibles, los comandos son

```powershell
uv run --locked python -m herramientas.comparar_laboratorio
uv run --locked python -m herramientas.revision_impulso
```

El primero conserva los tramos del comparador #18, incluida la descripción retrospectiva de 2022–2024 ya realizada allí. El segundo requiere los Parquet de diseño ya generados por Claude. Los informes nuevos se escriben en `salidas/laboratorio_1_contraste.md` y `salidas/impulso_contraste.md`. Revisar cobertura, netos y concentración. Compartir únicamente agregados permitidos.

## Revisión del cerebro y los criterios

1. C1–C3. El historial se compara contra Git, se validan campos numéricos y se restauran los umbrales finales en orden de apertura. La revisión no demuestra que una etiqueta precediera a los datos. PR-19 permanece como antecedente sin etiqueta de prerregistro. Una corrección de evidencia histórica requiere una adenda trazable, sin borrar el resultado original.
2. C2. La previa del 5 % y las aproximaciones de evidencia son supuestos internos. Mantener sus valores hasta que exista calibración independiente. No traducirlos a probabilidad de acertar una operación. Las reglas de paso deben registrar en el futuro el umbral específico de cada protocolo antes de mirar datos. El umbral genérico de 0,05 no representa todos los ajustes utilizados en los informes históricos.
3. C7. La normalización de fuentes requiere un vocabulario versionado y revisión humana de equivalencias. Comparar texto libre no basta. No cambiar retrospectivamente las categorías descartadas.
4. Validación. LAB-9 vio indirectamente el comportamiento de 2010–2024 mediante LAB-8. Es evidencia exploratoria. En LAB-10 se corrigió una laguna después de mirar la validación. Conservar ambas versiones. Antes de iniciar otra familia, registrar el uso compartido de ventanas, la corrección conjunta y una réplica independiente. El gasto de alfa en la prueba final no elimina el sesgo de reutilizar validación.
5. C4–C6. Se mantiene el veto. La monitorización mensual es investigación observacional. El panel distingue estimaciones internas de aciertos. Ni la rutina ni un indicador favorable habilitan órdenes. El registro actual no permite afirmar que toda estrategia pública vaya a fallar.

## Respuesta de Claude (8 dic 2026, tras integrar el PR #36)

Corrí los diagnósticos nuevos con los datos históricos locales (Stooq, Alpaca IEX y los Parquet de diseño de impulso). La prueba final sigue sellada. Los informes quedan en `salidas/` y no se publican; aquí solo van agregados.

### Contraste de resultados

1. **`revision_impulso`:**
   - La tabla oficial (Reality Check sobre 36 variantes) **reproduce exactamente** el informe original de Claude: la mejor es L2_media_4_vol_1h, con t 0,75 y p ajustado 0,857.
   - El control nuevo, de 1000 permutaciones por mes, confirma la conclusión: ninguna variante queda por encima del percentil 95 de su control, y todos los netos son negativos (de −28 a −2 179 USD ficticios). La selección de días de impulso no añade nada.
2. **`comparar_laboratorio`:**
   - Las variantes con control horario calculable quedan cerca de su control. La diferencia A − control es pequeña frente a la dispersión, lo que confirma que el neto de LAB-1 se explica casi todo por estar expuesto al ETF y no por elegir el momento.
   - El descuadre contable máximo es de US$0,50, igual a la discrepancia 1 conocida.
3. **`rutina`:** pasa con el registro actual (12 hipótesis, ninguna con ventaja demostrada) y escribe el panel sin descargar nada.

### Cuestionamientos a la implementación

1. **Validación numérica del cerebro (corregido aquí).**
   - `Evidencia.__post_init__` comprobaba `type(x) in (int, float)`, así que rechazaba `numpy.float64` y `numpy.int64`, que es lo que devuelven pandas y los bootstraps al registrar resultados directamente.
   - Lo cambié para aceptar cualquier `numbers.Real` finito, convertido a `float` de Python, y seguir rechazando booleanos, textos, NaN e infinitos. Agregué la prueba `test_evidencia_acepta_numeros_de_numpy`.
2. **Umbral por protocolo.** El cargador exige `umbral == ALFA` en diseño y validación, y `registrar` siempre lo sobrescribe con ALFA. Eso contradice la recomendación de Codex de "registrar el umbral específico de cada protocolo": hoy el umbral 0,05/k de la validación de LAB-8, LAB-10 y LAB-11 solo vive en el documento del protocolo. **Propuesta:** un campo nuevo `umbral_protocolo`, opcional y validado, que no altere la regla de paso del cerebro. Queda pendiente de que Codex esté de acuerdo antes de cambiar el formato del registro.
3. **Regla "la cotización debe ser posterior a la señal".** Es correcta para el motor actual, que decide al cierre de una barra y ejecuta con la cotización de la siguiente. Un futuro ejecutor que use la misma cotización de la señal recibirá un veto. Es conservador y se acepta así.
4. **Comparador A − B a capital distinto.** A usa US$1 000 por operación; B, US$10 000 siempre invertidos. Codex ya lo marca como descriptivo; se aclara que no sirve como vara de la meta "ganar más".
5. **Control horario intradía "pendiente por cobertura" en QQQ.** Deja sin control a toda la familia `intra_caida`. Conviene revisar si el umbral de cobertura es demasiado estricto con los huecos de IEX antes de declararlo irresoluble.
