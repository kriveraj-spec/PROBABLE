# LAB-FP1 · ¿leer el footprint anticipa algo? (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic): que PROBABLE «sepa cómo hacer gráficos footprint, analizarlos, convertir y saber todo». Antes de que sus lecturas pesen en una decisión se mide qué anticipan. Pre-registro: este archivo, `probable/footprint.py`, `herramientas/operaciones.py` y `herramientas/labfp1.py` se suben a la rama del PR antes de la primera corrida.

**Qué es nuevo.** Los laboratorios anteriores usaron velas: precio y volumen total. El footprint separa, en cada precio, el volumen de quien compró con apuro y el de quien vendió con apuro. Eso no se puede sacar de las velas.

## Diseño fijo

- **Datos:** todas las operaciones de BTCUSDT y ETHUSDT al contado en Binance (archivos públicos diarios, con el lado agresor exacto). 2019–2024. 2025 en adelante sellado. Las operaciones no se guardan ni se publican.
- **Velas** de 15 minutos. El alto de cada nivel y el umbral de «operación grande» (el 1 % mayor) salen del día anterior.
- **Dos modelos anidados** (regresión lineal con penalización fija): solo precio y volumen (10 rasgos) y lo mismo más 14 lecturas del footprint (delta, delta acumulado de 1 y 4 horas, vuelta del delta, absorción, desequilibrios, zonas apiladas, divergencia, punto de control, subasta sin terminar, operaciones grandes).
- **Aprende** en 2019–2021 una sola vez; **se juzga** en 2022–2024 una sola vez. No hay variantes que elegir.

## Prueba

- **H1:** el footprint reduce el error al predecir el movimiento de los próximos 15 minutos.
- **H2:** lo mismo para la próxima hora.
- **H3:** entrar una hora cuando el movimiento esperado supera el coste deja ganancia después de 20 pb de ida y vuelta (comisión básica de Binance; en Alpaca son unos 50 pb).
- **H4:** el footprint reduce el error al predecir cuánto se moverá el precio en la próxima hora (rango, no dirección).
- Cada día vale una observación. Bootstrap por bloques de 10 días, semilla 81224, unilateral, Holm sobre 4 al 5 %.
- Los seis patrones clásicos se miden uno por uno contra velas con el mismo movimiento de precio y sin el patrón. Es descriptivo: no cambia el veredicto.

Comprobado antes con datos inventados: si el lado de las operaciones es azar, no pasa ninguna; si se planta un efecto, lo encuentra.

## Adopción (solo en sombra; no opera ni toca lo que corre en vivo)

- H1 o H2 pasan y H3 no: el footprint tiene información, pero no paga los costes. Se muestra como descripción y no vota.
- H3 pasa: se propone una vigilancia en sombra con su propio protocolo. Nunca órdenes por este estudio.
- H4 pasa: candidato para mejorar los rangos, con otra prueba frente al pronóstico que ya corre.
- Ninguna pasa: PROBABLE lo dibuja y lo explica, y dice que no anticipa.

## Límites conocidos

- Binance no es todo el mercado de Bitcoin, y su BTCUSDT no cobró comisión entre julio de 2022 y marzo de 2023: ese volumen está inflado. Por eso las lecturas son proporciones.
- Lo que se aprenda en cripto no vale solo por eso para acciones. En SPY el lado se estima con la regla del tick, que en una muestra de cinco minutos coincidió con la regla de cotizaciones en 79 % de las operaciones.
- Los datos de Binance Vision son de uso personal y no comercial (CC BY-NC-SA 4.0). Si algún día se vende PROBABLE, esta parte necesita otra fuente o una licencia.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: la potencia declarada corresponde a la prueba con dinero (H3), la más exigente. H1, H2 y H4 comparan errores sobre más de 200.000 velas. Un «no pasa» en H3 se leerá como «no paga los costes de forma demostrable».

```propuesta
{"id": "LAB-FP1", "mecanismo": "Quien necesita comprar o vender mucho reparte sus órdenes durante horas y deja un desequilibrio persistente entre compras y ventas agresivas; quien provee liquidez exige compensación por absorberlo, lo que puede continuar o revertir el precio a corto plazo", "referencia": "Chordia y Subrahmanyam 2004 (Order imbalance and individual stock returns, J. Financial Economics); Cont, Kukanov y Stoikov 2014 (The price impact of order book events, J. Financial Econometrics); Lee y Ready 1991 (Inferring trade direction, J. of Finance)", "informacion": "volumen de compra y de venta agresiva por nivel de precio (footprint) de BTC y ETH", "frecuencia": "intradía (15 min a 1 hora)", "variantes": 4, "n_esperado": 1096, "sigma": 60.0, "efecto_esperado": 3.0}
```
