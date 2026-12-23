# LAB-OJ1 · ¿ya se hizo el máximo o el mínimo del día? (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic): que PROBABLE «sienta todo y prediga mejor, como una persona viendo los gráficos: detalles, puntos mínimos y máximos del día, cómo va más o menos». Antes de ponerlo a mirar en vivo se mide con historia qué puede anticipar. Pre-registro: este archivo, `probable/ojos.py` y `herramientas/laboj1.py` se suben a la rama del PR antes de la primera corrida (`laboratorio.yml`, opción `laboj1`).

**No es una prueba de dirección.** Las lecciones L48 a L73 ya cerraron «el gráfico dice si sube o baja». Aquí se pregunta por los extremos y por el rango que queda, que dependen de la volatilidad, lo único que se ha podido anticipar.

## Diseño fijo

- **Datos:** 79 activos (`probable.dias.UNIVERSO`), velas SIP de 15 min ajustadas, sesión regular, 2016–2024. 2025 en adelante sellado. Solo sesiones de 26 velas completas.
- **Miradas:** al cierre de cada vela, de 10:00 a 15:45 (24 por sesión), por activo y por lado (máximo y mínimo).
- **Pregunta 1:** ¿el máximo (mínimo) hecho hasta ahora será el del día? Tres vistas, cada una contiene a la anterior:
  1. `hora`: frecuencia histórica a esa hora.
  2. `distancia`: regresión logística con la hora y la distancia al extremo, medida en unidades de lo que falta por moverse (volatilidad previa mezclada con la de la sesión, como LAB-38, por la parte del día que queda).
  3. `ojos`: lo mismo más 21 detalles del gráfico (tendencia del día y de la última hora, VWAP, tiempo desde el extremo, toques, mecha de rechazo, volumen, hueco, extremo de ayer, agitación, SPY, cuántos activos van igual y cuántos hicieron nuevo extremo en las dos últimas velas).
- **Pregunta 2:** ¿hasta dónde llegará el extremo final? Banda 10/50/90 % = precio ± cuantil de esa hora × lo que falta por moverse. Base: extensión típica (cuantiles 10/50/90 en %) de ese activo a esa hora.
- **Aprende** en 2016–2021 una sola vez; **se juzga** en 2022–2024 una sola vez. Sin elegir variantes: penalización, nudos y rasgos están fijos en el código.

## Prueba

- **H1:** Brier de `ojos` < Brier de `hora`. **H2:** Brier de `ojos` < Brier de `distancia` (lo que de verdad aportan los detalles). **H3:** pinball de la banda < pinball de la base.
- Cada sesión vale una observación (los activos del mismo día se mueven juntos). Bootstrap por bloques circulares de 10 sesiones, semilla 81223, unilateral, Holm sobre 3 al 5 %.
- H1 pasaría también con precios al azar: si el precio está lejos del máximo es aritmética que cueste superarlo. Comprobado antes con paseos aleatorios: H1 y H3 pasan y H2 no. Por eso solo H2 cuenta como «saber leer el gráfico».

## Adopción (solo en sombra; no opera ni toca lo que corre en vivo)

- H2 pasa: el observador usa `ojos` como número principal. H2 no pasa: usa `distancia`, y los detalles solo se describen.
- H3 pasa: publica la banda. Si no, publica la extensión típica.
- En vivo se siguen calificando las tres vistas cada día.

## Adenda C7

Objeción: «Saber que el máximo ya se hizo no da dinero». Respuesta: correcto, y no se afirma. Sirve para poner invalidaciones y objetivos realistas; una operación basada en esto necesitaría otro protocolo con costos.

Objeción: «2022–2024 ya se miró muchas veces». Respuesta: nunca con este objetivo, y no hay variantes que elegir; el vivo lo confirma o lo desmiente.

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: el efecto detectable (0,0022 de Brier) queda casi igual al esperado (0,0020) y la σ es una suposición prudente, porque nunca se midió. No hay gasto ni operación detrás: si H2 sale sin ventaja, el observador usa la vista simple. Un «no pasa» se leerá como «no demostrado», no como «demostrado que no existe».

```propuesta
{"id": "LAB-OJ1", "mecanismo": "La volatilidad persiste dentro del día, así que la distancia al extremo medida en lo que falta por moverse dice cuán probable es superarlo; la tendencia, el VWAP y el volumen podrían afinarlo si los flujos grandes se ejecutan repartidos durante la sesión", "referencia": "Andersen y Bollerslev 1997 (Intraday periodicity and volatility persistence, J. Empirical Finance); Parkinson 1980 (The extreme value method, J. of Business)", "informacion": "velas SIP de 15 minutos de 79 activos: extremos de la sesión y rango restante", "frecuencia": "intradía (hasta el cierre)", "variantes": 3, "n_esperado": 750, "sigma": 0.02, "efecto_esperado": 0.002}
```
