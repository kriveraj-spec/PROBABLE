# LAB-PL1 · ¿Sirven los planes de un gráfico? (protocolo)

Escrito el 27 de diciembre de 2026, antes de ver ningún resultado. Rivera mandó capturas de una app que analiza AAPL (niveles, figuras, sesgo, entrada, stop, objetivos, beneficio/riesgo) y pidió que PROBABLE tenga en cuenta todo eso por dentro. La interfaz queda para después.

## Qué faltaba

PROBABLE ya leía plazos de mes a 5 minutos, MACD, medias, Fibonacci y velas japonesas. Le faltaba, en diario: niveles con cuántas veces giró ahí el precio, líneas y figuras, y convertir todo en un plan con stop, objetivos y probabilidad. Eso es `probable/plan.py`.

## El plan (reglas fijas en el código, ninguna ajustada con datos)

- **Lado:** suma de cinco votos: semana (media de 10), día (media de 20), estructura (máximos y mínimos crecientes o decrecientes), MACD y figura. Empate: no hay plan.
- **Stop:** un cuarto de ATR más allá del nivel más cercano en contra, entre 1 y 3 ATR.
- **Objetivos:** los dos siguientes niveles a favor, el primero entre 1 y 2 riesgos y el segundo hasta 3. Mitad en cada uno.
- Entra en la apertura siguiente; sale en el objetivo, en el stop o a las 10 sesiones. Si en un día caben stop y objetivo, cuenta el stop. Costo de ida y vuelta: 4 pb.
- **Probabilidad:** futuros armados con bloques de días pasados del mismo activo, a la volatilidad de hoy y sin tendencia.

## Pruebas (79 activos, un plan por activo y sesión, se juzga una vez en 2022–2024)

- **H1:** las probabilidades de objetivo, stop o ninguno se equivocan menos (Brier) que la frecuencia de 2016–2021 en planes de parecido beneficio/riesgo.
- **H2:** el plan gana dinero después de costos.
- **H3:** gana más que el mismo lado con stop y objetivos a distancia fija, sin mirar niveles (1,5 ATR; 1,5 y 2,5 riesgos).
- **H4:** gana más que comprar siempre con esas mismas reglas.

Cada sesión vale una observación. Bootstrap por bloques de 20 sesiones (los planes duran 10), semilla 81228, unilateral, Holm sobre 4 al 5 %. Los cortes por figura, beneficio/riesgo o acuerdo solo describen: no se elige ninguno.

## Adopción

- El plan se muestra en todo caso, como lectura y medida de riesgo.
- H1 pasa: se muestra con su probabilidad. Si no, sin ella.
- Solo si pasan H2 y H4 se propone que el plan vote, en otro PR. Si no pasan, no abre operaciones y PROBABLE debe decirlo cuando lo enseñe.

## Adenda C7

Objeción: «Las figuras y los objetivos ya fallaron (LAB-56, LAB-73, L67)». Respuesta: fallaron en minutos y horas. Aquí es diario, con 10 sesiones, y se prueba el plan completo contra dos comparaciones. Lo esperado es que H2 y H4 no pasen; hace falta la cifra para que PROBABLE no prometa de más.

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: puede ocurrir en H2 y H4. Un «no pasa» se leerá como «no demostrado». No hay gasto ni operación detrás.

Objeción: «2022–2024 ya se miró muchas veces». Respuesta: no con esta pregunta, y no hay variantes que elegir. El vivo lo confirma o lo desmiente.

```propuesta
{"id": "LAB-PL1", "mecanismo": "Muchos participantes ponen órdenes en los mismos máximos y mínimos visibles, así que el precio podría frenar o acelerar en ellos; la volatilidad se agrupa, así que la distancia al stop y al objetivo dice cuán probable es tocarlos", "referencia": "Osler 2000 (Support for resistance, FRBNY Economic Policy Review); Lo, Mamaysky y Wang 2000 (Foundations of technical analysis, J. Finance)", "informacion": "velas diarias SIP de 79 activos: niveles, líneas y figuras con stop y objetivos", "frecuencia": "diaria", "variantes": 4, "n_esperado": 740, "sigma": 0.012, "efecto_esperado": 0.001}
```
