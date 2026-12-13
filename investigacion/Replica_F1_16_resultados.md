# Fiabilidad del rango de dos horas en 16 activos

12 de diciembre de 2026, Lima · [Alcance](Replica_F1_16.md) · [Réplica original](../coordinacion/F2_16.json) · [Memoria, resultados anuales y estrés](../coordinacion/F1_16.json)

**F1 sigue en laboratorio.** Solo GLD superó ambos contrastes de probabilidad después del ajuste por 16. En 2021 incluso GLD perdió contra el historial acumulado. F2 y F3 siguen descartadas. Nada de lo medido justifica activar una estrategia, cambiar límites o inferir si un precio subirá.

## Auditoría de los originales

Se encontraron los 16 archivos SIP de 15 minutos en la raíz de datos indicada por Rivera. Se usaron únicamente las filas desde enero de 2016 hasta diciembre de 2021. La calibración acaba en 2017. Quedaron fuera IEX, cripto y archivos reparados. La prueba final está sellada. Los cortes se aplican al leer los Parquet. El lector comprueba además los contadores de fechas nulas de sus metadatos, porque un filtro temporal podría ocultarlas.

Los ocho admitidos tienen cada uno 1.511 sesiones y 39.142 barras regulares. Se comprobaron símbolo, zona, horarios, duplicados, huecos, marcas sintéticas, precios, volumen y número de operaciones. Los otros ocho fallaron el criterio de cobertura. No se completaron huecos ni se quitaron días. Un rechazo por cobertura no certifica los demás campos.

| Activo excluido | Barras ausentes | Sesiones afectadas | Primera fecha |
|---|---:|---:|---|
| AAPL, MSFT, NVDA, QQQ y TLT | 2 por activo | 1 por activo | 22 feb 2016 |
| SCCO | 1 | 1 | 16 mar 2020 |
| FCX | 25 | 1 | 25 oct 2021 |
| CPER | 21.498 | 1.293 | 4 ene 2016 |

La coincidencia de cinco huecos merece revisar la fuente. Los datos por sí solos no explican si hubo un incidente, una suspensión o ausencia de operaciones. Tampoco se puede extrapolar lo observado en los ocho instrumentos admitidos al resto del universo.

## Qué predice y qué aprendió

F1 estima al abrir la fracción esperada de intervalos de dos horas que dejarán fuera el precio de cierre del horizonte, por arriba o por abajo. Usa la escala de LAB-38 sin mezcla, el perfil y los cuantiles de 2016–2017. Se compara la memoria de las últimas 20 sesiones cerradas con el 10 % nominal y con todos los días previos. La regularización equivale a 20 sesiones al 10 %. La cautela comienza con 20 sesiones y riesgo estimado de al menos 15 %.

Se evaluaron por activo 1.008 aperturas de 2018–2021 y 18.036 ventanas. Nueve jornadas cortas tuvieron seis ventanas en lugar de 18. Cada sesión pesa un voto. Los intervalos se solapan y hay fechas comunes entre mercados. Las 144.288 ventanas de los ocho activos no son observaciones independientes.

| Activo | Brier reciente | Brier nominal | Brier acumulado | p ajustado vs. nominal | p ajustado vs. acumulado | Días con cautela exacta |
|---|---:|---:|---:|---:|---:|---:|
| DIA | 0,093778 | 0,095494 | 0,095596 | 0,2599 | 0,0880 | 127 |
| GLD | 0,075418 | 0,076314 | 0,076126 | **0,0160** | **0,0240** | 20 |
| IWM | 0,089088 | 0,090423 | 0,090552 | 0,2199 | 0,0800 | 76 |
| SPY | 0,093917 | 0,095097 | 0,095203 | 0,5319 | 0,2879 | 102 |
| XLE | 0,086917 | 0,087954 | 0,088066 | 0,1000 | 0,0880 | 66 |
| XLF | 0,108384 | 0,110794 | 0,110267 | 0,1360 | 0,1280 | 146 |
| XLK | 0,100045 | 0,100829 | 0,100780 | 1,0000 | 1,0000 | 100 |
| XLV | 0,099005 | 0,100256 | 0,100219 | 0,3599 | 0,3199 | 110 |

Un Brier menor indica mejor estimación de probabilidad. Los ocho mejoran en el promedio de diseño. Los contrastes pareados usan 4.000 remuestreos circulares de bloques de 20 sesiones, Holm por los dos controles y Bonferroni por 16 activos, incluidos los ocho excluidos. Los 16 contrastes calculados coinciden con la réplica congelada. El ajuste no cubre toda la exploración previa del proyecto ni valida el umbral de alerta. En GLD el Brier de 2021 fue 0,058664 frente a 0,058549 acumulado. No procede elegir ahora un año, un umbral ni un activo para optimizar.

## Prueba adversarial de los umbrales

Sumar fracciones en coma flotante podía convertir el 15 % exacto en 0,14999999999999997 y retirar la alerta. La nueva memoria expresa cada sesión en dieciochoavos. Un fallo en seis ventanas pesa tres unidades. Se exigen al menos 72 unidades en los últimos 20 días, equivalentes al umbral con regularización. La comparación se hizo contra los programas originales sin cambiar sus umbrales, semillas ni descartes.

| Ensayo | Trayectorias | Alertas omitidas por redondeo en días 61–120 | Resultado con conteos exactos |
|---|---:|---:|---|
| F1 | 1.000 | 9 | Diagnóstico. La inercia persiste |
| F2 | 8.000 | 86 | Recaída pierde 7,75 puntos de detección. Límite superior 8,12 frente al máximo de 3 |
| F3 | 12.000 | 285 | Estrés moderado reduce las alertas de recuperación en 1,05 puntos. Límite inferior 0,91 frente al mínimo exigido de más de 5 |

Cada recuento corresponde a la variante indicada. Los escenarios tienen distintas semillas y no representan ganancias. F3 se mantuvo exclusivamente sintética. En el histórico se recuperó una cautela de XLF, que pasó de 145 a 146. En ninguna de las 8.064 aperturas hubo una discrepancia de probabilidad igual o superior a 10⁻¹⁴ con el cálculo original. Los comandos históricos conservan el comportamiento de sus comparaciones en coma flotante para reproducir los resultados anteriores.

## Memoria y autocrítica

El diario SQLite local separa apertura y cierre por activo y versión. La identidad depende de la calibración y del código. Se comprueba la huella del diario completo solo para verificar el informe retrospectivo. Un reinicio recupera el pronóstico pendiente. Si hay un hueco, una etiqueta prematura, un cierre contradictorio o un dato aún no disponible al abrir, el diario bloquea el avance. La hora de disponibilidad de la réplica es el cierre teórico. No demuestra recepción real ni anticipación prospectiva.

La consulta explica la decisión a la hora de Lima y contrasta el Brier de las últimas 20 sesiones previas frente a las dos referencias. Un delta positivo significa que la memoria reciente empeoró. Por ejemplo, en XLF el 20 de marzo de 2020 a las 08:30 de Lima estimó 21,25 % de riesgo y marcó cautela. Mejoraba frente al nominal (−0,017378) y empeoraba frente al acumulado (+0,001886). Se informa el desacuerdo sin escoger retrospectivamente el control más favorable.

## Reproducción local

En la raíz de la rama con las dependencias del proyecto instaladas, usar PowerShell. El primer comando puede terminar con código 1 si hay rechazos. La réplica mantiene esas exclusiones y requiere al menos una serie íntegra.

```powershell
$datos = "C:\dev\PROBABLE\datos"
$python = "C:\dev\PROBABLE\.venv\Scripts\python.exe"
& $python -m herramientas.integridad_sip $datos
& $python -m herramientas.replica_f1 $datos --verificar coordinacion/F1_16.json
& $python -m herramientas.consultar_f1 XLF 2020-03-20
```

Para otra máquina o versión, generar un archivo nuevo con `--salida salidas/otra.json`. La verificación compara también fuentes y entorno. El informe local se elige con `--informe` al consultar. El directorio opcional `--destino` de la réplica permite empezar de cero. Si se cambia, usar `--diario` en la consulta. No versionar los SQLite ni archivos del proveedor.

En Windows se comprobaron tres ejecuciones idénticas, una con historial previo y otra en un directorio vacío. SHA-256 del resultado canónico `6d9a2fc68e601cb9f64950d3793489c112e371d223d9a6a832af40462b219427`. El informe agregado no contiene precios ni predicciones individuales. La réplica original del PR se conserva en `73cb12e`, con fuentes de `6d7e35a`.

## Verificación del código

Pasaron 474 pruebas, incluidas 138 focalizadas en esta entrega. Ruff no detectó errores. La auditoría del registro contra `b21402b` confirmó 37 entradas y 9.756 variantes, sin cambio de fase. Se corrigió una prueba que escribía el informe mensual en el repositorio. Los resultados de F1, F2 multiactivo y F3 volvieron a coincidir con las referencias después de endurecer los controles.

La caché local de uv no tenía las descargas de PyTorch y NetworkX. Para la suite se usó el intérprete 3.12.16 del entorno aislado de esta rama con las dependencias que ya estaban instaladas en el entorno del proyecto principal. No se modificó ese entorno ni Python global. En una sesión nueva de PowerShell en esta máquina, desde la raíz de la rama, se puede repetir así.

```powershell
$env:PYTHONUTF8 = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:PYTHONPATH = "C:\dev\PROBABLE\.venv\Lib\site-packages"
& .\.venv\Scripts\python.exe -m pytest -o addopts='' -q --tb=short
& C:\dev\PROBABLE\.venv\Scripts\ruff.exe check .
& .\.venv\Scripts\python.exe -m herramientas.auditar_registro --base b21402b5093ce9d661811ceb31a009a0fad958a2
```

## Límites técnicos y siguientes pasos

1. Los datos históricos de la réplica exigen sesiones completas. En otras rutas menos estrictas, calcular retornos entre dos lados de un hueco aún puede distorsionar la volatilidad. Revisar las discontinuidades y la vigencia del último cierre antes de reutilizar esas estimaciones.
2. El simulador de dos horas ya comprueba feriados y cierres anticipados NYSE, incluso al consultar pronósticos antiguos. Los archivos de calibración ya existentes siguen intactos y podrían conservar el sesgo anterior. Comparar ambas calibraciones en un ensayo separado antes de reemplazar nada.
3. El registro formal llega a LAB-36. Conciliar los resultados posteriores con sus protocolos originales, incluido el criterio de cobertura de LAB-32. No reconstruir pruebas de anticipación a posteriori. Mantener LAB-42 y la cuenta paper separados.
4. Si se estudia la fiabilidad de la mezcla que usa el agente, fijar por adelantado el modelo, calendario, controles y regla de rechazo. Usar evidencia futura independiente. El diseño ya observado no justifica otra ronda de selección de dirección.
