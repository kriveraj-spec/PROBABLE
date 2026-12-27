# LAB-TI1 · Todo integrado, con lo que no sale del gráfico (protocolo)

Autor: Claude. Fecha: 27-dic-2026, escrito antes de ver ningún resultado. Rivera (27-dic): «necesita subir esta baina de acierto, usando TODO TODO integrado… no solo on graficos quizas».

## La pregunta

Los gráficos solos se quedan cerca de 50 %. ¿Un modelo que junta los gráficos con noticias, miedo, crédito, tasas, empleo, posiciones de los grandes y fechas acierta más, y sabe **cuándo** está lo bastante seguro para actuar?

## Qué mira

**Gráfico (12):** subida de acciones en 5, 20, 60 y 250 sesiones; distancia al máximo de un año; media de 50 contra la de 200; volatilidad de 20 contra 250; subida del bono en 20 y 60; pequeñas y tecnológicas contra el mercado en 20; relación entre acciones y bonos en 60.

**Fuera del gráfico (20):**

| grupo | lecturas | cuándo se conoce |
|---|---|---|
| noticias | sentimiento diario de la Fed de San Francisco e índice EPU de periódicos: nivel y cambio de 20 sesiones | 7 días después |
| miedo | VIX: nivel, cambio de 20 sesiones y diferencia con lo que el mercado se movió | víspera |
| crédito y tasas | empresas Baa contra Tesoro a 10 años: nivel y cambio; curva 10 años − 3 meses; cambio de 2 y de 10 años | víspera |
| empleo | solicitudes de desempleo sin ajustar, contra un año antes: nivel y cambio | 6 días después |
| posiciones | especuladores en futuros del S&P 500 y del bono a 10 años (COT), lugar en su rango de un año | tras publicarse |
| fechas | en las 5 sesiones siguientes: Fed, informe de empleo, subasta larga, y fin de mes con el lado del rebalanceo | anunciadas antes |

Quedan fuera los titulares sueltos, el footprint, la venta en corto y la compra de directivos: su historia gratis empieza muy tarde. **Aviso:** los dos índices de noticias se calcularon con un método diseñado años después. Pueden traer algo de ventaja que en vivo no existiría.

## Cómo decide

- Datos: acciones de EE. UU. (Kenneth French) y bono a 10 años (Tesoro), 1993–2024. 2025 en adelante sigue sellado.
- Una decisión por semana, con lo conocido una sesión antes de entrar. Entra al cierre y sale 5 sesiones después.
- Dos apuestas: acciones contra efectivo, y acciones contra bonos. Cada una medida en unidades de su volatilidad de 60 sesiones.
- Modelo: regresión bayesiana que se rehace cada semana solo con resultados ya cerrados. Cada lectura se mide contra su propio pasado. La previa supone que todo junto explica 1 % del movimiento; no se ajusta nada más.
- **Solo actúa** cuando su convicción supera a la del 75 % de sus propias semanas anteriores. El resto, espera.
- Aprende desde 1994. Se juzga una sola vez en **2005–2024**.
- Costos: 0,04 % ida y vuelta por pata.

## Qué cuenta como éxito

Media semanal de las dos apuestas; las semanas sin actuar valen cero. Bootstrap por bloques de 13 semanas, una cola, Holm sobre 2 al 5 %.

- **H1:** el modelo con todo gana, después de costos, más que tomar el mismo lado una semana cualquiera de esos años.
- **H2:** el modelo con todo gana más que el mismo modelo mirando solo el gráfico.

**Pasa** solo si pasan las dos y, además, gana neto en 2005–2014 y en 2015–2024 por separado.

## Descriptivo, no decide

Acierto según convicción, solo gráfico, solo lo de fuera, cada grupo por separado y quitando cada grupo, por año y por apuesta.

## Qué pasa después

- **Pasa:** se propone anotarlo cada semana en vivo, sin órdenes. No vota sin el sí de Rivera.
- **No pasa:** queda dicho cuánto suma cada grupo y no se vuelve a buscar con estos datos.

## Adenda C7

LAB-7 probó VIX, tasas y crédito a un mes (p 0,21), LAB-T3 y LAB-COT1 las posiciones solas, y nada pasó. Lo nuevo es la historia de noticias, el empleo semanal, la semana como plazo y actuar solo con convicción. Parte de 2005–2024 ya se miró con otras preguntas, así que aun pasando pediría confirmación en vivo.

```propuesta
{"id": "LAB-TI1", "mecanismo": "El ánimo de las noticias, la prima por miedo, el crédito y los flujos con fecha mueven la compensación por riesgo durante semanas; el inversor que no puede esperar paga esa prima", "referencia": "Tetlock 2007 (Giving Content to Investor Sentiment, J. Finance); Rapach, Strauss y Zhou 2010 (Out-of-sample equity premium prediction, RFS)", "informacion": "sentimiento de noticias, incertidumbre, VIX, crédito, curva, solicitudes de desempleo, COT y fechas junto al precio, 1993–2024", "frecuencia": "semanal", "variantes": 2, "n_esperado": 1040, "sigma": 0.5, "efecto_esperado": 0.045}
```
