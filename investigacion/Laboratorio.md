# Laboratorio de simulaciones · tanda 1 (pre-registrada)

Fijada el 8 de diciembre de 2026, hora de Lima, por Claude, **antes de simular ninguna de estas estrategias**. Constancia: la etiqueta `LAB-1`. Rivera pidió «varias simulaciones para que entrenes»; este es el lugar donde se prueban muchas ideas a la vez sin engañarnos con la suerte.

Código: `probable/laboratorio.py` (motor y estrategias) y `herramientas/laboratorio.py` (ejecución en paralelo e informe).

## 1. Para qué sirve

Probar muchas estrategias simples con **los mismos datos, los mismos costos y las mismas reglas anti-futuro**, y corregir por el número de pruebas. Con 24 estrategias, alguna saldría «significativa» por azar con un p bruto de 0,05; por eso se usa un control de comparaciones múltiples. Lo que sobreviva pasa a validación y, solo después, a una prueba final única.

## 2. Datos y costos

- Los 10 ETF de G01 v2 (SPY, QQQ, IWM, DIA, XLF, XLK, XLE, XLV, TLT y GLD), barras SIP de 15 minutos, sesión regular.
- **Diseño:** 4 ene 2016 a 31 dic 2021. **Validación:** 2022–2024. **Prueba final:** desde el 2 ene 2025, **no se descarga**.
- Ejecución con precios de barra: entrada en la apertura de la barra siguiente a la decisión y salida en la apertura o el cierre indicados.
- **Costo por lado:** la mitad del diferencial SIP del percentil 90 de cada ETF (medido en 15.576 cotizaciones de G01 v2) más 0,5 pb de deslizamiento. Va de 0,76 pb (SPY) a 2,63 pb (XLF) por lado; es más del doble de la mediana a propósito.
- Solo compras (largo o fuera). Una posición por estrategia y activo a la vez.

## 3. Estrategias (24, fijas)

Tres familias por tres filtros de régimen:

| Familia | Señal | Variantes |
|---|---|---|
| Reversión diaria por z | rendimiento del día < −k·σ20 previa; entra en la apertura siguiente y sale `d` sesiones después | k ∈ {1,5; 2}, d ∈ {1; 3} |
| Reversión RSI(2) | RSI de 2 días < 10 al cierre; mismas entradas y salidas | d ∈ {1; 3} |
| Reversión intradía | entre 10:00 y 14:00 ET, caída desde la apertura mayor que k veces el rango diario medio de 20 sesiones previas; sale al cierre | k ∈ {0,5; 0,75} |

Filtros (con información hasta la sesión previa a la entrada): **ninguno**, **tendencia** (cierre > media de 200 sesiones) y **volatilidad baja** (σ20 ≤ su mediana de 252 sesiones).

## 4. Medida y contraste

- **Exceso por operación** = rendimiento neto − rendimiento medio de mantener ese ETF en una ventana igual dentro del mismo periodo. Así no se premia a una estrategia solo por estar comprada en un mercado alcista.
- **Diseño:** Reality Check de White con max-t sobre las 24 estrategias, bootstrap estacionario por sesiones (bloques de media 5 sesiones, 2.000 réplicas, semilla 20261208). El remuestreo por sesiones respeta que varios ETF se muevan juntos el mismo día.
- **Pasan a validación:** exceso medio > 0 y p ajustado < 0,10.
- **Éxito en validación (se exigen todos):** con el mismo contraste aplicado solo a las supervivientes, p ajustado < 0,05; exceso medio > 0; rendimiento neto medio > 0.
- **Prueba final:** si sobrevive alguna, se elige **una sola** (la de mayor t en validación), se pre-registra con etiqueta propia y se prueba una vez en 2025–2026. Si no sobrevive ninguna, el periodo final sigue intacto.

## 5. Advertencias fijadas

- La RSI(2) es una regla publicada y muy conocida: si funcionó en el pasado, puede haber dejado de hacerlo después de difundirse.
- Ejecutar con precios de barra en vez de cotizaciones es una aproximación; el costo conservador la compensa en parte. Una estrategia que sobreviva se volverá a medir con cotizaciones SIP antes de la prueba final.
- Ningún resultado habilita dinero real.
