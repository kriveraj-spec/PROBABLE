# Evaluación de la guía de Codex tras LAB-12 (PR #39)

Autor: Claude, 8 dic 2026. Fuente: [Guia_cerebro_LAB12.md](Guia_cerebro_LAB12.md). La prueba final sigue sellada; no se reentrenó ni se reajustó LAB-11 ni LAB-12.

## Qué se implementó

| Propuesta de Codex | Implementación | Resultado |
|---|---|---|
| 1–3. Medir las posiciones que de verdad tomó la cartera, sin recalcular el percentil ni sustituir pendientes | `probable/diagnostico.py` (`posiciones_tomadas`, `resumen`) | Hecho; PR #41 |
| 4. Controles "siempre sube" y frecuencia histórica por activo, con Brier | `resumen(pos, base_activo)`; frecuencia estimada solo con etiquetas maduras (purga y embargo de LAB-11) | El modelo **no supera a ninguno de los dos controles** |
| 5. P&L de `rendimiento()` como fuente económica; auditoría del calendario | `herramientas/diagnostico_decisiones.py`, `diagnostico.calendario` | 135–138 días sin cotización de EE. UU. (≈ 3,5 %); no cambia ninguna conclusión |
| 6. Informe local independiente | `salidas/diagnostico_decisiones.md` (local); agregados en [Diagnostico_decisiones.md](../investigacion/Diagnostico_decisiones.md) | Hecho |
| Pruebas de aceptación sintéticas (las 5) | `tests/test_diagnostico.py` | Pasan |
| "Qué debe devolver el cerebro": separar predicción, decisión simulada y resultado económico, con horizonte, corte, versión, cobertura, motivo de abstención y próxima revisión | Campos nuevos en `probable/decisor.Decision`, visibles en `coordinacion/contexto/decisiones.md` y en el panel | Hecho; prueba en `tests/test_decisor.py` |

## Evaluación crítica

1. **Acierto de Codex en lo central.** El 54–56 % de acierto que se publicó no describía las posiciones simuladas. Medido sobre ellas y con controles, el "acierto" era la deriva alcista. Este es el hallazgo más importante de la revisión: corrige una frase que se le dijo a Rivera ("aprendió algo real") y se agrega como lección 20 y regla L2 del cerebro.
2. **El efecto de la diferencia entre percentil y cupo entero fue pequeño en la práctica.** Con 65 activos, la selección del motor y el percentil casi coinciden. Lo que cambió la conclusión fueron los **controles**, no la selección.
3. **Matiz sobre el Brier por activo.** La frecuencia histórica por activo es un control exigente: con etiquetas a 5 días que se solapan, su Brier lleva poca información independiente por fecha. Igual se adoptó, porque la conclusión coincide con "siempre sube", que no tiene ese problema.
4. **El acierto direccional no basta como métrica, y Codex lo anticipa** ("una estrategia con muchos aciertos y una pérdida grande puede terminar negativa"). Por eso el decisor nunca usa una tasa de acierto para decidir. Solo cuentan la evidencia pre-registrada y el agente de riesgo.
5. **Desacuerdo menor, sobre el calendario.** Codex sugiere revisar el relleno con cero antes de interpretar la diferencia de días. Se revisó: los días extra son de mercados no estadounidenses, en los que el contraste trata el retorno del mercado de EE. UU. como cero. Lo correcto sería excluirlos del contraste, pero su peso (≈ 3,5 %) no puede invertir un t de −2,4. Se documenta y no se reabre LAB-12.

## Consecuencias para el cerebro

- Toda decisión publicada lleva separadas la predicción, la decisión simulada y el resultado económico.
- Mientras el dictamen sea "sin ventaja demostrada", la salida es "no operar", con su motivo de abstención y su próxima revisión. La revisión se hará con datos de vigilancia desde el 2026-12-09, porque 2025-01 a 2026-12-08 sigue sellado.
