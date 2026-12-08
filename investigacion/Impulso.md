# LAB-2 y LAB-3 | Continuación intradía y rupturas

¿Ayuda el movimiento observado hasta las 11:45 de Nueva York a elegir mejores sesiones para mantener una posición simulada durante una o dos horas desde las 12:00? Esta primera versión estudia compras en días completos de NYSE. La misma jornada puede generar señales en varias variantes. Cada una se evalúa por separado.

## Reproducción para Claude Code

Trabajar en la rama del PR, que incluye el motor de costos de LAB-1. Ejecutar en la raíz desde PowerShell.

```powershell
uv run --locked pytest tests/test_impulso.py -q
uv run --locked python -m herramientas.impulso --demo
```

Con el archivo local de SPY generado por el paso de datos, probar primero un activo y revisar cobertura. Este comando lee datos locales sin descargar ni enviar precios.

```powershell
uv run --locked python -m herramientas.impulso --datos datos --activo SPY
```

Para repetir el diagnóstico con el universo completo, usar los archivos SIP de LAB-1 y registrar cualquier error de cobertura.

```powershell
foreach ($s in 'SPY','QQQ','IWM','DIA','XLF','XLK','XLE','XLV','TLT','GLD') {
    uv run --locked python -m herramientas.impulso --datos datos --activo $s
    if ($LASTEXITCODE -ne 0) { throw "Revisar cobertura de $s" }
}
```

Se espera el patrón de archivo spy_15m_sip_20160101_20250101.parquet con timestamp de inicio de vela con zona horaria. El lector filtra del 4 de enero de 2016 al 31 de diciembre de 2021 en Nueva York. La ejecución histórica no se ha comprobado con los archivos reales. No completar huecos con precios inventados. El proceso falla si falta una barra requerida. Las salidas por activo se reemplazan al repetir el mismo modo. Conservar aparte las ejecuciones que se deseen comparar.

## Reglas de la simulación exploratoria

Se usan nueve velas de 15 minutos desde las 09:30. La señal se calcula al cierre de la novena. Hay 15 minutos de separación antes de la apertura simulada de las 12:00. La salida usa la apertura de las 13:00 o las 14:00. Se excluyen por calendario los días de sesión reducida. Se supone disponibilidad puntual de las velas cerradas y ejecución al precio de apertura ajustado por costos. No se modelan profundidad, latencia real ni órdenes parciales.

- **LAB-2, 16 variantes.** Cuatro u ocho cambios de cierre. Persistencia exige avance neto y al menos 75 % de cambios positivos. Tendencia exige cierre sobre la media simple de cuatro u ocho cierres y una media creciente. Cada regla se prueba con y sin volumen relativo de al menos 1,5 y con ambas duraciones.
- **LAB-3, 20 variantes.** Ventanas de cuatro u ocho velas previas y ambas duraciones. Las cuatro primeras reglas requieren un cierre estrictamente superior al máximo previo. Se ensayan esa ruptura sola, con cuerpo fuerte, con volumen relativo de al menos 1,5 y con ambos requisitos. La quinta regla exige que la vela perfore el mínimo anterior, cierre por encima del máximo anterior y de los cierres de la ventana y tenga cuerpo fuerte.
- Un cuerpo fuerte es alcista y ocupa al menos el 60 % del rango. El volumen se compara con la mediana de las 20 sesiones completas anteriores en la misma franja. Todas las variantes omiten el mismo calentamiento.
- Se aplican los costos por lado de LAB-1 en la compra y en la venta. Una sesión sin operación aporta cero. No hay reinversión ni suma de capital entre variantes.

## Cómo interpretar los archivos

En salidas/impulso se separan ficticio y diseno. El archivo sesiones.parquet contiene cada decisión y sus retornos posteriores. Los tiempos de ejecución, referencia, r y r_doble son resultados de simulación y no deben incorporarse a una señal. Para contar operaciones se filtra operar. El archivo resumen.csv expresa retornos en fracción del capital simulado por variante.

| Columna | Interpretación |
|---|---|
| neto_diario | Media neta por sesión, incluidos los días sin posición |
| todas | Media neta de entrar todos los días a la misma hora y con igual duración |
| control | Media esperada al elegir al azar el mismo número de sesiones sin reemplazo, igual a todas por la frecuencia de entrada |
| exceso | Diferencia entre neto_diario y control |
| doble_costo | Media diaria si se duplica el costo por lado |
| sin_mejor_dia | Media diaria tras quitar la mejor jornada de la propia variante |

## Evidencia y límites

Con semilla 20261208, 231 sesiones ficticias evaluables y costos de SPY, hubo 816 entradas de LAB-2 y 372 de LAB-3. Las 36 variantes generaron señales. En este ejemplo sin deriva programada, 18 acabaron con media neta positiva y 17 con costos dobles. Las coincidencias entre estrategias impiden tratar las 1.188 entradas como observaciones independientes.

Los casos controlados incluyen recuperación seguida de subida o caída, caída común a todas las sesiones, mecha sin ruptura, cambio de precios posteriores y exclusión de validación en un Parquet de prueba. El control de frecuencia mide una expectativa, no una prueba de significación. Antes de seleccionar estrategias hace falta fijar un contraste conjunto que respete la dependencia por sesión y las múltiples variantes. Mantener cerradas validación y prueba final. No se emiten órdenes ni recomendaciones.
