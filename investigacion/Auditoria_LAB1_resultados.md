# Auditoría A1 de PROBABLE · informe técnico del 12 de diciembre de 2026

**Dictamen.** El recorrido de investigación de LAB-1 se reprodujo en SPY. Cero de 24 reglas muestran ventaja estadística tras el ajuste de la familia. LAB-1 sigue descartada. La mezcla para estimar rangos de dos horas conserva una mejora media pequeña con incertidumbre que incluye cero. No se modificaron decisiones en vivo, cuentas ni órdenes.

## Alcance y arquitectura

Partimos de `78fb510`. El [protocolo A1](Auditoria_LAB1.md) se guardó en `48addb0` antes del cálculo de esta auditoría. Las reglas y la muestra ya eran conocidas. [LAB-1](Laboratorio_resultados.md) había descartado las 24 reglas sobre diez ETF, con p ajustado 0,99 para la primera por exceso. La [revisión de Claude](../coordinacion/Respuesta_Claude_04.md) tampoco justificaba reabrir la dirección a dos horas. En la réplica parcial de ocho activos comunicada por Rivera, el selector no operó y las cinco variantes activas perdieron en promedio. No se utilizó esa tabla para ajustar ningún parámetro.

Se reutilizaron el calendario y la disponibilidad de G01, el catálogo, los indicadores, las operaciones, los costos y el bootstrap de `probable.laboratorio`. A1 agrega cortes anuales y referencias a exposición comparable. El comparador de jornadas y el diario de predicciones siguen separados. `cerebro.Registro` conserva la decisión científica por hipótesis. El nuevo diario SQLite conserva cada ejecución sin editar las fases originales. El evaluador de memoria mantiene el aprendizaje solo de errores vencidos y los pesos calculados con sesiones anteriores.

## Integridad, cronología y fallos encontrados

- El filtro de Parquet solo entregó datos desde el 1 de enero de 2016 y anteriores al 1 de enero de 2022. De SPY se admitieron 39.142 barras regulares de 15 minutos en 1.511 sesiones. Se dejaron fuera 54.574 barras. No faltó ninguna barra regular. El control coteja calendario, zona horaria, alineación, OHLC, volumen, transacciones y duplicados. La huella identifica los campos utilizados en sesión regular. No acredita la procedencia ni los ajustes corporativos del proveedor.
- Antes, el relleno podía tomar un precio de otra sesión o del premercado. Ahora exige un cierre regular previo del mismo día y marca las inserciones. El reparador es auxiliar y solo conoce los extremos observados. A1 exige los extremos declarados, rechaza el archivo incompleto y registra el fallo. LAB-1 rechaza también rellenos antiguos con volumen y transacciones nulos en sentido económico, así como sesiones parciales. Esto puede detener el comando histórico con ETF incompletos.
- El reloj fijo de 09:30 a 16:00 aceptaba precios posteriores a cierres anticipados. Reprodujimos el resultado anterior de SPY en la base original. Nueve sesiones cortas de 2018–2021 explican 102 ventanas adicionales. Ahora los evaluadores históricos de memoria y LAB-38 aplican el calendario antes de generar objetivos y retiran rellenos identificables. Fuera de A1, los huecos pueden seguir afectando las estimaciones de volatilidad. Falta revalidar las calibraciones de los demás activos. El flujo en vivo no se ha cambiado.
- Se comprobó la estabilidad ante perturbaciones futuras, el vencimiento de la memoria, la entrada después de la señal, el precio de salida, la ausencia de solapes y los costos. Las pruebas cubren estas rutas concretas. No certifican todo el repositorio ni la disponibilidad en tiempo real del precio de apertura.

## Evaluación temporal de LAB-1

Se reconstruyen indicadores desde 2016 con historia creciente y ventanas móviles causales. Cada año comienza sin posiciones. Se permite la señal del último cierre previo y solo vencimientos dentro del año. Las reglas son fijas, sin elección de parámetros ni entrenamiento supervisado. Los años previos pasan a ser historia disponible para indicadores. No se consultaron 2022–2024 ni la prueba final de 2025 en adelante.

| Año | Sesiones previas | Sesiones evaluadas | Operaciones entre las 24 reglas | Reglas con neto positivo | Mantener SPY ese año |
|---|---:|---:|---:|---:|---:|
| 2018 | 503 | 251 | 476 | 3 | −5,28 % |
| 2019 | 754 | 252 | 534 | 14 | +33,32 % |
| 2020 | 1.006 | 253 | 384 | 5 | +17,69 % |
| 2021 | 1.259 | 252 | 624 | 24 | +28,20 % |

Las 2.018 operaciones son simulaciones de reglas distintas que pueden coincidir. El nominal es fijo por operación. El neto se anota al salir, incluido el efectivo a cero durante las demás sesiones. El costo de SPY es 0,765 puntos básicos por lado. Se conserva el escenario al doble y, para intradía, la sensibilidad a retrasar una vela la entrada. El supuesto principal de ejecución al abrir la vela contigua es optimista. No hay simulación del libro de órdenes, impuestos ni dividendos añadidos.

En las 1.008 sesiones, mantener SPY desde la primera apertura hasta el último cierre produjo +89,15 % en precios netos de costos, equivalente a 8,844 pb por sesión al repartir el resultado sobre el nominal inicial. Es una comparación de capital continuamente invertido. Las reglas rindieron entre −2,166 y +1,697 pb por sesión. Quince tuvieron neto positivo y ocho superaron su control de exposición.

Para cada regla y año se distribuye el mismo número de operaciones entre ventanas posibles de igual duración y costos. Se igualan sesiones y minutos para las diarias, y hora y minutos hasta el cierre para las intradía. La referencia es retrospectiva, puede superponer posiciones y solo sirve para medir la elección del momento. Nunca alimenta una señal. El bootstrap estacionario conjunto de diferencias diarias incluye el efectivo y mantiene fijos esos pesos. Con 2.000 réplicas, bloque medio de cinco sesiones y semilla 20261208, el menor p ajustado max-t fue **0,9395**. El ajuste cubre estas 24 comparaciones. No corrige toda la exploración histórica del proyecto ni la incertidumbre de estimar los pesos.

## Memoria de dos horas

| Medición | Filtro anterior | Calendario NYSE |
|---|---:|---:|
| Ventanas de evaluación | 18.138 | 18.036 |
| Winkler de mezcla menos base, pb por sesión | −1,322607 | −1,318346 |
| Winkler de mezcla menos memoria, pb por sesión | −3,251378 | −3,137015 |

Menor Winkler indica mejor equilibrio entre anchura y cobertura. La mezcla cubrió el 89,45 % para un objetivo del 90 %. Los intervalos descriptivos del 95 % por bloques de 20 sesiones fueron [−3,579, +0,406] frente a la base y [−7,187, +0,974] frente a la memoria. La mejora no demuestra capacidad para anticipar la dirección ni obtener beneficios.

## Reproducción y evidencia

- [Resultado completo](../coordinacion/A1_resultados.json) con entorno, fuentes, parámetros, 96 filas anuales, 24 totales y métricas de memoria. Dos repeticiones en procesos distintos, una con SQLite vacío y otra con historial, coincidieron con la referencia. SHA-256 del resultado `c1747c1547b2e279dc1d0be2d52aeb0caf755c7037315631b002c872a43ebea6`.
- [Inventario](../coordinacion/A1_inventario.json) con las 37 hipótesis registradas en esta base. Se localizaron sus documentos y se calcularon sus huellas. El registro indica 32 descartes, cuatro candidatas a otra fase y una en investigación. Ninguna réplica integral de los 37 estudios se presume por tener un documento. LAB-1 aquí cubre un activo y una metodología complementaria. Los estudios fuera del registro requieren inventario aparte.
- [Control de los 16 activos](../coordinacion/A1_integridad.json). Solo SPY estaba disponible en este entorno. Los otros 15 se reportan ausentes. No se extrapolan resultados ni se imputa su historial. El control de carpeta devuelve código 1 cuando hay ausencias, ambigüedades o rechazos.
- 99 pruebas superadas en los diez archivos indicados abajo, 24 de ellas nuevas. Ruff sin observaciones en los nueve archivos Python modificados. Se corrigió una prueba que confundía la penúltima barra con la penúltima sesión. Se probaron fallos de integridad, alteración de la referencia, rechazo de sobrescritura y discrepancia entre ejecuciones. No se ejecutó la suite completa del proyecto ni se verificó otro sistema operativo.

Desde la raíz de esta rama, con el entorno del proyecto ya instalado y el archivo local de licencia, ejecutar en PowerShell. La opción sin conexión evita descargas. Solo la auditoría de carpeta requiere las demás series para devolver éxito.

```powershell
$spy = "datos\spy_15m_sip_20160101_20250101.parquet"
uv run --offline --locked python -m herramientas.auditar_lab1 $spy --verificar coordinacion/A1_resultados.json
uv run --offline --locked python -m herramientas.auditar_lab1 $spy --verificar coordinacion/A1_resultados.json
uv run --offline --locked python -m herramientas.integridad_sip datos
uv run --offline --locked pytest -o addopts='' -q tests/test_auditoria_lab1.py tests/test_cerebro.py tests/test_comparador.py tests/test_g01.py tests/test_intradia.py tests/test_lab25.py tests/test_lab38.py tests/test_laboratorio.py tests/test_pronostico.py tests/test_reparar_barras.py
```

La ejecución verificada usó Python 3.12.16 en Linux. La comparación es estricta e incluye las versiones declaradas, los datos, el protocolo y el código. Si difieren, conservar la referencia y generar otro archivo con `--salida salidas/otra.json`. Para revisar la evidencia documental usar `--inventario salidas/inventario.json` sin argumento de mercado. El diario predeterminado está en `salidas/auditoria.sqlite`. La tabla `eventos` conserva inicio, protocolo, resultado, divergencia o fallo con identificador de intento. Los disparadores protegen contra edición accidental. No es un sello de tiempo externo ni impide que el propietario sustituya la base. No subir barras ni el diario privado.

Antes de ampliar conclusiones, repetir la integridad en los 16 archivos originales, revisar las sesiones ausentes con su proveedor y recalcular los rangos bajo el mismo calendario. Conservar los resultados anteriores como evidencia histórica. No promover reglas ni abrir la reserva para resolver una discrepancia.
