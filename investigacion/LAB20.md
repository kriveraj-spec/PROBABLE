# LAB-20 · Validación de las alertas horarias de caída en SPY, 2022–2024 (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-20`). Fecha: 2026-12-09. Continúa el PR #60 de Codex.

## Por qué

En diseño (2016–2021, 7459 horas, 54 caídas), el aprendiz combinado de Codex (`probable/riesgo_corto.py`) anticipó las caídas de más de 1 % en una hora mejor que la frecuencia histórica (IC 95 % de la diferencia de Brier: −0,00086 a −0,00012). Este protocolo comprueba **sin cambiar nada** si eso se sostiene fuera de muestra.

## Diseño fijo

- **Datos:** el mismo parquet SIP de 15 minutos de SPY, solo hasta el cierre del 31/12/2024. El bloque 2025+ sigue sellado.
- **Modelo:** el mismo `evaluar(precios, "hora", corte, 0.01)` con los mismos parámetros. El aprendiz sigue aprendiendo en línea desde 2016, porque así funcionaría en vivo, pero **solo se evalúan las ventanas que empiezan desde el 01/01/2022**.
- **H1 (principal):** el Brier de `combinada` es menor que el de `historica`.
- **H2:** el Brier de `combinada` es menor que el de `normal`, una referencia sin aprendizaje.
- **Prueba:** bootstrap por día (4000 réplicas, semilla 20261209) de la diferencia de Brier, unilateral. Cada hipótesis pasa con p < 0,025 (Bonferroni para 2).
- **Descriptivo, sin criterio:** alertas, detectadas, falsas y omitidas con el umbral de aviso de 10 % del PR #60.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta como riesgo. Con ≈ 3700 horas y ≈ 30 caídas, una mejora de Brier como la del diseño se detecta solo a medias.
  - Se corre porque son 2 comparaciones sin parámetros libres.
  - Si H1 falla, la conclusión es "no confirmado fuera de muestra" y las alertas horarias no entran al agente.

```propuesta
{"id": "LAB-20", "mecanismo": "La volatilidad intradía es persistente: la probabilidad de una caída grande en la próxima hora crece con la volatilidad reciente, y un aprendiz que combina referencias por su error vencido la estima mejor que la frecuencia histórica", "referencia": "Andersen y Bollerslev 1997 (volatilidad intradía); Vovk 2001 (combinación por pérdida acumulada); PR #60", "informacion": "barras de 15 minutos de SPY (SIP), volatilidad reciente", "frecuencia": "horaria", "variantes": 2, "n_esperado": 3700, "sigma": 0.08, "efecto_esperado": 0.0004}
```
