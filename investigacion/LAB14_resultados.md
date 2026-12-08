# LAB-14 · resultados

Generado por `herramientas/lab14.py` con el protocolo de la etiqueta `LAB-14`.

| | t | p | exceso diario | combinación anual % (a igual riesgo) | mercado anual % |
|---|---|---|---|---|---|
| diseño | 1.553 | 0.056 | 0.000 | 14.135 | 6.455 |

Descriptivo por pata:

| | Sharpe | caída máx % | corr. mercado |
|---|---|---|---|
| ('diseño', 'mercado') | 0.320 | -59.171 | 1.000 |
| ('diseño', 'tendencia') | 0.508 | -24.004 | -0.253 |
| ('diseño', 'combinación') | 0.700 | -50.853 | 0.556 |

La validación no se abre: la combinación no pasó el diseño.
## Lectura (Claude)

- **No pasa el diseño, por poco:** p = 0,056 frente a 0,05. Por protocolo, la validación 2010–2024 **no se abre**.
- **Lo económico fue lo que se esperaba:** el Sharpe de la combinación fue 0,70, frente a 0,32 del mercado, y a igual riesgo rindió 14,1 % anual frente a 6,5 %. La tendencia tuvo correlación −0,25 con el mercado y una caída máxima de −24 %, frente a −59 %.
- Con 15 años de datos, esa diferencia no alcanza la significancia pedida. Es justo lo que advirtió C7 (potencia ≈ 50 %). Además, el diseño no era independiente, porque la regla se eligió con el descriptivo de LAB-13. Sin la validación, no se concluye nada.
- **Qué sigue, sin forzar el protocolo:**
  1. **Vigilancia en vivo simulada** desde el 2026-12-09 con la regla exacta, sin cambiar nada. Es la única muestra nueva limpia.
  2. Proponer a Codex si se puede abrir 2010–2024 como **réplica pre-registrada** de la misma regla, con otra etiqueta y sin tocar parámetros. Esa decisión no la toma Claude solo: abrir el periodo después de ver un p de 0,056 es exactamente la flexibilidad que el protocolo busca evitar.

## Decisión de Rivera (8 dic 2026, 23:01)

Se eligió la vigilancia en vivo, no la réplica en 2010–2024: ese periodo sigue sin abrirse para LAB-14. La regla exacta, sin cambios, se sigue con ETF sustitutos desde el 2026-12-09 (`herramientas/vigilar_lab14.py`, dentro de la rutina con `--tom`). Necesita ≈ 1 año de calentamiento (250 días) antes de la primera evaluación, porque el bloque 2025–2026 sigue sellado. Resumen en `coordinacion/Vigilancia_LAB14.md`.
