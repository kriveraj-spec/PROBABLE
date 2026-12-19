# LAB-71 · más eventos con fecha conocida (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic, «¿cómo haríamos para ganar más?"). Lo único que ha pasado en PROBABLE son eventos con fecha conocida de antemano: la víspera de la Fed (LAB-44) y TLT antes de las subastas largas del Tesoro (LAB-50). Aquí se prueban tres eventos del mismo tipo que aún no se probaron, cada uno con respaldo en la literatura. Ya descartados: días de empleo e IPC (LAB-46), vencimiento de opciones y víspera de feriado (LAB-45), resultados de empresas (LAB-51), liquidez de la Fed (LAB-T2). Pre-registro: este archivo y `herramientas/lab71.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab71`).

## Hipótesis (familia de 3)

- **H1 · subastas de notas cortas.** IEF (bonos a 7–10 años) rinde menos en los 5 días de bolsa que terminan en una subasta de notas a 2, 3, 5 o 7 años (reaperturas incluidas) que en el resto. Base: Lou, Yan y Zhang (2013), los vendedores primarios cargan inventario antes de cada subasta. Fechas de fiscaldata.treasury.gov; si hay menos de 400 subastas en 2016–2024 no se corre.
- **H2 · fin de mes en bonos.** TLT rinde más en los 3 últimos días de bolsa de cada mes que en el resto. Base: los índices de bonos alargan su duración el último día del mes y los fondos que los siguen compran plazos largos.
- **H3 · ciclo de la Fed.** SPY rinde más en las «semanas pares» del ciclo de la Fed que en el resto: días de bolsa −1 a 3, 9 a 13, 19 a 23 y 29 a 33 contados desde el anuncio (0 = día del anuncio). Base: Cieslak, Morse y Vissing-Jorgensen (2019).

## Prueba

Rendimientos diarios cierre a cierre de las barras diarias SIP ajustadas (las de LAB-65). Diferencia de medias evento − resto en la dirección esperada, bootstrap de dos muestras unilateral (`lab45.probar`, semilla fija).

- **Juicio 2022–2024, una vez:** Holm sobre las 3 al 5 %.
- **Además** la diferencia de 2016–2021 debe ir en la misma dirección (si no, el efecto no es estable).
- **Descriptivo:** H1 en TLT, H2 en IEF y H3 sin la víspera ni el día de la Fed (para ver si H3 es solo LAB-44 con otro nombre).
- 2025–2026 sellado.

## Adopción

Si una pasa: se añade a `calibraciones/senales_validadas.json` y a la pieza de eventos del cerebro (`probable/cerebro_eventos.py`) en sombra, con libro paper + placebo después de la congelación. Si no: memoria de errores y lección.

## Adenda C7

Objeción: «Es minería de calendario: con suficientes fechas algo sale». Respuesta: son 3 hipótesis elegidas por literatura publicada antes de mirar los datos, con Holm y con la condición de que 2016–2021 vaya en la misma dirección.

Objeción: «H3 incluye la víspera de la Fed, que ya pasó». Respuesta: sí; por eso el descriptivo la mide sin la víspera ni el día del anuncio. Si solo pasa con ellos, no es información nueva.

Objeción: «H1 cubre muchos días (las subastas cortas van en la misma semana cada mes)». Respuesta: la prueba compara contra el resto de días y la muestra es grande; se informa el número de días marcados.

Objeción: «Bootstrap de días ignora la autocorrelación de ventanas solapadas». Respuesta: igual que LAB-45/50, que se juzgaron así; la condición de estabilidad 2016–21 compensa en parte.
