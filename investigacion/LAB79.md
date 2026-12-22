# LAB-79 · aprender cuándo apostar y cuándo abstenerse (protocolo)

Autor: Claude. Fecha: 2026-12-22. Rivera (22-dic): «necesito que suba ese porcentaje de acierto… que PROBABLE tenga el objetivo de subir ese porcentaje» y «que persiga el objetivo de alzar la probabilidad cada vez más». LAB-78 mostró que ninguna regla de gráficos acierta más que «siempre sube» si apuesta todos los días. Aquí la pregunta es otra: ¿hay días en que el acierto es predeciblemente mayor y conviene apostar solo esos? Pre-registro: este archivo y `herramientas/lab79.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab79`).

## Regla

- 79 activos, barras diarias SIP ajustadas 2016–2024 (`lab65.barras`); 2025–2026 sellado.
- Rasgos al cierre de t: 17 de `probable.dias` (impulso, reversión, volumen, régimen de volatilidad, amplitud del mercado, SPY), las 24 estrategias de `probable.estrategias_diarias` y el día de la semana.
- Objetivo: que el activo suba de cierre t a cierre t+1.
- Modelo: `HistGradientBoostingClassifier` (200 árboles, 15 hojas, hoja mínima 2.000, L2 1, semilla 20261222). **Reentreno anual ciego:** para predecir el año Y se entrena solo con años < Y (sin el último día del año anterior, cuyo resultado cae en Y).
- Apuesta: sube si P > 0,5 + u, baja si P < 0,5 − u, si no se abstiene. u ∈ {0; 1; 2; 3; 4; 5; 6; 8; 10 %}.
- **Elección (2018–2021):** el u con más «puntos de acierto extra» con cobertura ≥ 2 % de las oportunidades.
- **Verificación (2022–2024, una vez).**

## Prueba

- «Acierto esperado» de cada apuesta = lo que acierta apostar ese mismo lado todos los días del tramo (tasa de días que suben, o su complemento). Así no cuenta como mérito elegir días de un año alcista.
- **H1 (acierto, el objetivo de Rivera):** en 2022–2024, acierto > 50 % y media de (acierto − esperado) > 0 con p < 0,05 por permutación de signos por mes (`lab76.permutacion`).
- **H2 (dinero):** neto por apuesta (costo de ida y vuelta `lab39.costo` cada apuesta, conservador) > 0 con p < 0,05.

## Adopción

- H1 y H2: entra a la corrida diaria en sombra y a la liga; libro paper pequeño con placebo tras 20 sesiones.
- Solo H1: entra a la corrida diaria en sombra como «medidor de confianza» (sube el acierto pero no paga el costo); no opera.
- Ninguna: memoria de errores.

## Adenda C7

Objeción: «Elegir el umbral con el mismo modelo es sobreajuste». Respuesta: el umbral se elige con 2018–2021 y se verifica una vez; el modelo nunca ve el año que predice.

Objeción: «Un acierto alto en pocas apuestas puede ser suerte». Respuesta: cobertura mínima 2 % (miles de apuestas por año) y permutación por mes, que respeta que los activos se mueven juntos.

Objeción: «Ya se probó abstenerse (LAB-60, LAB-61) y nunca entró». Respuesta: aquellos exigían que la ventaja en pb fuera segura y no apostaron nunca; aquí la meta medida es el acierto, con un umbral elegido de antemano, y se informa igual el dinero.
