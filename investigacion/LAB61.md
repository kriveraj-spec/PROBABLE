# LAB-61 · cerebro-v3: jurado de rasgos (protocolo)

Autor: Claude. Fecha: 2026-12-17. Pedido de Rivera (17-dic): «corrige estas cosas que pasaron y sigue mejorando el cerebro». Sigue a LAB-60: al medirse, cerebro-v2 descubrió que su regresión con 63 rasgos predice al revés en los 4 plazos (β −0,22 a −0,54, L53). La causa probable es mezclar 63 rasgos débiles con pesos que persiguen lo último. Pre-registro: este archivo, `probable/cerebro_integrado.py` (`VERSION3`, `juzgar`, `veredicto`, `voto_jurado`) y `herramientas/lab61.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab61`).

## Qué cambia

En lugar de una regresión que reparte peso entre los 63 rasgos a la vez, cada rasgo (cada figura, línea e indicador del gráfico, cada vela, el volumen, el gráfico diario, los otros mercados y la Fed) **se califica solo**, por plazo:

1. Cuando vence un plazo, cada rasgo aprende por separado cuánto explicó el resultado (regresión simple con olvido 0,99995 y previa escéptica de precisión 10).
2. Un rasgo entra al **jurado** de ese plazo solo si el límite bajo de su β (β − 1,645 errores, con el error agrandado por datos solapados igual que en LAB-60) es > 0 y tiene más de 30 datos.
3. La predicción es el promedio de `β·rasgo` de los miembros del jurado. Si no hay jurado, la predicción es 0.
4. Encima va la autocalibración de v2: solo entra si el límite bajo del β del voto común es > 0 y la ventaja calibrada supera el costo. Si no, espera. Sin exploración.
5. Cada decisión dice qué miembros del jurado empujaron. La inclinación a 2 h sale calibrada.

Son dos frenos: ningún rasgo vota sin haber acertado antes, y el jurado completo tampoco decide sin haber acertado antes.

## Prueba (2016–2024, se juzga 2022–2024)

- **H1:** cuando entra, neto tras costos > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días, semilla 59, unilateral, el mayor p < 0,05, con ≥ 40 días con apuestas.
- **H2:** la ganancia por oportunidad y sesión (esperar = 0) es > 0, p < 0,05.
- **Descriptivo:** el jurado por plazo al cierre de 2024 (cuántos y cuáles; cuántos son del análisis de gráficos), en qué trimestres se animó a entrar, el plazo y el diagnóstico automático.

## Adopción

- Si H1 pasa: libro paper aparte con control, tras revisión (la cuenta paper sigue congelada).
- Pase lo que pase, entra en vivo junto a v1 y v2 como competidor que no opera, desde `calibraciones/lab61_cerebro.json`, en `coordinacion/Cerebro.md`.

## Adenda C7

Objeción: «Con 63 rasgos × 4 plazos, al 5 % entrarán unos 12 al jurado por suerte». Respuesta: sí. Por eso el voto común pasa además por la autocalibración de v2, que exige que el jurado entero haya acertado. Un jurado de rasgos con suerte no acierta junto después.

Objeción: «Es otra vez 2022–2024». Respuesta: es la cuarta prueba con estos datos. Cualquier pase lleva solo a un libro paper prospectivo; la prueba sellada 2025–2026 no se toca.
