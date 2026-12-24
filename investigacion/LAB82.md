# LAB-82 · demanda en las subastas del Tesoro (protocolo)

Autor: Claude. Fecha: 2026-12-22. Segunda fuente fuera del precio del plan de Rivera («haz un plan de lo que falta por probar… y sigue con ello»). La primera (compras de directivos, LAB-81) no pasó (L74), así que esta es menos conocida y más rápida: el resultado de cada subasta se publica a las 13:00 de Nueva York y se puede actuar el mismo día. No repite LAB-44/62 (víspera de la Fed) ni la señal de subastas que ya pasó (vender TLT las 5 sesiones antes de una subasta larga, que usa solo la fecha): aquí se usa **cómo salió** la subasta. Pre-registro: este archivo y `herramientas/lab82.py` se fusionan o corren sobre la rama del PR antes de mirar resultados (`laboratorio.yml`, opción `lab82`).

```propuesta
{"id": "LAB-82", "mecanismo": "inventario de los operadores primarios: cuando una subasta del Tesoro sale floja los operadores se quedan con más bonos de los que quieren y los venden en los días siguientes, presionando el precio", "referencia": "Lou, Yan y Zhang (2013); Fleming y Rosenberg (2008); Beetsma et al. (2016)", "informacion": "resultado de cada subasta (cobertura y parte de los operadores primarios) de la API fiscaldata del Tesoro: dato que no sale del precio y llega a las 13:00 del día", "frecuencia": "eventos", "variantes": 2, "n_esperado": 480, "sigma": 0.009, "efecto_esperado": 0.0015}
```

## Datos

- API pública `auctions_query` de fiscaldata.treasury.gov, subastas 2015–2024 (2015 solo para tener historia). Nada de 2025+.
- Solo notas y bonos nominales a tasa fija (sin TIPS ni tasa flotante), plazo original ≥ 2 años.
- Velas de 15 minutos SIP ajustadas de TLT (plazos de 10 años o más) e IEF (2 a 7 años).

## Regla

- **Debilidad** = z(parte que se quedan los operadores primarios) − z(cobertura), cada z frente a las 12 subastas anteriores del mismo plazo original (solo pasado; mínimo 6).
- Debilidad > 0 (salió floja): vender el bono. Si no (salió fuerte): comprarlo.
- Entrada en la apertura de la vela de 13:15 del día de la subasta. Salida al cierre del mismo día o del día siguiente (2 variantes).
- Costo `lab39.costo` del activo en cada operación.

## Prueba

- **Elección (2016–2021):** la salida con mayor neto.
- **Verificación (2022–2024, una vez):** neto > 0 con p < 0,05 por permutación de signos por mes (`lab76.permutacion`). Se informa el acierto (fracción de operaciones con la dirección correcta), TLT e IEF por separado y año por año.

## Adopción

- Pasa: lector diario en sombra del resultado de cada subasta (sin órdenes) y candidata en la liga; libro paper solo si Rivera lo revisa.
- No pasa: memoria de errores y se le pasa a la mente como evento para su experimentador.

## Adenda C7

- Objeción: «la señal de subastas que ya pasó usa las mismas fechas». Respuesta: aquella apuesta antes de la subasta y siempre en contra; esta apuesta después y su sentido depende del resultado, que nadie conocía antes de las 13:00.
- Objeción: «muestra pequeña». Respuesta: unas 480 subastas en el diseño y 240 en la verificación; el filtro C7 la acepta con efecto esperado 0,15 % (la mitad de lo publicado), sin margen.
