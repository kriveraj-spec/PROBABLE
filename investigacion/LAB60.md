# LAB-60 · cerebro-v2: el cerebro integrado que aprende cuánto vale su propia predicción (protocolo)

Autor: Claude. Fecha: 2026-12-17. Sigue a LAB-59, que no pasó: cerebro-v1 entraba en el 98 % de los momentos porque creía que ganaría entre +15 y +126 pb, y ganaba ~0 (acierto 50,1 %, −6,3 pb). Su «convicción» medía solo la incertidumbre de los pesos, que se achica con muchos datos aunque no haya señal. Pre-registro: este archivo, `probable/cerebro_integrado.py` (`VERSION2`, `calibrar`, `calibracion`, `_decidir_calibrado`) y `herramientas/lab60.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab60`).

## Qué cambia (lo único que cambia)

Observa lo mismo que cerebro-v1 (los mismos 63 rasgos, los mismos 4 plazos, la misma regresión por plazo). Lo nuevo es que **se mide a sí mismo**:

1. En cada decisión guarda lo que predijo para cada plazo (s, en desvíos del plazo) **antes** de ver el resultado.
2. Cuando el plazo vence, aprende `resultado = a + β·s` con olvido 0,99995. β dice qué parte de su predicción se cumple de verdad: 1 = toda, 0 = nada. La previa de β es escéptica: empieza en 0 con precisión 10.
3. El error de β se agranda porque los datos no son independientes: decisiones que se pisan y 16 activos que se mueven juntos (factor 16 a 2 h y al cierre de hoy, 32 a mañana, 152 a 5 días).
4. Solo entra en un plazo si el **límite bajo** de β (β − 1,645 errores) es > 0 y `límite bajo · |s| · volatilidad del plazo` supera el costo de ida y vuelta. Si no, espera. Sin exploración: aprende la calibración de todas las oportunidades, apueste o no.
5. Su inclinación a 2 h sale calibrada: P(sube) = Φ((a + β·s) / ruido).

## Prueba (2016–2024, se juzga 2022–2024)

- **H1:** cuando entra, neto tras costos > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días, semilla 59, unilateral, el mayor p < 0,05, con ≥ 40 días con apuestas.
- **H2 (aprende de sus errores):** la ganancia por oportunidad y sesión (esperar = 0) supera a la de cerebro-v1, p < 0,05.
- **H3:** el Brier de su inclinación a 2 h es mejor que el de la tasa de subida fija de 2022–2024 (calculada con esos mismos años, lo que favorece a la referencia), p < 0,05.
- **Descriptivo:** β y su límite bajo por plazo al cierre de 2024, cuándo se animó a entrar (por trimestre) y el diagnóstico automático.

## Adopción

- Si H1 pasa: libro paper aparte con control, tras revisión (la cuenta paper sigue congelada).
- Pase lo que pase, entra en vivo junto a cerebro-v1 como competidor que no opera, desde lo aprendido hasta 2024 (`calibraciones/lab60_cerebro.json`), en `coordinacion/Cerebro.md` (rama `estado-paper`).

## Adenda C7

Objeción: «H2 es fácil: esperar siempre ya gana a perder 6 pb». Respuesta: sí, H2 mide si aprendió a no entrar cuando no sabe, que es lo que falló en LAB-59. Por eso H1 sigue siendo la prueba de ventaja, y H2 no basta para adoptar nada.

Objeción: «Es la tercera vez que se juzga 2022–2024 con estos rasgos». Respuesta: cierto, por eso cualquier pase solo lleva a un libro paper prospectivo, nunca a operar. La prueba sellada 2025–2026 no se toca.

Objeción: «Los factores de solapamiento son a ojo». Respuesta: se fijan antes de la corrida y son conservadores (exigen más evidencia). Si nunca entra, el resultado honesto es que en 2016–2024 nunca demostró que acierta.
