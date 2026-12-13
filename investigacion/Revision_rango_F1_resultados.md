# Revisión de apertura y estabilidad de F1

12 de diciembre de 2026, Lima · [Método](Revision_rango_F1.md) · [Calidad de los 16 SIP](../coordinacion/Huecos_SIP.json) · [Autocrítica por activo](../coordinacion/Revision_F1.json)

**Decisión de investigación.** Mantener F1 como diagnóstico retrospectivo del riesgo de salir del rango. En los ocho activos admitidos, el error medio siguió siendo menor que el de ambas referencias al omitir un tramo cualquiera de 20 sesiones. La diferencia puede invertirse en periodos cortos. Solo GLD superó los dos contrastes con corrección por 16 de la [réplica original](Replica_F1_16_resultados.md). No hay nueva evidencia de dirección ni de rentabilidad.

## Panel privado

Abrir `salidas/sala_riesgo.html` en un navegador. Funciona sin red. Se puede elegir instrumento, fecha bursátil y horizonte visible de 20, 60 o 120 sesiones. La línea azul indica el riesgo estimado antes de abrir. Las barras representan la fracción observada de ventanas de dos horas fuera del rango. La línea discontinua marca el umbral de cautela del 15 % una vez completo el calentamiento.

El ejemplo inicial es XLF el 20 de marzo de 2020. A las 08:30 de Lima, F1 estimaba un 21,25 % de riesgo. En las 20 sesiones previas su diferencia de Brier era −0,017378 frente al 10 % fijo y +0,001886 frente al acumulado. Al elegir «Todo lo anterior», en 557 sesiones las diferencias eran −0,004012 y −0,001504. El control acumulado da una advertencia que el promedio global oculta. Al revelar el cierre hubo 3 fallos en 18 ventanas, 16,67 %. La explicación de apertura se conserva.

El selector de comparación solo cambia los dos deltas de Brier. La prueba de estabilidad siempre toma la historia completa cerrada antes de la apertura elegida. El panel contiene los datos de diseño para el recorrido, de modo que ocultar el cierre es una ayuda para revisar decisiones y no garantiza una prueba prospectiva. Se mantiene fuera de Git. Nunca se consultaron precios posteriores a 2021.

## Cuándo falló el rango

Fracción observada de fallos, con un voto por sesión. La tabla excluye de ambos estados las 20 primeras jornadas de calentamiento. El sesgo usa todas las sesiones y equivale a la probabilidad media estimada menos la frecuencia media observada. Los valores positivos indican sobreestimación.

| Activo | Días de cautela | Fallos en cautela | Fallos en seguimiento | Sesgo global en puntos porcentuales |
|---|---:|---:|---:|---:|
| DIA | 127 | 19,20 % | 9,32 % | −0,306 |
| GLD | 20 | 13,89 % | 7,91 % | +0,901 |
| IWM | 76 | 19,01 % | 9,23 % | −0,009 |
| SPY | 102 | 16,23 % | 9,91 % | −0,298 |
| XLE | 66 | 15,49 % | 9,16 % | +0,178 |
| XLF | 146 | 21,54 % | 11,12 % | −1,260 |
| XLK | 100 | 16,67 % | 10,75 % | −0,684 |
| XLV | 110 | 18,23 % | 10,35 % | −0,607 |

Son grupos observados, sin aleatorización. El riesgo de GLD en cautela se estimó a partir de solo 20 sesiones calificadas. Las categorías no justifican reglas de entrada o salida.

Cada una de las 989 omisiones por activo deja 988 sesiones puntuadas. Las predicciones se mantienen como se emitieron, por lo que los errores del tramo omitido ya pudieron influir en sesiones posteriores. El ejercicio mide concentración de puntuaciones, no simula retirar los datos del entrenamiento. Las omisiones se solapan y no equivalen a 989 ensayos independientes.

## Diagnóstico de ausencias

Se cotejaron las 39.142 franjas NYSE esperadas por activo. Solo hubo dos instantes con ausencias simultáneas en más de una serie, ambos el 22 de febrero de 2016 a las 10:30 y 10:45 de Nueva York. En cada caso faltaron AAPL, CPER, MSFT, NVDA, QQQ y TLT. Los huecos de FCX abarcan 25 barras seguidas. En SCCO falta una. En CPER hay 21.498 barras ausentes en 5.264 rachas, con 49 jornadas enteras perdidas.

Las filas regulares presentes no activaron controles de duplicados, desalineación, rellenos ni valores inválidos. Dos ejecuciones generaron el mismo informe. No hay evidencia local suficiente para identificar el origen de los huecos. Los ocho rechazos se mantienen sin imputación.

## Cambios en el simulador

- La continuidad se comprueba desde la apertura hasta cada vela observada. Una laguna bloquea las nuevas estimaciones de esa sesión desde que se detecta. El día siguiente requiere una sesión previa completa. El cálculo de volatilidad realizada reinicia su calentamiento tras una interrupción.
- La calificación de un pronóstico previo sigue requiriendo el cierre exacto de su horizonte. Un hueco intermedio no desplaza ese objetivo. La fecha del registro debe concordar con el inicio de la vela para entrar en memoria.
- Si falta la última vela exigible, el control distingue el corte pedido al proveedor de la recepción del lote. El pronóstico pierde vigencia desde la detección. Los lotes sin corte explícito no permiten inferir una ausencia terminal. Una interrupción sin respuesta de red necesita además un control independiente de disponibilidad.
- El cambio se probó con datos artificiales sin ejecutar descargas reales, rutinas de cuenta ni órdenes. No recalibra archivos históricos, no modifica F1–F3 ni corrige por sí solo otras rutas de investigación que acepten series incompletas.

## Repetición sin servicios externos

Desde la raíz del proyecto en esta máquina. El segundo comando requiere el diario local de F1, que puede reconstruirse con el primero. Para escribir el panel se necesita un nombre libre dentro de `salidas`. Sin `--salida`, la verificación de los agregados no crea un HTML. Los archivos existentes se conservan.

```powershell
$python = "C:\dev\PROBABLE\.venv\Scripts\python.exe"
$datos = "C:\dev\PROBABLE\datos"
& $python -m herramientas.replica_f1 $datos --verificar coordinacion/F1_16.json
& $python -m herramientas.sala_riesgo --verificar coordinacion/Revision_F1.json --salida salidas/revision_local.html
& $python -m herramientas.diagnosticar_huecos $datos --salida salidas/huecos_local.json --verificar coordinacion/Huecos_SIP.json
```

## Verificación

Pasaron 522 pruebas en el entorno local descrito en la [réplica previa](Replica_F1_16_resultados.md). Ruff no detectó errores. Se cotejaron las 8.064 aperturas del HTML, sus conteos de cierre y los deltas de Brier de hasta 20 sesiones previas contra el diario SQLite verificado. La revisión completa se reprodujo con la misma huella. El panel se probó en Chromium con vistas de escritorio y móvil, incluidos el cambio de activo, la comparación temporal, la revelación del cierre, la primera y última sesión y el rechazo de días sin mercado.

La auditoría de ausencias está en `a328a18`. El panel y la revisión están en `2a78c21`. Se ejecutaron localmente sin cambios en el registro de hipótesis. El informe agregado excluye las aperturas individuales y las barras del proveedor.

## Pendientes

Separar la hora de recepción por vela de la hora del lote. Comprobar la fuente de volatilidad de BTC y ETH frente al protocolo LAB-31 antes de migrar el modelo o su caché. Examinar la calibración en rutas históricas menos estrictas sin reutilizar el periodo reservado. No reoptimizar la dirección ni elegir retrospectivamente entre controles.
