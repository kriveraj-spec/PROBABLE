# LAB-CR1 · Manejar la operación abierta con criterio (protocolo)

Escrito el 29 de diciembre de 2026, antes de correr nada con precios reales y sin haber visto resultados de LAB-TT1 ni LAB-TT2. Rivera (29-dic, 10:48 de Lima): «no como tal poner objetivos inamovibles ni trabajar siempre con porcentajes si no con criterio y cierto riesgo […] ver analizar tratar de ver el futuro por lo menos la tendencia […] siempre pendiente con criterio».

## Por qué falló la vez anterior

En LAB-CM3, obedecer el seguimiento empeoró las cuentas (−1,5 pb por sesión). Una causa medible: la cuenta salía antes y volvía a entrar, con 9.530 movimientos contra 6.354 en «tendencia», y cada vuelta paga costo. Aquí las entradas son las mismas en todas las comparaciones y salir antes no abre nada nuevo. Así se mide solo si el juicio sirve.

## Las dos formas de tener criterio

Las entradas, el objetivo, el freno y el plazo de partida son los de la cuenta de todos los mercados (`probable/mercados.py`). En cada vela de 30 minutos ya cerrada se vuelve a mirar.

- **Criterio escrito** (`probable/criterio.py`): seis señales de sí o no (precio sobre su media, media subiendo, empuje, volumen, bajadas cada vez más altas, mercado general). Según ellas deja correr y acerca el freno, asegura la mitad, da más tiempo, sale si se da la vuelta cerca del objetivo o si hoy no entraría. Todo está en el código y no se cambia al ver resultados.
- **Criterio aprendido:** con las operaciones cerradas antes de cada trimestre, aprende cuánto suele quedar por ganar desde lo que ve (las seis señales, lo avanzado, lo devuelto desde su mejor momento y el tiempo gastado). Sale en la primera vela en que quedarse resta.

En las dos, el freno solo se acerca. Cerrar porque el gráfico deja de dar la razón sigue igual que hoy.

## Examen

Bolsa, 48 activos, velas SIP de 30 minutos, entradas de 2018 a 2021; 2016–2017 solo enseña. No se bajan años posteriores.

- **Contra el plan fijo de hoy:** operación por operación, con costos.
- **Contra leer a ciegas:** la misma regla con las señales de otra fecha (media de tres). Si a ciegas da lo mismo, lo que ayudó no fue el criterio.

Cada día vale una observación; bootstrap en bloques de 20 días, semilla 81240. El p de cada forma es el peor de las dos comparaciones; Holm sobre 2 al 5 %. Además debe mejorar en 2018–2019 y en 2020–2021 por separado.

Límite: LAB-TT2 usa estos mismos años y entradas para otra pregunta. Si las dos pasaran, no son dos pruebas independientes.

No se prueba «cambiarse a otra operación mejor»: ninguna lectura ha demostrado que sepa cuál es mejor.

## Adopción

Si una forma pasa, se propone a la cuenta simulada de todos los mercados. Si no pasa, el criterio escrito igual opina en sombra sobre cada operación abierta: escribe qué haría y por qué, sin mandar nada, y se compara con lo que pasó de verdad.

## Adenda C7

Objeción: «LAB-CM3 ya mostró que vigilar empeora». Respuesta: allí vigilar traía entradas nuevas y más costo; aquí no puede. Otra: «con precios sin memoria, cambiar la salida no crea ganancia». Cierto, y por eso la comparación a ciegas y el ensayo en 16 mundos de precios al azar, donde ninguna de las dos formas pasó.

```propuesta
{"id": "LAB-CR1", "mecanismo": "Una razón de entrada puede dejar de existir antes de tocar el freno, o seguir viva al llegar al objetivo; volver a juzgarla con lo que se ve evita devolver lo ganado y deja correr lo que tiene fuerza", "referencia": "Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets); Lopez de Prado 2018 (Advances in Financial Machine Learning)", "informacion": "precio, volumen y mercado general en velas SIP de 30 minutos mientras la operación está abierta", "frecuencia": "30 minutos", "variantes": 2, "n_esperado": 1000, "sigma": 0.003, "efecto_esperado": 0.0003}
```
