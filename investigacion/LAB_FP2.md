# LAB-FP2 · ¿el footprint de SPY, QQQ y NVDA anticipa algo? (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «sigue con las cosas en lo q estaban… pero igual pruebe y pruebe ps». LAB-FP1 midió Bitcoin y Ether y no pasó en dirección. En acciones no se había medido, y PROBABLE ya las lee en vivo desde el 24-dic. Pre-registro: este archivo, `probable/footprint.py`, `herramientas/operaciones.py` y `herramientas/labfp2.py` se suben a la rama antes de mirar cualquier resultado.

**Qué es nuevo.** Otro mercado, con horario, subastas y participantes distintos, y con el lado estimado (regla del tick) en vez de exacto. Es la misma lectura que ya corre en vivo.

## Diseño fijo

- **Datos:** operaciones SIP de Alpaca de SPY, QQQ y NVDA en velas de 15 minutos. Solo sesiones completas. 2025 en adelante sigue sellado.
- **Muestra:** 300 sesiones de 2016–2021 y 300 de 2022–2024, repartidas por igual en el calendario. Las fija `muestra()` sin mirar precios. Bajar todas las sesiones tomaría días y la clave se comparte con la cuenta de práctica.
- **Aprende** en 2016–2021 una sola vez; **se juzga** en 2022–2024 una sola vez. Un solo modelo para los tres activos.
- **Dos modelos anidados** (la misma regresión de LAB-FP1): solo precio y volumen (10 rasgos) y lo mismo más 13 lecturas del footprint.
- Predice en las velas 4 a 21 de cada sesión y nunca cruza de un día a otro. El alto del nivel sale de la sesión anterior y el umbral de «operación grande», de los primeros 45 minutos.

## Prueba

- **H1:** el footprint reduce el error al predecir el movimiento de los próximos 15 minutos.
- **H2:** lo mismo para la próxima hora.
- **H3:** gana después de 3 pb de ida y vuelta, entrando **una vela tarde** y saliendo una hora después. El dato gratuito llega 16 minutos tarde: esto es lo que de verdad se podría operar.
- **H4:** reduce el error al predecir cuánto se moverá el precio en la próxima hora (rango, no dirección). La base ya incluye el rango normal de esa hora del día y el número de operaciones.
- Cada sesión vale una observación. Bootstrap por bloques de 5, semilla 81225, unilateral, Holm sobre 4 al 5 %.
- Los patrones clásicos y los costes de 1 y 5 pb son descriptivos: no cambian el veredicto.

Comprobado antes con datos inventados: con azar no pasa; con un efecto plantado, sí. Las pruebas también cambian el futuro y verifican que ninguna lectura se mueva.

## Adopción (solo en sombra; no opera ni toca lo que corre en vivo)

- H3 pasa: se propone una vigilancia en sombra con su propio protocolo. Nunca órdenes por este estudio.
- H1 o H2 pasan y H3 no: hay información, pero no se puede cobrar con datos gratis. Describe y no vota.
- H4 pasa con al menos 1 % de mejora: candidato para el rango de 2 horas, con otra prueba frente al pronóstico que ya corre. Con menos, se queda como descripción.
- Ninguna pasa: PROBABLE lo dice cuando cuente el footprint de una acción.

## Límites conocidos

- La regla del tick coincidió con la regla de cotizaciones en 79 % de las operaciones de una muestra corta. Un lado mal puesto borra parte de la señal: un «no pasa» vale para esta lectura, no para datos con el lado exacto.
- Tres activos muy líquidos. No dice nada de acciones pequeñas.
- El sondeo previo solo mide cuántos pedidos y minutos cuesta una sesión. No calcula ningún resultado.

## Corrección posterior (26-dic, después de ver el resultado)

Codex señaló que H3 entra 15 minutos después de cerrar la vela y el dato gratuito llega a los 16: usa un precio de un minuto antes de poder ver la lectura. El error favorece a la prueba, así que su «no pasa» se mantiene y la tabla de hipótesis no se rehace. Se añade como descripción la entrada dos velas tarde, que sí es posible.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: esa potencia corresponde a H3, la prueba con dinero. H1, H2 y H4 comparan errores sobre unas 16.000 velas juzgadas. Un «no pasa» en H3 se leerá como «no paga los costes de forma demostrable», no como «no existe».

```propuesta
{"id": "LAB-FP2", "mecanismo": "Quien necesita comprar o vender mucho reparte sus órdenes durante horas y deja un desequilibrio persistente entre compras y ventas agresivas; quien provee liquidez exige compensación por absorberlo, lo que puede continuar o revertir el precio a corto plazo", "referencia": "Chordia y Subrahmanyam 2004 (Order imbalance and individual stock returns, J. Financial Economics); Lee y Ready 1991 (Inferring trade direction, J. of Finance)", "informacion": "volumen de compra y de venta agresiva por nivel de precio (footprint) de SPY, QQQ y NVDA, lado estimado", "frecuencia": "intradía (15 min a 1 hora)", "variantes": 4, "n_esperado": 300, "sigma": 20.0, "efecto_esperado": 2.0}
```
