# LAB-22 · ¿El crédito añade información de riesgo a la volatilidad? (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-22`). Fecha: 2026-12-09.

## Por qué

La lección 26 dice que una mejora de riesgo necesita información distinta de la volatilidad. El diferencial de crédito corporativo (Baa − Aaa de Moody's, FRED) mide el miedo a impagos y el estrés financiero. En LAB-7 se probó para predecir la **dirección**, sin éxito. Nunca se probó para predecir el **riesgo de caída** condicionado a la volatilidad, que es lo que el agente sí usa. Gilchrist y Zakrajšek (2012) muestran que el exceso de diferencial anticipa contracciones.

## Diseño fijo

- **Datos:** meses de 1970 a 2024, en evaluación secuencial. El bloque 2025+ sigue sellado. Estos meses se usaron antes, pero el crédito nunca se probó para el riesgo.
- **Evento:** exceso del mercado del mes siguiente menor que −5 %.
- **Modelos:** logística progresiva idéntica a la de Codex (`riesgo_aprendido`: paso 0,3/√(1+n/24), penalización 0,01, rasgos recortados a ±3).
  - **Base:** solo la volatilidad, log(vol/0,15).
  - **V1, nivel:** volatilidad más el diferencial estandarizado con su media y desviación históricas hasta el mes anterior (z expansiva, mínimo 60 meses).
  - **V2, cambio:** volatilidad más el cambio del diferencial en 3 meses, estandarizado igual.
- El diferencial usa el promedio mensual retrasado un mes, como en `contexto.indicadores`, porque se publica después.
- **H1 y H2:** el Brier de V1 (y de V2) es menor que el de la base.
- **Prueba:** bootstrap por bloques de 12 meses (4000 réplicas, semilla 20261209), unilateral. Cada hipótesis pasa con p < 0,025 (Bonferroni para 2).
- **Si alguna pasa:** se registra como validada en diseño. Solo entra al agente tras confirmarse en vivo, porque no quedan datos históricos intactos.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta. Con unas 65 caídas en 659 meses, solo una mejora grande de Brier sería detectable.
  - Se corre porque son 2 comparaciones con la regla de aprendizaje de Codex, sin parámetros libres nuevos.
  - Si no pasa, la conclusión es "no demostrado" y el crédito no entra al riesgo.

```propuesta
{"id": "LAB-22", "mecanismo": "El diferencial de crédito corporativo refleja el estrés financiero y el riesgo de impago que el mercado de bonos percibe antes que el de acciones; añade información de cola que la volatilidad realizada no contiene", "referencia": "Gilchrist y Zakrajšek 2012 (exceso de diferencial); lección 26", "informacion": "diferencial Baa-Aaa de Moody's (FRED), volatilidad mensual", "frecuencia": "mensual", "variantes": 2, "n_esperado": 659, "sigma": 0.3, "efecto_esperado": 0.001}
```
