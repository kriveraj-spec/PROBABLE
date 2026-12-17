# LAB-59 · cerebro-v1: un solo cerebro que mira el gráfico y todo lo demás y decide qué hacer (protocolo)

Autor: Claude. Fecha: 2026-12-17. Pedido de Rivera (16-dic, noche): «no tanto ideas por separado, sino todo junto y que pueda tomar decisiones respecto a lo observado… respecto a los gráficos y todo ello». Pre-registro: este archivo, `probable/cerebro_integrado.py` y `herramientas/lab59.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab59`).

## Qué observa (en cada vela que cierra a :15 y :45, sin mirar el futuro)

69 cosas a la vez:

- **El gráfico de 15 min (24):** soportes y resistencias, líneas de tendencia, figuras (doble techo o suelo, HCH, triángulo, bandera, ruptura), Fibonacci, Gann, RSI, MACD, Bollinger, media de 50 y pivotes.
- **Velas y volumen (29):** cuerpo, mechas, volumen frente a la misma hora, flujo, VWAP, SPY en el día, amplitud, día de la Fed y noticias (en vivo).
- **El gráfico diario hasta ayer (11):** impulso, lo que hizo ayer, tendencia de 50 días, fuerza frente a SPY, cierre en el extremo, compresión y ruptura, régimen de volatilidad, bonos, oro, cobre y amplitud.

## Qué decide

Esperar, o apostar SUBE o BAJA a uno de cuatro plazos: **2 h**, **al cierre de hoy**, **al cierre de mañana** o **a 5 días**. Lleva una regresión bayesiana por plazo, que predice el movimiento en unidades de la volatilidad del activo. La previa es fuerte: los pesos empiezan en cero y solo crecen con evidencia repetida. Además olvida con 0,99995 por dato.

Con sus pesos medios calcula, para cada plazo, la ventaja esperada después del costo de ida y vuelta. Entra en el mejor plazo solo si esa ventaja supera el costo **y** su propia incertidumbre (convicción de 1 desvío). Si no, espera. Para arriesgar y aprender, el 10 % de las veces que iba a esperar prueba lo que sortea de su creencia (muestreo de Thompson) y lo marca como exploración. Cuando vence cada plazo, aprende del resultado. Cada decisión deja la inclinación P(sube a 2 h) y las tres cosas que más la empujaron.

## Prueba (2016–2024, se juzga 2022–2024)

- **H1:** cuando entra (exploración incluida), el neto tras costos es > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días, semilla 59, unilateral; el mayor de los dos p debe ser < 0,05.
- **H2 (los gráficos suman):** la ganancia por oportunidad y sesión (esperar = 0) del cerebro completo supera a la del mismo cerebro sin los 24 rasgos de gráficos, con p < 0,05.
- **Descriptivo:** cuánto espera, a qué plazo entra, si su convicción alta acierta más (terciles de la ventaja esperada), el diagnóstico automático (`probable/errores.py`) y lo que más pesa en cada plazo.

## Adopción

- Si H1 pasa: libro paper aparte con control, tras revisión (la cuenta paper sigue congelada).
- Pase lo que pase, entra en vivo como competidor que no opera. Arranca con lo aprendido hasta 2024 (`calibraciones/lab59_cerebro.json`), anota cada decisión, su plazo, su porqué y su resultado, sigue aprendiendo y se califica en su propio libro de plazos.

## Adenda C7

Objeción: «Juntar 69 rasgos que por separado no sirvieron no crea señal (L49–L51)». Respuesta: se acepta como lo más probable. Lo nuevo es triple: (1) puede **elegir el plazo**, y a 1–5 días el costo pesa entre 3 y 8 veces menos que a 2 h; (2) puede **esperar**, sin obligación de apostar; (3) combina, de modo que interacciones débiles pueden sumar. La previa fuerte y la regla de convicción frenan el sobreajuste.

Objeción: «Elegir entre 4 plazos y 2 direcciones es otra búsqueda múltiple». Respuesta: la elección ocurre en línea, con datos pasados, y se evalúa el resultado de las decisiones, no la mejor de las opciones. Es una sola prueba.
