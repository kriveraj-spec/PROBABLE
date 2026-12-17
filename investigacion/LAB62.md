# LAB-62 · metaetiquetado de los eventos con ventaja, dentro del cerebro (protocolo)

Autor: Claude. Fecha: 2026-12-17. Pedido de Rivera (17-dic): «haz todo pero a la vez fusionándolo con lo que tenemos». Es la primera de las mejoras propuestas: el cerebro deja de buscar dirección en el gráfico de 15 min (LAB-59 a 61: nada pasa, L52–L54) y pone su decisión donde sí hay ventaja medida. Pre-registro: este archivo, `probable/cerebro_eventos.py` y `herramientas/lab62.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab62`).

## Qué hace

Las dos señales de dirección que pasaron su prueba **proponen** la entrada (señal primaria):

- **Víspera de la Fed** (LAB-44 H2): comprar los 4 índices de las 14:00 de la víspera a las 13:45 del día del anuncio. Fechas de `probable/calendario.FOMC` (72 reuniones 2016–2024).
- **Subastas largas del Tesoro** (LAB-50 H1): vender TLT en las 5 sesiones que terminan con la subasta. Las subastas que caen en la misma ventana se juntan en un solo evento. Fechas de `calibraciones/subastas_tesoro.json`.

El cerebro **decide** si toma cada propuesta y con cuánta fuerza (0 a 1). Para eso mira lo que ya se sabía al entrar, con cierres hasta la sesión anterior:

- la tendencia de 20 sesiones y el movimiento de 5 sesiones del activo, en la dirección de la señal;
- el régimen de volatilidad (20 sesiones frente a 250);
- cómo le fue al último evento del mismo tipo que ya terminó;
- el tipo de evento.

Aprende en línea con una regresión bayesiana del neto en desvíos, que solo se actualiza con eventos ya terminados. La previa es débil en la base y escéptica en las pendientes. La fuerza es 0,5 + predicción (fuerza 1 con +0,5 desvíos esperados; 0, es decir no entra, con −0,5). Sin experiencia toma la mitad.

## Prueba (2016–2024, se juzga 2022–2024)

- **H1 (filtrar sirve):** por unidad de capital puesta, el neto con su fuerza supera al de tomar todos los eventos con fuerza 1. La comparación es pareada por evento, con bootstrap de eventos (semilla 62, unilateral), p < 0,05.
- **H2:** el neto con su fuerza es > 0 por evento, p < 0,05.
- **Descriptivo:** por tipo, si pone más fuerza cuando gana más (terciles) y lo que aprendió.

## Adopción

- Si H1 pasa: la fuerza del cerebro reemplaza al tamaño fijo en los libros paper `fomc_previa` y `paper_subastas` (activos desde el 15-ene-2027), tras revisión.
- Pase lo que pase, la pieza entra al cerebro en vivo en el siguiente PR: antes de cada evento, `coordinacion/Cerebro.md` dirá si lo toma, con qué fuerza y por qué. Arranca desde `calibraciones/lab62_eventos.json`.

## Adenda C7

Objeción: «Hay muy pocos eventos (unos 80 en 2022–2024) para aprender un filtro». Respuesta: cierto, la potencia es baja. Por eso solo hay 5 rasgos, previa escéptica y fuerza por defecto de 0,5. Si no pasa, queda la evidencia prospectiva en vivo.

Objeción: «Las dos señales ya se eligieron mirando 2016–2024». Respuesta: sí, la primaria no se vuelve a probar aquí. Solo se prueba si el filtro agrega algo sobre ella (H1 es pareada).
