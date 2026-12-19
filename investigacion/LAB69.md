# LAB-69 · tendencia limpia y en calma (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): seguir probando tendencias que aún no se probaron. LAB-66 mostró que romper el canal con stop móvil no gana a entrar al azar. Una explicación de los traders de tendencia es que muchas rupturas son ruido: la tendencia solo paga cuando es «limpia» (avanza recto) o cuando el mercado no está agitado. Pre-registro: este archivo, los filtros en `probable/tendencia_movil.py` y `herramientas/lab69.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab69`).

## Reglas

Igual que LAB-66 (ruptura del canal de 20 o 55 sesiones, stop candelabro de 3 ATR, igual riesgo por posición, 79 activos diarios, costos por activo), pero la entrada exige además un filtro, con lo sabido al cierre:

- **eficiencia** (Kaufman): |cierre − cierre de hace N| / suma de |cambios diarios| en las N sesiones del canal ≥ 0,3.
- **r2**: el logaritmo del precio de las últimas 60 sesiones se ajusta a una recta con R² ≥ 0,5 y pendiente del mismo signo que la ruptura.
- **calma**: ATR de 20 sesiones ≤ su promedio de las últimas 100 (volatilidad por debajo de lo normal).
- **eficiencia+calma**: los dos a la vez.

8 variantes (2 canales × 4 filtros). Se elige una sola por Sharpe en 2016–2021.

## Prueba (2022–2024, una vez)

- **H1:** retorno diario neto medio de la cartera > 0. Bootstrap por bloques circulares, semilla 69, unilateral, p < 0,05.
- **H2:** gana al placebo: mismas salidas y tamaño, entradas al azar con la misma tasa y la misma parte de largos por activo (10 sorteos). p < 0,05.
- **Descriptivo:** las 8 variantes, por año, solo largos, comprar y mantener, operaciones.

## Adopción

Si H1 y H2 pasan: competidor en sombra a días. Si no: memoria de errores. En los dos casos se compara con LAB-66 (sin filtro).

## Adenda C7

Objeción: «Es LAB-66 con filtros: más variantes sobre los mismos datos». Respuesta: sí; por eso se elige una sola en 2016–2021 y 2022–2024 se usa una vez. Los umbrales (0,3; 0,5; ATR ≤ promedio) se fijan sin mirar resultados.

Objeción: «En calma hay menos rupturas y la muestra cae». Respuesta: el placebo copia la tasa de entradas, así que la comparación de H2 sigue siendo justa. Se informa el número de operaciones.

Objeción: «Undécima prueba sobre 2022–2024». Respuesta: sí; un pase solo lleva a evidencia prospectiva.
