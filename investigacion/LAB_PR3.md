# LAB-PR3 · ¿gana PROBABLE si opera solo donde está segura? (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera: «solo donde esté segura, pero igual pruebe y pruebe». Escrito y subido antes de bajar los datos.

## De dónde sale

LAB-PR2 pasó en lo que sabe: acierta más que al azar qué acción le gana a su grupo hasta el cierre (+1,17 puntos). No pasó en lo que cobra: deja 1,2 pb por operación y cuesta 5. Hay dos causas que se pueden atacar sin inventar otra señal:

1. Eran empresas grandes y tranquilas. El mismo acierto en acciones que se mueven el doble vale el doble.
2. Aprendía el **signo** y no el **tamaño**. Acertar muchas veces movimientos chicos y fallar los grandes no paga.

## Qué se hace

- **Activos:** 54 acciones movidas y muy negociadas a fines de 2015 (lista en `herramientas/labpr3.py`), escritas de memoria sin mirar rendimientos. Ninguna está en la práctica. Nueve o más ya no cotizan (Celgene, Anadarko, Noble, Xilinx, Alexion, Twitter, Activision, Concho, Pioneer…): se incluyen para no quedarse solo con las que sobrevivieron. El grupo son ellas mismas; SPY solo mide el mercado.
- **Lo que mira:** los 86 rasgos de `probable/practica.py`, sin cambios, a las 10:30, 12:30 y 14:30.
- **Lo que aprende:** cuánto le ganará cada acción a su grupo hasta el cierre, medido en su propio movimiento habitual y recortado a ±3. Mismo modelo, misma duda y mismo olvido que la práctica; aprende solo de sesiones ya terminadas y empieza de cero en 2016.
- **Cuándo opera:** en cada momento compra hasta 5 de las que espera que ganen más de 8 pb y vende en corto hasta 5 de las que espera que pierdan más de 8, tantas de un lado como del otro, hasta el cierre. Si no hay de las dos, espera.
- **Costo:** 8 pb de ida y vuelta por operación. Son más movidas que las de LAB-PR2 (5 pb) y su diferencia entre compra y venta es mayor.
- **Juicio:** 2017–2024 (2025 en adelante, sellado). Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226.

## Pruebas (Holm al 5 % sobre las tres)

- **H1, repetir:** el método de LAB-PR1 congelado acierta al cierre qué acción le gana a su grupo más que decir siempre lo mismo.
- **H2, cobrar:** la regla «solo si espera más que el costo» deja más de 0 por operación tras costos.
- **H3, esperar sirve:** esa regla rinde más por operación que operar siempre 5 y 5 los mismos días.

Con menos de 100 sesiones operadas, H2 y H3 no se juzgan y cuentan como no pasadas. La tabla por umbral (0, 4, 8, 12 y 16 pb) es descriptiva: no se elegirá el mejor después de verla.

Si H2 pasa, entra en sombra a la práctica diaria y se mide en vivo. No autoriza órdenes ni dinero. Si no pasa, la lectura de gráficos en horas queda como ayuda para escoger entre compras que igual se harían, y se deja de buscar cómo cobrarla sola.

**Corrección del 25-dic, después de la primera corrida.** El protocolo pide ganancia *por operación* y el código promediaba primero cada sesión, así que una operación de un día tranquilo pesaba más que una de un día con muchas; además, los bloques juntaban sesiones operadas separadas por semanas. Lo halló la revisión de Codex. Ahora cada operación pesa igual y los bloques son de sesiones seguidas del calendario. No cambian los activos, el modelo, el umbral ni el costo. La primera corrida daba −14,1 pb por sesión operada (p 0,79) en H2 y −4,4 (p 0,62) en H3; el informe conserva la media por sesión en una columna.

## Adenda C7

Objeción: «los días son los mismos de LAB-PR1 y PR2». Respuesta: cierto. Lo nuevo son las acciones y lo que se aprende. La pregunta quita el movimiento común del grupo, pero sectores enteros (aerolíneas, petróleo, chips) sí se mueven juntos; el bootstrap por sesión lo recoge. Si pasa, faltan años nuevos: los da la práctica en vivo.

Objeción: «vender en corto acciones movidas puede costar más que 8 pb». Respuesta: cierto en días de pánico. Son de las más negociadas y se cierran el mismo día, sin préstamo de noche. Si solo pasa por poco, se tomará como no cobrable.

```propuesta
{"id": "LAB-PR3", "mecanismo": "Las órdenes grandes en una acción se reparten en horas y su precio se corrige frente al grupo con demora; en acciones movidas esa corrección es mayor que el costo", "referencia": "Heston, Korajczyk y Sadka 2010 (Intraday patterns in the cross-section of stock returns, J. Finance)", "informacion": "velas de 30 minutos y diarias de 54 acciones movidas no usadas antes, con los rasgos de LAB-PR1 y aprendiendo el tamaño", "frecuencia": "intradía", "variantes": 3, "n_esperado": 2012, "sigma": 0.006, "efecto_esperado": 0.0005}
```
