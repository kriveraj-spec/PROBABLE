# LAB-R5 · tres ideas más de Quantpedia, en años que sus autores no miraron (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «sigue… pruebe y pruebe». Sigue el método de [LAB-R4](LAB_R4.md): decide un periodo que el autor **no miró** y el suyo se muestra aparte. Pre-registro: este archivo y `herramientas/labr5.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr5`).

> **Corrección (26-dic):** C1 no es la regla del artículo. El autor calcula el RSI sobre VIXM, no sobre la bolsa. La regla correcta se prueba en [LAB-R6](LAB_R6.md).

## Las tres pruebas (una sola versión de cada una)

| id | regla | años del autor | años que deciden |
|---|---|---|---|
| C1 índice muy subido | El RSI de 6 días cruza 80 hacia arriba al cierre: vender el mercado el día siguiente. El autor compra ese día un fondo de volatilidad (VIXM), que gana si la bolsa cae; 6 días y 80 es una de sus dos mejores combinaciones | 2011–2026 | 1927–2010 |
| C2 vencimiento del petróleo | Vender el mercado en el cierre anterior al último día del contrato WTI y recomprar al cierre del día siguiente | SPY 1998–2026 | 1983–1997 (el contrato existe desde 1983) |
| C3 rotación de sectores | Cada mes, tener por igual las 3 de 10 industrias que más subieron en los 12 meses anteriores (regla de Mebane Faber) | 1928–2009 | 2010–2024 |

El autor de C1 no dice qué RSI usa: se fija el de Wilder antes de ver resultados. El calendario de C2 es la regla escrita del contrato: tercer día hábil antes del 25.

Leídas y no probadas: el IBS revisitado (ya falló en LAB-R1), vender fondos apalancados al revés y al derecho (el propio autor dice que el préstamo se come la ganancia), los diferenciales de petróleo entre fondos (el autor usó todos los años que existen) y separar valor de impulso (100 empresas por lado, fuera del alcance de una cuenta pequeña).

## Prueba

- C1 y C2: resultado − costo − lo que da el mercado en promedio en esos años. Los cortos pagan préstamo del 1 % anual.
- C3: las tres industrias − el mercado − el costo de lo que se cambia, al doble de SPY.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las tres.
- **Además hace falta:** exceso positivo en las dos mitades y neto positivo. C3, exceso positivo también contra las diez industrias por igual.
- **Barra dura:** p < 0,05/45 = 0,0011.
- Descriptivo: si el RSI alto avisa de más movimiento al día siguiente, sin decir hacia dónde.
- 2025–2026 sigue sellado.

## Límites conocidos

- C1: antes de los años setenta el índice diario arrastraba precios viejos, y eso empuja los días siguientes en la misma dirección. Juega en contra de vender tras una subida. Por eso se piden las dos mitades. Un «no pasa» no juzga al fondo VIXM, solo si la bolsa cae.
- C2 tiene unos 177 casos: solo vería un efecto de 25 pb o más por operación.
- C3 usa industrias de French, no fondos reales; el autor usó fuentes parecidas.

## Comprobado antes con precios inventados

En 12 historias al azar, C1 da −4,5 ± 1,3 pb, C2 −3,6 ± 3,5 y C3 +1,0 ± 2,7 pb por mes: la prueba no regala ganancia. El calendario reproduce los vencimientos conocidos de abril, mayo y junio de 2020.

## Adopción

Pasar Holm da vigilancia **sin órdenes**. Pasar además la barra dura y ser positivo en los años del autor permite proponerle a Rivera un libro paper. Si no pasa: memoria de errores, lección y menos confianza en la fuente.

## Adenda C7

Objeción: «LAB-4 y LAB-70 ya probaron impulso». Respuesta: LAB-4 usó fondos en pocos años y otra regla; C3 es la receta publicada y se juzga después de publicada. Objeción: «LAB-56 ya probó el RSI». Respuesta: allí era rasgo de un modelo en 2016–2024; aquí es una regla fija en 84 años. Objeción: «la mente no tiene evidencia sobre ninguna de las tres». Consultada el 25-dic: terreno nuevo, confianza baja.
