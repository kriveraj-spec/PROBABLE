# LAB-PR1 · PROBABLE practica predicciones en muchos activos y plazos (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera: «q practique y siga subiendo el porcentaje en todo… activos de no necesariamente largas fechas, horas o lo q sea», «q practique con todo… lo de los índices en los gráficos, lo de la teoría… siempre chequeando, y siempre probando». Escrito y subido antes de bajar los datos.

## Qué se practica

Tres veces por sesión (10:30, 12:30 y 14:30 de Nueva York), para cada activo y cada plazo (1 hora, cierre de hoy, 1, 3 y 5 días), dos preguntas: **¿sube o baja?** y **¿le gana a la media de su grupo?** Son predicciones, no operaciones: no se cobran costos y acertar aquí no demuestra que se gane dinero.

- **Activos:** 51. Las 31 acciones de LAB-CM5 (grandes a fines de 2015) y 20 fondos de índices, sectores, bonos, oro y otros países.
- **Quién predice:**
  1. Cada herramienta de gráficos por su cuenta: 35 (24 estrategias de `estrategias_diarias`, 6 figuras de `lineas` y 5 indicadores de TradingView de `indicadores_tv`), leídas en velas de 30 minutos y en diarias. Dicen «sube», «baja» o callan.
  2. 15 medidas simples del precio (movimiento de la última hora, del día, de 5 y 20 días, distancia a máximos y mínimos…).
  3. **El modelo**, que las escucha a todas y ajusta cuánto pesa cada una: regresión lineal en línea, una por plazo y pregunta, común a los 51 activos.
- **A ciegas:** vive 2016–2024 en orden. Antes de cada sesión aprende solo de lo que ya venció. Las velas diarias llegan hasta ayer y las de 30 minutos hasta la que acaba de cerrar. La entrada es la apertura siguiente.
- **Fijado sin mirar datos:** peso inicial de la duda 250 sesiones, olvido 0,999 por sesión, una sesión cuenta como una sola observación.

## Prueba

Se juzga **2022–2024** (2025 en adelante, sellado). Comparación: en «sube o baja», decir siempre «sube»; en «le gana a su grupo», la respuesta más frecuente hasta ese día. Medida: diferencia media de acierto por sesión, bootstrap por bloques (5 sesiones o el doble del plazo), unilateral, semilla 231226.

- **H1 a H10:** en cada plazo y pregunta, el modelo acierta más que la comparación. Diez pruebas, corrección de Holm al 5 %.
- **Descriptivo, sin veredicto:** acierto por año (¿sube con la práctica?), por activo, del 20 % de predicciones más seguras, y de cada herramienta por activo y plazo. De esta última se mira si las mejores de 2016–2021 siguen siendo mejores en 2022–2024.
- Si una casilla pasa, lo siguiente es una prueba aparte **con costos**. Nada de esto autoriza órdenes ni dinero.
- Pase o no, la práctica sigue en vivo con su marcador, porque practicar no cuesta y es lo que Rivera pidió. Empieza con lo aprendido en 2016–2024.

## Adenda C7

Objeción: «ya se probó: LAB-65 (79 activos), LAB-78 (24 estrategias diarias) y LAB-79 (aprender cuándo apostar) no pasaron; LAB-85 (indicadores de TradingView) tampoco». Respuesta: esos fueron diarios y en dirección; aquí entran plazos dentro del día, velas de 30 minutos y la pregunta relativa al grupo, que quita el movimiento común del mercado. Lo esperado para «sube o baja» a días es que vuelva a fallar.

Objeción: «muchas combinaciones: alguna saldrá bien por azar». Respuesta: el veredicto es solo de las diez del modelo con Holm; el detalle por activo y herramienta es descriptivo y se contrasta entre dos periodos.

Objeción: «los activos de una sesión se mueven juntos». Respuesta: la unidad de la prueba es la sesión, no la predicción.

Objeción: «acierto no es ganancia». Respuesta: se dice en el informe; hace falta otra prueba con costos.

```propuesta
{"id": "LAB-PR1", "mecanismo": "Las órdenes grandes se reparten en horas y días y los precios de un grupo se corrigen entre sí con demora; muchas lecturas débiles juntas, con pesos aprendidos en línea, podrían anticipar una parte pequeña", "referencia": "Gu, Kelly y Xiu 2020 (Empirical Asset Pricing via Machine Learning, RFS)", "informacion": "velas de 30 minutos y diarias de 51 activos, 35 herramientas de gráficos en dos temporalidades y 15 medidas del precio", "frecuencia": "intradía", "variantes": 10, "n_esperado": 753, "sigma": 0.08, "efecto_esperado": 0.01}
```
