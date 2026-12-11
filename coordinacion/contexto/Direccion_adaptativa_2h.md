# Dirección a dos horas con memoria de errores

Ensayo exploratorio sobre el bloque de diseño ya conocido. El objetivo es medir cuánto aporta corregir la magnitud de las predicciones según los errores anteriores por sentido. Una sola configuración. SPY disponible aquí. Repetir sin cambiar parámetros en los 16 activos cuando estén disponibles.

- Barras SIP de 15 min. Usar velas cerradas desde las 10:00 ET, entrada a la apertura 15 minutos después de la decisión y salida a las dos horas de la entrada, antes del cierre regular. Una posición por activo, sin solapamiento. Registrar todas las alternativas aunque la posición esté ocupada.
- Aprender al cierre de cada sesión. Riesgo según las últimas 20 sesiones, salto nocturno, movimiento intradía, impulso y cambio de impulso, rango, ubicación del cierre, distancia al precio típico ponderado por volumen, actividad relativa, hora e interacciones. Regresión lineal regularizada sobre el retorno en unidades de riesgo, limitado a ±4 al entrenar. Peso total de una sesión igual a uno, semivida 63 sesiones, penalización 10. Calentamiento mínimo de 60 sesiones útiles. 
- Estimar por separado para cada sentido la pendiente entre predicción y retorno observado en unidades de riesgo, con olvido de 63 sesiones y penalización 1 hacia cero. Limitar la pendiente a [0,1]. Usar las predicciones previas a cada actualización, incluidas esperas. El filtro puede reducir una propuesta o descartarla. Cada política lleva su propio reloj de posiciones.
- Entrenamiento inicial 2016–2017 y evaluación cronológica 2018–2021. Costos del laboratorio de 5 puntos básicos por lado más 2 por operación corta. Comparar con predicción sin corrección, efectivo y 10 000 reasignaciones aleatorias de jornadas dentro del mes con idénticos horarios elegibles, manteniendo lado, frecuencia y duración. Medir también costos dobles, error de predicción y resultados por año y lado.
- Indicador principal de cada política en puntos básicos netos por sesión, sumando retornos sobre nominal constante. Evaluar la diferencia pareada con 4 000 réplicas en bloques circulares de 20 sesiones, semilla 107. La precisión del signo no sustituye al resultado económico. Mantener el ensayo fuera de la cuenta paper.

## Resultados en SPY

De 1 511 sesiones se usaron 20 para inicializar los indicadores y 1 491 para actualizar la memoria. La evaluación abarca 15 012 ventanas superpuestas en 1 008 sesiones de 2018 a 2021. El estado al 31 de diciembre de 2021 sirve para reproducir el laboratorio. Las decisiones de cada jornada se calcularon con el estado del cierre anterior.

| Resultado por sesión en puntos básicos | Base | Corregido |
|---|---:|---:|
| Neto | −3,483 | +0,341 |
| Control con igual exposición, media | −1,378 | −0,007 |
| Costos y préstamo dobles | −5,209 | +0,282 |
| Entrada 15 minutos más tarde con salida original | −3,567 | +0,178 |
| Omitiendo los beneficios del mejor mes | −3,541 | 0,000 |
| Omitiendo la mejor operación | −3,809 | +0,078 |

El control se calcula permutando el plan del día entre sesiones compatibles, incluido el efectivo. En cada una de las 10 000 simulaciones se mantiene el calendario intradía de cada plan. El filtro superó a la base por 3,825 pb por sesión (intervalo descriptivo del 95 % de 1,868 a 6,409). El intervalo del neto filtrado frente al efectivo va de −0,0001 a +1,042 pb. Un 12,24 % de las permutaciones igualó o superó el resultado filtrado. El error absoluto de la previsión ajustada fue de 26,851 pb frente a 26,838 pb al pronosticar siempre cero.

La base ejecutó 66 largos y 90 cortos, con 47 operaciones rentables. El filtro ejecutó cinco cortos en marzo de 2020, con tres ganancias. El 18 de marzo concentró el 77,1 % del saldo neto. Al reconstruir la decisión de las 16:30 UTC con el estado del 17 y ocultando las barras futuras, se reprodujo el mismo corto. Las pruebas de retraso y concentración se añadieron como diagnósticos tras ver los resultados. El efecto observado consiste principalmente en evitar pérdidas de la base. Falta evidencia para atribuir rentabilidad estable al filtro. El préstamo es un supuesto y el simulador desconoce disponibilidad real de acciones para cortos.

## Reproducir y continuar

Desde la raíz de la rama del PR 84, con una carpeta de parquets SIP o un ZIP de varios símbolos:

```powershell
uv run --locked python -m herramientas.direccion_adaptativa datos
```

Cada activo tiene memoria independiente y una unidad de nominal. Los resultados de varios activos se presentan por separado. Comparar todos los activos disponibles sin elegir solo ganadores. No sumar los resultados como si fueran la rentabilidad de una única cuenta.

- En `salidas/direccion_adaptativa/decisiones.csv` quedan la previsión original y la corregida, factor, principal aporte lineal, acciones y retornos de las dos alternativas al vencer. El aporte es una descomposición del cálculo, sin interpretación causal. Los resultados posteriores se usan para evaluar.
- `resultados.csv` y `cambios.csv` guardan las pruebas de resistencia, los controles y diferencias. El número de propuestas rechazadas incluye ventanas superpuestas. Las operaciones resuelven por separado la ocupación de cada estrategia.
- `memoria.json` guarda el estado por símbolo. Para reanudar, usar `entrenar(barras, estado=estados[simbolo])` con las barras originales de contexto y las nuevas sesiones cerradas. Para revisar un instante con barras conocidas, `consultar(estados[simbolo], barras, ahora, ocupado_hasta)` exige un reloj con zona y memoria del cierre previo. El llamador informa la salida de una posición en curso. La consulta es de simulación y no envía órdenes.
