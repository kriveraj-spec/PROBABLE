# LAB-MM8 · ¿bajan las acciones con más apuestas en contra? (protocolo)

Autor: Claude. Fecha: 2026-12-28. Vender en corto es apostar a que una acción baja: se pide prestada, se vende y se recompra después. Hong, Li, Ni, Scheinkman y Yan (*Days to Cover and Stock Returns*, NBER 21166, 2015) dividen las acciones vendidas en corto y aún sin recomprar entre las que se negocian en un día normal. Son los «días para cubrir». De 1988 a 2012, comprar el 10 % con menos días y vender el 10 % con más ganó 1,2 % al mes con todas las acciones pesando igual, antes de costos. Con las grandes pesando más, el efecto fue menor. Pre-registro: este archivo, `herramientas/labmm8.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

LAB-63 probó otra cosa: el volumen vendido en corto cada día, en 16 activos. Casi todo eso es trabajo de intermediarios. Aquí se miran posiciones que siguen abiertas, en unas 1.000 empresas.

- **Dato:** el archivo que FINRA publica dos veces al mes. Trae las acciones que cotizan en bolsa desde junio de 2021. Son años posteriores al artículo. 2025–2026 sigue sellado.
- **Cuándo se sabe:** FINRA publica al séptimo día hábil después de la fecha del informe. Se entra al cierre del octavo y se sale al cierre en que se entra con el informe siguiente, unas dos semanas después.
- **Acciones:** empresas de NYSE, Nasdaq y AMEX, sin fondos, con volumen medio de 200.000 acciones o más y precio de US$ 5 o más. Quedan las 1.000 con más dólares negociados en esa fecha. La lista sale del archivo de cada fecha, así que incluye las que después desaparecieron.
- **Grupos:** las 100 con menos días para cubrir y las 100 con más, con el mismo peso.
- **Costo:** 5 pb por cada lado que se opera de verdad al cambiar la lista, y 3 % anual de préstamo sobre lo vendido en corto. Los dos números son supuestos.

| prueba | qué hace cada dos semanas |
|---|---|
| P1 | compra las 100 menos apostadas en contra y vende las 100 más |
| P2 | solo compra las 100 menos apostadas en contra, y se compara con la media de las 1.000 |

P2 está porque una cuenta pequeña no puede vender en corto.

- **Pasa cada una si:** p por permutación de signos por mes con Holm al 5 % sobre las dos, ganancia neta y las dos mitades positivas (junio de 2021–2022 y 2023–2024).
- **Lectura:** «sirve para seguir» si pasa alguna. «Existe, pero no paga el costo» si ninguna pasa y alguna gana antes de costos con p < 0,025 y las dos mitades positivas. «No concluyente» si el tamaño publicado (unos 55 pb por periodo) cabe en el margen de error del 95 % de P1 antes de costos. «No» en otro caso.
- **Datos completos:** tienen que estar todos los informes, con 800 acciones o más cada uno. La acción que no tiene precio al entrar queda fuera, porque ese día ya se sabe que no cotiza. La que deja de cotizar con la posición abierta vale su último precio. Se informa cuántas son.
- **Controles, no deciden:** P1 descontando cuánto se mueve con la media, y las más apostadas en contra frente a la media.

## Qué tamaño se puede ver

Son unos 84 periodos. Con una dispersión supuesta de 250 pb, el error es de 27 pb. Si el efecto siguiera del tamaño publicado, los costos dejarían unos 38 pb y P1 lo vería solo unas 3 de cada 10 veces. Es poca potencia y se sabe antes de correr. Por eso existe la lectura «no concluyente», y un «no pasa» no demuestra que el efecto haya muerto.

## Antes de correr

Se lanza un sondeo que mira columnas, número de empresas y si hay precio el día del informe. No calcula rendimientos. Si obliga a corregir la lectura del archivo, el cambio se sube antes de la corrida.

El primer sondeo encontró dos fallos y no mostró rendimientos. Faltaba el mercado `SC`, que son las empresas más chicas de Nasdaq. Y se colaban algunos fondos, porque FINRA corta los nombres a 30 letras. Los dos se corrigieron antes de la corrida, y un segundo sondeo revisa seis fechas. Los fondos se quitan por el nombre, así que puede quedar alguno suelto.

## Qué cambia

- **Sirve para seguir:** primero un ataque aparte (LAB-MM8B) con costo y préstamo dobles, sin las 100 más pequeñas y entrando un día después. Solo si aguanta se propone seguirlo en vivo, sin órdenes.
- **Otro resultado:** se anota la lección. No se prueban otros cortes con estos años.

## Adenda C7

Objeción: «El préstamo de las acciones más vendidas en corto cuesta mucho más que 3 %». Respuesta: cierto para algunas, y P1 saldría peor. En las 1.000 más negociadas suele ser barato, pero no hay dato gratuito para comprobarlo. P2 no usa préstamo.

Objeción: «2021–2024 incluye subidas violentas de acciones muy vendidas en corto». Respuesta: cierto. Es parte del riesgo real de la idea y no se quita. El peor periodo se informa.
