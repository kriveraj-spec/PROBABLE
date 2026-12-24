# LAB-81 · compras de directivos (formulario 4 de la SEC) (protocolo)

Autor: Claude. Fecha: 2026-12-22. Rivera (22-dic): «haz un plan de lo que falta por probar… y sigue con ello». Con solo precios ya no queda idea con potencia (L72, L73, LAB-80 rechazada por C7); el plan pide datos gratis que no salgan del precio. Esta es la primera fuente: lo que compran en bolsa los directivos de cada empresa. Pre-registro: este archivo y `herramientas/lab81.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab81`).

```propuesta
{"id": "LAB-81", "mecanismo": "información privada: los directivos que compran acciones de su propia empresa en bolsa con su dinero saben algo que el mercado aún no descuenta, y el mercado tarda en incorporarlo", "referencia": "Lakonishok y Lee (2001); Cohen, Malloy y Pomorski (2012)", "informacion": "compras de directivos (formulario 4 de la SEC): dato que no sale del precio", "frecuencia": "mensual", "variantes": 2, "n_esperado": 5000, "sigma": 0.09, "efecto_esperado": 0.004}
```

## Datos

- Conjuntos trimestrales de la SEC (*Insider Transactions Data Sets*) 2016T1–2024T4. No se baja nada de 2025+ (sellado).
- Compra = formulario 4, código de transacción P (compra en bolsa) y adquisición, de alguien que se declara consejero (*Director*) u oficial (*Officer*). Los dueños de más del 10 % que no son directivos no cuentan.
- Evento = empresa × fecha de presentación con al menos US$25.000 comprados en total.
- Precios: barras diarias SIP ajustadas de Alpaca para las empresas con eventos y SPY. Las empresas que Alpaca ya no tiene quedan fuera (sesgo de supervivencia: se informa cuántos eventos se pierden).

## Regla

- Entrada en la apertura de la primera sesión **después** de la fecha de presentación. Salida al cierre de 5 o de 21 sesiones (2 variantes).
- Solo acciones operables con datos previos a la entrada: precio de apertura ≥ US$5 y mediana de US$ negociados en las 20 sesiones previas ≥ US$2 millones.
- Costo: 0,3 % ida y vuelta (conservador para empresas pequeñas).
- **Control:** el promedio, en la misma ventana, de hasta 20 otras acciones operables que tuvieron compras de directivos en algún momento (semilla fija). Así no cuenta como mérito el tamaño, el sector pequeño ni el año.

## Prueba

- **Elección (2016–2021):** el plazo con mayor neto frente al control.
- **Verificación (2022–2024, una vez):**
  - **H1:** neto frente a SPY > 0 con p < 0,05.
  - **H2:** neto frente al control > 0 con p < 0,05.
  - p por permutación de signos por mes (`lab76.permutacion`), que respeta la dependencia entre eventos del mismo mes.
- El acierto informado es la fracción de eventos en que la acción le gana al control.

## Adopción

- H1 y H2: lector diario en sombra de las compras nuevas (EDGAR) y candidatas en la liga; libro paper pequeño con placebo tras 20 eventos.
- Solo H1: no se adopta (puede ser el efecto de las empresas pequeñas).
- Ninguna: memoria de errores.

## Adenda C7

- Objeción: «L44 dice que las compras de directivos llegan tarde y no sirven para horas». Respuesta: aquí el plazo es de 1 a 4 semanas, que es donde la literatura las encuentra. Si pasa, sirve como contexto de semanas para elegir qué vigilar, no para decidir a horas.
- Objeción: «es un efecto publicado, puede haberse ido». Respuesta: por eso el efecto esperado es la mitad del publicado y la verificación es 2022–2024.
