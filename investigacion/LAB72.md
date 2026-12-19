# LAB-72 · gráficos a 1 minuto, operaciones de minutos (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): «algo a corto plazo directamente con los gráficos, chequear en ese momento y ver en minutos cómo puede tirar… ya, minutos como tal». Hasta ahora lo más corto que se probó fue 15 minutos (LAB-26, 40, 56, 67, 68). Aquí se baja a velas de 1 minuto. Segundos no: con datos gratis no hay ticks y el vivo IEX tiene ~2 % del volumen. Pre-registro: este archivo, `probable/minutos.py` y `herramientas/lab72.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab72`).

## Datos y ejecución

- Velas de 1 minuto SIP ajustadas, sesión regular, 2016–2024, de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA y AMD (muy líquidos). 2025–2026 sellado.
- Se decide al cierre de la vela k con velas cerradas; se entra en la **apertura de k+1** y se sale al **cierre de k+h**, h = 1, 5 o 15 minutos, siempre dentro de la sesión. Se decide desde el minuto 30 (10:00).
- Costos: ETF con su medio spread medido; acciones medio tick ($0,005) sobre el precio, mínimo 0,3 pb; más 1 pb de deslizamiento por lado.

## Rasgos (17, de gráfico y volumen)

Impulso en desvíos (1, 5, 15, 30 min), distancia a VWAP, ruptura del máximo/mínimo de 30 min, RSI 14, Bollinger 20, EMA 9 vs 21, volumen relativo al mismo minuto de los 20 días previos, flujo (cierre dentro de la vela × volumen), cuerpo y mechas de la vela, distancia a la apertura, posición en el rango del día, minuto del día.

## Hipótesis (Holm sobre 2)

- **H1 · reglas clásicas.** 10 reglas fijadas aquí (ruptura de 30 min sigue; cruce de VWAP sigue; impulso de 5 min > 2σ sigue; vela extrema > 3σ revierte; RSI > 80 / < 20 revierte; fuera de Bollinger revierte; cruce EMA 9/21 sigue; volumen ×3 con vela fuerte sigue; envolvente con volumen sigue; martillo en el mínimo del día / estrella en el máximo) × 3 plazos = 30. Se elige **una** por neto medio por operación en 2016–2021 (≥ 1.000 operaciones). Juicio 2022–2024: media diaria del neto por operación > 0, bootstrap por bloques (semilla 72).
- **H2 · modelo que junta todo.** Árbol de gradiente (HistGradientBoosting, sklearn) con los 17 rasgos, entrenado en 2016–2019 para predecir el movimiento siguiente en desvíos. Opera solo cuando |predicción| supera su cuantil 99 % de 2020–2021; el plazo (1, 5 o 15) se elige por neto en 2020–2021. Juicio 2022–2024 igual que H1.
- Cada una necesita además ≥ 200 operaciones en 2022–2024.

## Adopción

Si alguna pasa: competidor en sombra en vivo con velas IEX de 1 minuto (decisión con hora vista, nota «ideal» y «real»), sin tocar la cuenta paper. Si no: memoria de errores y lección.

## Adenda C7

Objeción: «Con costos de ~2–3 pb ida y vuelta y movimientos de 1 minuto de ~3–5 pb, nada puede pasar». Respuesta: es justo lo que se mide; se informa también el bruto para saber si hay dirección antes de costos.

Objeción: «30 reglas: alguna saldrá bien en 2016–21 por suerte». Respuesta: se elige una sola y 2022–24 se usa una vez.

Objeción: «El modelo puede sobreajustar». Respuesta: entrena 2016–19, calibra umbral y plazo en 2020–21 y se juzga en 2022–24, años que no vio.

Objeción: «Las operaciones se solapan (una señal cada minuto)». Respuesta: la prueba usa la media diaria y bootstrap por bloques de días, no cada operación como independiente.
