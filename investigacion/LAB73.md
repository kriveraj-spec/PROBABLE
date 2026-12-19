# LAB-73 · «hasta dónde toca»: figuras con objetivo y stop (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic), con un dibujo propio: una línea bajista sobre los máximos, la ruptura, una línea de subida y el punto «hasta dónde toca». Luego: «no solo eso, todo lo que podría ser… que todo sea parte del análisis que le meterá PROBABLE». Hasta ahora las figuras se midieron como rasgos de dirección a un plazo fijo (LAB-56, 15 min). Aquí cada figura se opera **como se dibuja a mano**: entrada, objetivo proyectado y stop, y se mide cuántas veces llega al objetivo antes que al stop. Pre-registro: este archivo, `probable/lineas.py` y `herramientas/lab73.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab73`).

## Figuras (fijadas aquí, sin variantes)

Máximos y mínimos locales: 3 velas a cada lado, ya cerradas. ATR de 14 velas. Se buscan figuras en las últimas 60 velas.

1. **Línea de tendencia rota.** Línea bajista por los 2 últimos máximos que bajan (≥ 5 velas de separación). Si el cierre la cruza hacia arriba: compra; objetivo = altura de la caída desde la línea (movimiento medido); stop = mínimo desde el segundo máximo. Al revés con la línea alcista de mínimos.
2. **Soporte/resistencia.** Dos máximos (mínimos) a ≤ 0,3 ATR. Ruptura al cierre: objetivo = altura del rango proyectada; stop = extremo de las últimas 5 velas.
3. **Canal.** Toca la línea alcista de mínimos (≤ 0,1 ATR) y cierra arriba: compra; objetivo = la paralela por el máximo del tramo; stop = 0,5 ATR bajo la línea. Al revés en canal bajista.
4. **Fibonacci.** Tras un impulso de ≥ 3 ATR, retrocede al 61,8 % y cierra de vuelta: objetivo = el extremo del impulso; stop = 78,6 %.
5. **Doble suelo/techo.** Dos mínimos (máximos) a ≤ 0,3 ATR y ruptura del cuello: objetivo = altura de la figura; stop = el suelo (techo).
6. **Bandera.** Asta de ≥ 4 ATR en ≤ 10 velas, pausa de ≤ 20 velas con rango ≤ la mitad del asta, ruptura de la pausa: objetivo = asta proyectada; stop = el otro lado de la pausa.
7. **VWAP (solo intradía).** Día con tendencia (≥ 25 de las últimas 30 velas del mismo lado del VWAP), toca el VWAP y cierra del lado de la tendencia: objetivo = máximo (mínimo) del día; stop = 1 ATR al otro lado del VWAP.

## Plazos, datos y ejecución

- **1 minuto** y **5 minutos** (agregadas): velas SIP 2016–2024 de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD; figuras dentro de cada sesión; salida a más tardar al cierre.
- **Diario**: 79 activos (LAB-65), salida a más tardar a las 20 sesiones.
- Entrada en la apertura de la vela siguiente; si el hueco ya pasó el objetivo o el stop, no se entra. Si objetivo y stop caen en la misma vela, cuenta el stop. Costos de cada activo (ETF spread medido; acciones medio tick; 1 pb de deslizamiento por lado; diario `lab39.costo`).
- **Placebo:** por cada operación, 10 entradas al azar en la misma serie (mismo día intradía, mismo activo en diario) con la misma dirección y el mismo objetivo y stop en %. Así se separa «la figura sabe adónde va» de «el objetivo y el stop solos».
- 2025–2026 sellado.

## Prueba (2022–2024, una vez)

Para cada plazo × figura con ≥ 100 operaciones en 2022–2024 (hasta 20 pruebas): neto medio > 0 **y** neto − placebo > 0, cada uno con bootstrap por bloques de la media diaria (semilla 73); p = el mayor de los dos. Holm sobre todas al 5 %. Además el neto de 2016–2021 debe ser > 0.

Descriptivo: % que llega al objetivo, % que toca el stop, % necesario para no perder con esa relación objetivo/stop, bruto, y en 1 min el subgrupo con volumen alto en la señal (> 1,5 × lo normal para ese minuto).

## Adopción

Lo que pase entra al cerebro como «figura con objetivo» y en sombra en vivo con velas IEX (decisión con hora vista), con el objetivo y el stop visibles en el informe. Noticias: no hay historial gratis, así que no se prueban aquí; el lector de titulares sigue compitiendo en vivo. Lo que no pase va a la memoria de errores.

## Adenda C7

Objeción: «Las reglas de cada figura son una de muchas formas de dibujarla». Respuesta: sí; se fijan una vez, con los valores de manual, sin probar variantes, y el placebo mide si la figura aporta algo sobre el objetivo y el stop solos.

Objeción: «20 pruebas». Respuesta: Holm sobre las 20 y condición de 2016–2021.

Objeción: «Stop primero si los dos caen en la misma vela es pesimista». Respuesta: a propósito; en 1 minuto no se sabe qué tocó antes, y en vivo pasa lo mismo con el retraso.

Objeción: «LAB-56 ya probó figuras». Respuesta: allí eran rasgos de dirección a 15 min fijos; aquí se mide la operación completa con objetivo y stop, en 1 min, 5 min y diario.
