# LAB-MC1 · miles de cuentas con varias operaciones a la vez: ¿cuál es el camino correcto? (protocolo)

Autor: Claude. Fecha: 2026-12-28. Escrito y subido antes de bajar los datos.

Rivera (28-dic): «no quiero que haya solo una operación… que haya miles… a ver cuál es real, por lo menos en simulación, y así se dé cuenta más o menos cuál es el camino correcto». Y: «que tenga su análisis… los porqués y su modelo predictivo del gráfico, que eso comparen».

## El problema de tener miles

Entre miles de cuentas, muchas ganan por suerte. Con precios inventados, donde no hay nada que saber, cerca de una de cada cuatro cuentas terminó ganando y la mejor parecía muy buena. Por eso aquí nunca se mira «a la mejor»: se elige con el pasado y se juzga con lo que pasa después.

## Las cuentas

- **4.000 caminos** sorteados con una semilla fija (`probable/miles.py`), US$ 1.000 cada uno. Cada camino combina: una de 38 lecturas del gráfico, seguirla o ir en contra, horario, filtro (ninguno, 4 de 7 temporalidades a favor, SPY hacia ese lado), mercados, una de 12 salidas (de 30 minutos a dos noches, con o sin stop, objetivo y stop móvil) y cuántas operaciones abre a la vez en un mismo mercado (1, 3, 6 o 10).
- **1.000 monedas**: entran al azar, con las mismas salidas, horarios, mercados y topes.
- El capital de cada operación es fijo: con todos los cupos llenos se usa el capital entero, sin préstamo. Entre dos entradas en el mismo mercado pasan al menos 15 minutos.
- Decide al cierre de una vela de 5 minutos y ejecuta en la apertura de la siguiente. Costos de siempre (`costo_ida_vuelta`), mitad al entrar y mitad al salir.
- No incluye titulares ni fechas (Fed, fin de mes): los titulares no tienen historia y las fechas ya tienen su libro.

## Los datos

Los 14 activos de las cuentas en vivo, velas SIP de 5 minutos, 2016–2024. 2025 en adelante sigue sellado. Estos años ya se miraron en otras pruebas (LAB-CM1 a CM4, PR1), así que un «pasa» aquí solo da derecho a la prueba en vivo.

## La prueba

Se aprende con 2016–2021. En 2022–2024, cada 20 sesiones se eligen las 40 cuentas (1 %) con ganancia más clara aparte de SPY (t del alfa, mínimo 100 operaciones) usando solo lo anterior, y se anota lo que hacen en las 20 siguientes. Igual con las monedas (10 de 1.000). Es el mismo procedimiento que correrá en vivo.

Bootstrap por bloques de 5 sesiones, unilateral, semilla 281226:

- **H1:** el grupo elegido gana, descontando lo que le dio SPY.
- **H2:** el grupo elegido gana dinero después de costos.
- **H3:** gana más que las monedas elegidas de la misma forma.

**Pasa solo si las tres se cumplen al 5 %.** Todo lo demás es descriptivo: por año, cuántas ganan por suerte, si abrir varias a la vez ayuda, qué salidas y qué porqués se cumplen. No se buscarán variantes si no pasa.

## El porqué

Cada lectura es un porqué con dirección. La primera vez del día que habla de un activo se anota un caso, antes de saber qué pasa: porqué, hacia dónde, cuánto espera (lo que se movió en promedio en 2016–2024 a los 30 minutos, 2 horas y cierre) y qué dice el dibujo vigente del gráfico (`probable/dibujante.py`, LAB-DB1) si ya existe. Se cumple si a las 2 horas el precio fue hacia ahí, aparte de la bolsa. Mil cuentas en la misma vela cuentan como un caso.

## Añadido el 28-dic antes de ver ningún resultado: cuentas libres

Rivera: «no le des límite de dinero… no tanto de que no lo cuide, sino que si quiere entrar, que entre». La primera corrida se canceló sin mirarla y se repite con este grupo. Las 5.000 cuentas y H1 a H3 no cambian.

- **1.000 caminos libres**, gemelos de los primeros 1.000, y **500 monedas libres**, gemelas de las primeras 500. Sin tope de operaciones ni de dinero: pueden entrar en cada vela de 5 minutos mientras su lectura lo diga, US$ 100 por entrada.
- **Cuidar el dinero:** cada entrada paga su costo y se informa cuánto dinero llegaron a tener en uso, la peor caída y lo que rinde cada dólar operado.
- **H4, aparte:** en 2022–2024, los caminos libres dejan más por dólar operado que sus gemelos con tope. Unilateral al 5 %. No cambia el veredicto de las otras tres.
- También se eligen 10 libres cada 20 sesiones (descriptivo).

## En vivo

Corre con las cuentas, en su rama, desde la primera sesión después de fusionarse. Las elegidas de la primera ronda salen de 2016–2024. Hacen falta al menos 60 sesiones para concluir algo, con las mismas tres pruebas. Nada de esto manda órdenes ni autoriza dinero.

Los caminos que sigan los dibujos se añadirán como grupo aparte, contado desde cero, cuando LAB-DB1 tenga resultado.

Arreglo del 28-dic, después de la corrida: en vivo, lo que aún no sale ya no paga la salida, y lo que durmió abierto cuenta en las abiertas y en el dinero en uso. Las ganancias, las operaciones y las pruebas H1 a H4 de la historia dan exactamente lo mismo. En los resultados, «dinero en uso» sumaba el máximo de cada día y queda como tope por arriba.

## Adenda C7

Sin objeciones pendientes.

```propuesta
{"id": "LAB-MC1", "mecanismo": "Si algún patrón de corto plazo persiste por flujos repetidos de inversionistas grandes, las cuentas que lo capturan deberían seguir ganando después de ser elegidas; la suerte no sigue", "referencia": "White 2000 (A Reality Check for Data Snooping, Econometrica); Barras, Scaillet y Wermers 2010 (False Discoveries in Mutual Fund Performance, J. Finance)", "informacion": "persistencia de 4.000 caminos intradía de hasta dos noches con varias operaciones simultáneas por mercado, elegidos cada 20 sesiones, frente a 1.000 monedas", "frecuencia": "diaria", "variantes": 1, "n_esperado": 752, "sigma": 0.001, "efecto_esperado": 0.0001}
```
