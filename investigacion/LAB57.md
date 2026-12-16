# LAB-57 · explorador-v1: PROBABLE arriesga probando ideas nuevas y aprende de todas (protocolo)

Autor: Claude. Fecha: 2026-12-16. Pedido de Rivera (16-dic): «que sea PROBABLE el que arriesgue bastante, o sea que siempre pruebe nuevas cosas, pero aprendiendo, aprendiendo de todo; sigue innovando». Pre-registro: este archivo, `probable/explorador.py` y `herramientas/lab57.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab57`).

## Qué es

Un aprendiz distinto del autoaprendiz (LAB-54/55). No ajusta una sola fórmula. Lleva una lista de **ideas** que dan sube o baja:

- siempre sube y siempre baja;
- seguir o ir contra cada uno de los 44 rasgos de velas, volumen, mercado, noticias y gráficos (LAB-54 y LAB-56);
- 40 **mezclas** de dos rasgos al azar, que votan solo cuando los dos están de acuerdo.

Para cada idea guarda una creencia Beta sobre su tasa de acierto, con olvido de 0,999 por ventana vencida. En cada decisión hace **muestreo de Thompson**: sortea un acierto posible para cada idea que opina y vota con la más alta. Una idea poco probada tiene una creencia ancha, así que a veces sale ganadora. Eso es arriesgar. Una idea que acierta sale cada vez más. Eso es aprender. Al vencer cada ventana aprenden **todas** las ideas que opinaron, no solo la elegida. Al empezar cada sesión se descartan las mezclas con al menos 150 datos efectivos y acierto esperado < 50 %, y se crean mezclas nuevas al azar hasta volver a 40. Los sorteos dependen de la semilla 57, el activo y la hora: repetir una corrida da los mismos votos.

## Prueba (2016–2024, se juzga 2022–2024)

- Recorre las decisiones de 16 activos (velas que cierran a :15 y :45, como el autoaprendiz) en orden de reloj, sin ver el resultado antes de que venza.
- **H1:** cuando vota, el rendimiento supera a comprar siempre en las mismas ventanas **y** es neto de costos > 0. Se mide en 2022–2024 con bootstrap por días (semilla 57, unilateral) y el mayor de los dos p debe ser < 0,05. Es una sola prueba.
- **Descriptivo:** por año, por nivel de confianza (acierto esperado de la idea elegida), ideas más usadas y lo que cree al cierre de 2024.

## Adopción

- **Entra a la liga en vivo desde el 17-dic pase lo que pase**, igual que el chartista, porque Rivera pidió que arriesgue y aprenda en el día a día. Arranca con lo aprendido hasta 2024 (`calibraciones/lab57_explorador.json`) si la corrida lo deja; si no, desde cero. Cada voto guarda la idea usada. El informe `coordinacion/Autoaprendiz.md` muestra qué ideas cree buenas y cómo le va a cada una.
- No toca la cuenta paper. Para llegar a un libro paper se necesita el criterio de la liga (≥ 40 sesiones, ≥ 200 apuestas, neto > 0 y sobre la deriva con p < 0,05) y una revisión pre-registrada.

## Adenda C7

Objeción: «LAB-49 ya probó aprendices en línea (Hedge, logístico) y solo aprendieron la deriva». Respuesta: se acepta. Lo más probable es que el explorador acabe prefiriendo «siempre sube» o sus parientes. Lo nuevo es que explora a propósito y renueva sus ideas. Si alguna regla simple empieza a funcionar en vivo (régimen nuevo), la encontrará antes que un aprendiz que solo explota.

Objeción: «Explorar es elegir al azar: pierde costos». Respuesta: sí, en la liga cada voto paga el costo de ida y vuelta, así que la exploración cuesta y se ve en el neto. Por eso no opera dinero: arriesga solo en la liga.
