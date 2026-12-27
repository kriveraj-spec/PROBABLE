# LAB-T4 · ¿conviene copiar a los grandes? (protocolo)

Autor: Claude. Fecha: 2026-12-27. Rivera (27-dic): «revisa lo de los mejores traders o gente de influencia… si puedes encontrar por ahí sus movimientos y ver si seguirlos es buena idea». Pre-registro: este archivo y `herramientas/labt4.py` se suben antes de bajar un solo precio (`laboratorio.yml`, opción `labt4`).

```propuesta
{"id": "LAB-T4", "mecanismo": "información o habilidad: gestores con historial, activistas que fuerzan cambios y congresistas con acceso saben algo que el precio tarda en recoger, y queda parte cuando el dato se publica", "referencia": "Martin y Puthenpurackal (2008); Brav, Jiang, Partnoy y Thomas (2008); Angelini, Iqbal y Jivraj (2019); Chen y Sacerdote (2026)", "informacion": "carteras 13F, participaciones 13D y operaciones de la Cámara de Representantes, desde su fecha de publicación: dato que no sale del precio", "frecuencia": "trimestral", "variantes": 4, "n_esperado": 108, "sigma": 0.023, "efecto_esperado": 0.003}
```

## Qué se sabía antes

- Los directivos (formulario 4) ya se probaron en LAB-81 y no pasaron. Aquí no se repiten.
- Congresistas: Chen y Sacerdote (NBER 35041, 2012–2023) y Vaughan (2020–2025, −1,6 % al año, p 0,51) no encuentran ventaja al copiarlos.
- 13F: la ventaja de los fondos cayó después de 2008. Angelini y otros sí la hallan en posiciones concentradas y largas (+3,8 % al año, 2004–2019).
- 13D: la acción salta alrededor del anuncio. Lo que queda después de publicado es lo que importa aquí.

## Datos

- **13F:** EDGAR, presentaciones originales de 20 inversores famosos (`probable/movimientos.py`, `FONDOS`). Solo acciones; se quitan opciones y bonos.
- **13D:** EDGAR, primeras entradas (sin enmiendas) de 22 activistas (`ACTIVISTAS`).
- **Cámara:** declaraciones electrónicas de la oficina oficial (disclosures-clerk.house.gov). Las escaneadas en papel quedan fuera. El Senado también: su página exige aceptar condiciones en cada visita.
- Símbolos por CUSIP con los informes de entregas fallidas de la SEC. Precios diarios SIP ajustados de Alpaca. Nada de 2025 en adelante.

## Regla (una sola por fuente, sin elegir después)

1. `13f_nuevas`: acciones que no estaban en la foto del trimestre anterior y pesan al menos 1 % de la cartera.
2. `13f_top5`: las 5 mayores posiciones de cada foto.
3. `13d`: la empresa en la que el activista declara más de 5 %.
4. `camara`: cada compra de acciones declarada.

Entrada en la apertura de la primera sesión **posterior** a la fecha de publicación. Se mantiene 63 sesiones (3 meses). Todas las acciones abiertas pesan igual. Si no hay nada que copiar, el dinero está en SPY. Precio ≥ US$5 y mediana de US$2 millones negociados al día en las 20 sesiones previas. Costo 0,3 % ida y vuelta sobre lo que se mueve.

**Azar:** 20 carteras con las mismas fechas y otra acción al azar entre las ya mostradas por cualquiera de las fuentes hasta ese día, del mismo quintil de dólares negociados.

## Prueba

- Diferencia diaria contra SPY en 2016–2024, cola derecha, bloques de 21 sesiones (10.000 sorteos), Holm sobre 4.
- **Pasa** si: p (Holm) < 0,05 contra SPY, p < 0,05 contra el azar, y diferencia positiva contra SPY en 2016–2021 y en 2022–2024 por separado.
- Descriptivo, no decide: compra por compra, por persona, y los fondos cotizados que ya copian (GURU, GVIP, ALFA, KNOW, NANC, GOP, SJIM).

## Sesgos que ya se conocen

- La lista de famosos se escribió en 2026: son famosos porque les fue bien. Eso **infla** el resultado. Si aun así no pasa, el «no» es más firme; si pasa, no basta.
- Las acciones que Alpaca ya no tiene quedan fuera.

## Adopción

- Pasa: pieza del consejo sin votar todavía; el seguidor en vivo junta casos nuevos y Rivera decide.
- No pasa: el seguidor informa y califica, con peso 0.

## Adenda C7

- Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierto. Con 9 años solo se ve una ventaja de unos 6 a 8 % al año; una de 3 % no se podría demostrar ni descartar. Se corre igual porque responde una pregunta directa de Rivera, no gasta los años sellados y el informe dirá el mínimo detectable de cada cartera. Un «no pasa» se contará como «no demostrado».
- Objeción: «L44 dice que 13F y directivos llegan tarde». Respuesta: por eso el plazo es de 3 meses y no de horas.
- Objeción: «se parece a LAB-81 y LAB-T1». Respuesta: LAB-81 midió directivos y LAB-T1 copia competidores de la liga; ninguna usó 13F, 13D ni congresistas.

## Orden de las corridas

1. Sondeo (`SONDEO=1`): cuenta lo que se lee de cada fuente, sin precios ni rendimientos. Solo sirve para arreglar la lectura.
2. Una corrida completa. Su resultado es el que vale.

## Corrección después de la primera corrida completa

La corrida 52167901307 (27-dic, 15:36 Lima) leyó bien los datos, pero no pudo calcular las carteras: los precios de Alpaca empiezan el 4 de enero de 2016 y el rendimiento de ese primer día quedó vacío, lo que dejó vacías las cifras de 2016–2021 y las p. Sí se vieron la tabla compra por compra y el tramo 2022–2024 (las cuatro carteras por debajo de SPY). El arreglo empieza a contar el 5 de enero de 2016 y no toca ninguna regla, lista, plazo, costo ni umbral. Además, el fondo KNOW se corta donde deja de cotizar, porque su símbolo pudo pasar a otro. Se vuelve a correr una vez.
