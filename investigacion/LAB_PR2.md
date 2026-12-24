# LAB-PR2 · ¿se repite la pista de la práctica en acciones nuevas, y se puede cobrar? (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera: «siempre chequeando, y siempre probando… y mejorándose también». Escrito y subido antes de bajar los datos.

## De dónde sale

LAB-PR1 no pasó. Quedó cerca en dos de diez casillas: acertar **qué activo le gana a su grupo** a una hora (+0,60 puntos, p 0,007 con umbral 0,005) y al cierre (+0,66, p 0,011), positivas en los nueve años. Con diez pruebas, dos casi aciertos pueden ser suerte. Aquí se juzgan solo esas dos, en acciones que no se habían mirado.

## Qué se hace

- **Activos:** 44 grandes del S&P 500 a fines de 2015 (lista en `herramientas/labpr2.py`), escritas de memoria sin mirar rendimientos. Ninguna estaba en LAB-PR1 ni en LAB-CM. El grupo son ellas mismas; SPY entra solo como medida del mercado.
- **Método:** `probable/practica.py` tal como corrió en LAB-PR1, sin tocar nada, empezando de cero en 2016.
- **Juicio:** 2017–2024 (2025 en adelante, sellado). Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226.

## Pruebas (Holm al 5 % sobre las tres)

- **H1:** a una hora acierta más que decir siempre lo mismo.
- **H2:** al cierre acierta más que decir siempre lo mismo.
- **H3, cobrarlo:** cada día a las 10:30 compra las 5 con más probabilidad de ganarle al grupo y vende en corto las 5 con menos, hasta el cierre. El neto por operación, con 5 pb de ida y vuelta, es mayor que 0.

Si H1 o H2 pasan y H3 no, hay una lectura cierta pero demasiado pequeña para pagar el costo: sirve para elegir entre operaciones que igual se harían, no para operar sola. Nada de esto autoriza órdenes ni dinero.

## Adenda C7

Objeción: «los días son los mismos de LAB-PR1». Respuesta: cierto; lo nuevo son las acciones, y la pregunta quita el movimiento común del grupo. Los sectores pueden dar algo de parecido, así que repetir aquí es una prueba más débil que años nuevos. La práctica en vivo dará esos.

Objeción: «la lista de hoy olvida a las que desaparecieron». Respuesta: se eligieron por su tamaño de 2015; faltan las que cambiaron de símbolo o fueron compradas. Se compara dentro del grupo, lo que reduce ese sesgo sin quitarlo.

```propuesta
{"id": "LAB-PR2", "mecanismo": "Las órdenes grandes en una acción se reparten en horas y su precio se corrige frente al grupo con demora", "referencia": "Heston, Korajczyk y Sadka 2010 (Intraday patterns in the cross-section of stock returns, J. Finance)", "informacion": "velas de 30 minutos y diarias de 44 acciones no usadas antes, con el método de LAB-PR1 congelado", "frecuencia": "intradía", "variantes": 3, "n_esperado": 2012, "sigma": 0.066, "efecto_esperado": 0.006}
```
