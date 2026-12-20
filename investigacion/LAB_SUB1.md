# LAB-SUB1 · ¿Se conocía la subasta 5 sesiones antes? Calendarios tentativos del Tesoro (protocolo)

Autor: Claude. Fecha: 2026-12-20. Motivo: la auditoría de Codex (`coordinacion/Respuesta_Codex_01.md`, PR #212) halló que a 5 sesiones de la subasta (T−5) solo 33 de 350 subastas largas tenían ya su **anuncio formal**. Si se exige ese anuncio, la señal de LAB-50 baja a +36 pb (p 0,064) y se vuelve negativa sin el 10 % mejor. Pero el Tesoro publica cada trimestre un **calendario tentativo** con las fechas de subasta de los meses siguientes. Si ese calendario era público antes de T−5, entrar a T−5 era legítimo. Este estudio lo comprueba con documentos fechados. Pre-registro: este archivo y `herramientas/labsub1.py` se fusionan antes de la corrida (flujo «Laboratorio», opción `labsub1`).

## Fuente y prueba de fecha

- Documentos: los PDF «Tentative Auction Schedule» del Tesoro. Se buscan con el índice CDX de la Wayback Machine (archive.org) por dirección (`TentativeAuctionSchedule` en home.treasury.gov y treasury.gov) y se descargan tal como se archivaron.
- **Fecha en que se conocía** = la **primera captura** de la Wayback Machine de ese PDF, la más temprana entre todas las direcciones donde aparezca el mismo contenido. Es una prueba externa y conservadora: el documento pudo publicarse antes, nunca después. La fecha de modificación que declare el servidor del Tesoro se anota, pero no cuenta como prueba.
- Una subasta (10, 20 o 30 años, notas y bonos, reaperturas incluidas; lista de fiscaldata como en LAB-50) es **conocida a T−5** si algún PDF capturado a más tardar a las 16:00 NY de la sesión T−5 tiene una línea con su plazo y su fecha. Si la fecha solo aparece suelta en el documento, sin el plazo en la misma línea, se cuenta aparte y no sirve como prueba. En la fila solo vale la **columna de subasta** (no la de anuncio ni la de liquidación): se ubica por el encabezado; sin encabezado, con tres fechas se toma la del medio y con una sola, esa; cualquier otro caso no se adivina y no cuenta.

## Prueba

- La misma de LAB-50 H1 (TLT, rendimientos diarios cierre a cierre de barras SIP; los 5 que terminan el día de la subasta frente al resto), pero **marcando solo las subastas conocidas a T−5**. Las sesiones de subastas no conocidas salen de ambos grupos. Bootstrap de LAB-45 (semilla 20261213, unilateral, el evento debe rendir menos).
- **Juicio 2022–2024**, p < 0,05, y la diferencia de 2016–2021 con el mismo signo. 2025 en adelante sigue sellado.
- Secundario (no decide): por operación, corto de TLT del cierre de T−5 al cierre de T menos el costo de ida y vuelta (`lab39.costo`), media en pb por tramo.
- **Cobertura mínima:** se necesita prueba de fecha para al menos el 80 % de las subastas de 2022–2024. Por debajo, el resultado es «sin datos suficientes».

## Decisión fijada de antemano

- Cobertura ≥ 80 % y pasa: la entrada a T−5 queda justificada. El libro paper vuelve a 3.000 USD y el vivo pasa a leer el calendario tentativo, no solo los anuncios formales.
- Cobertura ≥ 80 % y no pasa: la señal de subastas queda debilitada. Se mantiene en 1.500 USD y se propone retirarla tras la revisión de enero.
- Cobertura < 80 %: sin cambios (1.500 USD). Se registra qué falta.

## Adenda C7

Objeción: «la Wayback no capturaba todo, la primera captura puede ser tardía». Respuesta: sí, por eso es conservadora. Una subasta sin captura previa cuenta como no conocida aunque lo fuera.

Objeción: «al marcar solo las conocidas se eligen subastas según su calendario, no según su resultado». Respuesta: la marca depende solo de fechas de publicación, nunca de precios.

Objeción: «LAB-50 y la réplica de Codex ya miraron estos años». Respuesta: sí. Esto no es evidencia nueva de que la señal funcione, solo comprueba si su entrada era posible en tiempo real.
