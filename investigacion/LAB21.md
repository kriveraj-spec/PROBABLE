# LAB-21 · Combinar las dos opiniones de riesgo mensual (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-21`). Fecha: 2026-12-09.

## Por qué

El agente tiene dos modelos de P(caída del mercado > 5 % el próximo mes) que superan a la frecuencia histórica (lección 23): el simulador de escenarios, que es el principal, y la logística progresiva de Codex, que es la segunda opinión. Hoy la segunda opinión solo se muestra. La literatura de combinación de pronósticos ("forecast combination puzzle") sugiere que el **promedio simple** de modelos distintos suele ganarle al mejor de ellos, porque sus errores no coinciden.

## Diseño fijo

- **Datos:** meses de 1970 a 2024, en evaluación secuencial (cada pronóstico usa solo el pasado). El bloque 2025+ sigue sellado.
- **Advertencia:** estos datos ya se usaron para comparar ambos modelos en la revisión del PR #49. No son datos intactos; la novedad es la regla de combinación, que no tiene parámetros libres.
- **Simulador:** `escenarios.simular` con 2000 escenarios por mes y la semilla del mes, como en `herramientas/escenarios.py`.
- **Logística:** `riesgo_aprendido.entrenar(ind, 2024-12)`. Es secuencial por construcción.
- **H1 (única con criterio):** el Brier del promedio simple (sim + log) / 2 es menor que el del simulador.
- **Prueba:** bootstrap por bloques de 12 meses (4000 réplicas, semilla 20261209) de la diferencia de Brier, unilateral, p < 0,05.
- **Descriptivo, sin criterio:** pesos en línea exp(−Σ Brier vencido · 10), fijados aquí; Brier por subperiodo (1970–1994, 1995–2009, 2010–2024).
- **Si H1 pasa:** el decisor usa el promedio como P(caída) principal. **Si no pasa:** el simulador sigue solo y se registra la lección.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta. La mejora esperada del promedio es pequeña frente al ruido de 659 meses con unas 65 caídas.
  - Se corre igual porque es 1 comparación sin parámetros libres.
  - Si no pasa, la conclusión es "no demostrado" y el simulador sigue solo.

```propuesta
{"id": "LAB-21", "mecanismo": "Dos modelos de riesgo con supuestos distintos (remuestreo condicionado a la volatilidad frente a una logística progresiva) cometen errores parcialmente independientes; su promedio reduce la varianza del pronóstico sin añadir sesgo", "referencia": "Bates y Granger 1969; Timmermann 2006 (combinación de pronósticos); Revision_PR49", "informacion": "volatilidad mensual del mercado y exceso del mes siguiente", "frecuencia": "mensual", "variantes": 1, "n_esperado": 659, "sigma": 0.3, "efecto_esperado": 0.0005}
```
