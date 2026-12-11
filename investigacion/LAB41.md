# LAB-41 · Dirección a 2 horas solo cuando el modelo está muy seguro (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-41`). Fecha: 2026-12-11.

## Por qué

Rivera quiere que PROBABLE acierte **cuándo sube y cuándo baja**. Las pruebas anteriores pedían al modelo opinar siempre (LAB-9, LAB-11) o buscaban reglas de uno o dos rasgos de un solo activo (LAB-34). Esta prueba cambia dos cosas:

- **Abstenerse.** El modelo solo opina en el 10 % de los casos en que está más seguro. Es la idea de la predicción selectiva y del meta-etiquetado (López de Prado 2018): no hace falta acertar siempre, basta con saber cuándo se sabe.
- **Mirar todo el mercado a la vez.** Usa rasgos de todos los activos: si SPY, bonos y oro se mueven juntos, si el activo va más fuerte o más débil que el índice, y cuánta dispersión hay entre activos.

## Diseño fijo

- **Datos:**
  - 15 activos con barras SIP de 15 minutos;
  - VIX de FRED del día anterior;
  - el bloque 2025+ sigue sellado.
- **Momentos de decisión:**
  - Al cierre de las barras de las 10:00, 11:00, 12:00, 13:00 y 14:00 (franjas 1, 5, 9, 13 y 17).
  - Horizonte de 8 barras (2 horas) dentro de la misma sesión.
- **Objetivo:** el signo del rendimiento a 2 horas.
- **Rasgos**, todos con barras ya cerradas.
  - **Del activo:**
    - rendimiento de la última barra y de las últimas 4;
    - rendimiento desde la apertura y salto de la noche;
    - posición en el rango del día;
    - distancia al VWAP de la sesión;
    - movimiento del día dividido por la σ previa;
    - rendimiento del día anterior y de 5 días.
  - **Del mercado:**
    - rendimiento desde la apertura de SPY, TLT y GLD;
    - el del activo menos el de SPY;
    - dispersión entre los 15 activos desde la apertura.
  - **Contexto:** VIX previo, franja, día de la semana e identidad del activo.
- **Modelo:**
  - `HistGradientBoostingClassifier` con hiperparámetros fijos y sin búsqueda: 300 iteraciones, tasa 0,05, 15 hojas, mínimo 200 por hoja, l2 1,0, semilla 41.
  - Se entrena solo con 2016–2019.
- **Umbral de confianza:**
  - Es el percentil 90 de |p − 0,5| en validación (2020–2021), con el modelo entrenado en 2016–2019.
  - No se optimiza; la fracción del 10 % queda fija aquí.
- **Prueba 2022–2024, una sola vez:**
  - El modelo y el umbral quedan congelados.
  - Cada decisión con |p − 0,5| ≥ umbral opera en la dirección de p.
  - Neto: se resta el costo de ida y vuelta, 2 × (medio spread o 2 pb, + 1 pb).
- **Hipótesis:** las dos deben pasar, en una prueba de intersección y unión, cada una al 5 %.
  - **H1:** la media diaria del rendimiento neto firmado de las operaciones elegidas es mayor que 0.
  - **H1b:** la media diaria bruta firmada supera a la de comprar siempre en esas mismas ventanas. Así se exige que la dirección aporte algo más que la deriva alcista.
  - **Prueba:** bootstrap por bloques circulares de 20 fechas, 4000 réplicas, semilla 41, unilateral.
- **Descriptivo:**
  - AUC en todas las decisiones de prueba;
  - acierto en las elegidas frente al 50 % y frente a la tasa de subidas;
  - control al azar con la misma proporción de compras;
  - resultado en validación;
  - por activo y por franja;
  - importancia de rasgos por permutación en validación.
- **Adopción:**
  - Si pasa, la ficha muestra «dirección con confianza alta».
  - En un PR aparte, un libro paper que la opere, con su control al azar.
  - Solo simulación.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría».

Respuesta: se acepta. Con unos 600 días y 5 pb esperados, t ≈ 2,4: la potencia ronda el 65–70 %, no el 80 %. No se amplía la fracción elegida ni se suma 2025+ para ganar potencia, porque eso cambiaría la prueba después de diseñarla. Un fallo se leerá como «no demostrado». Si el resultado queda cerca del umbral, el siguiente paso es dejar el modelo congelado y medirlo en vivo en paper, no repetirlo con los mismos años.

```propuesta
{"id": "LAB-41", "mecanismo": "La dirección a 2 horas casi nunca es predecible, pero puede serlo en pocas situaciones extremas que se reconocen mirando varios mercados a la vez (flujos que mueven bonos, oro e índice juntos, o un activo que se separa del índice); abstenerse fuera de ellas evita pagar costos en ruido", "referencia": "López de Prado 2018 (Advances in Financial Machine Learning, cap. 3: meta-etiquetado); Geifman y El-Yaniv 2017 (Selective classification for deep neural networks); Gu, Kelly y Xiu 2020 (Empirical asset pricing via machine learning, RFS)", "informacion": "barras SIP de 15 minutos de 15 activos, VWAP de la sesión y VIX de FRED", "frecuencia": "intradía (2 horas)", "variantes": 1, "n_esperado": 600, "sigma": 0.005, "efecto_esperado": 0.0005}
```
