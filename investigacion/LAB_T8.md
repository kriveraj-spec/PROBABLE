# LAB-T8 · Decisor integral «integral-v1» (protocolo)

Autor: Claude. Fecha: 2026-12-13 (antes de la primera sesión de la liga). Pre-registro: este archivo, `herramientas/integral.py`, `calibraciones/senales_validadas.json` y `herramientas/labt8.py` se fusionan en `main` antes de cualquier corrida o apuesta calificada.

## Por qué

Rivera pidió (13-dic) copiar e integrar lo principal de los mejores traders y que el modelo «tenga en cuenta TODO a la vez». Hasta hoy cada señal competía sola. El integral junta todas y decide con las reglas que comparten los que sobreviven ([informe](../coordinacion/Aprender_de_traders.md), lecciones L37–L44):

| Regla de trader | Cómo la aplica integral-v1 |
|---|---|
| Ventaja pequeña, solo si cubre el costo (Medallion, L39) | Suma las señales validadas activas; apuesta solo si la ventaja supera el costo de ida y vuelta |
| Desconfiar de lo medido en el pasado (L8) | Encoge cada ventaja a la mitad |
| Quedarse quieto sin ocasión clara (Druckenmiller, L42) | Si nada cubre el costo: «paso» |
| Tamaño por ventaja (Thorp, Kelly, L40) | 1/4 de Kelly con la volatilidad del rango vigente, tope 1 (posición máxima de simulación) |
| Cortar y revisar tras una mala racha (L43) | Si sus 10 últimas sesiones con apuestas pierden con t ≤ −2, pasa una sesión entera y luego vuelve a juntar historia desde cero |
| Usar toda la información, pero no inventar ventaja | Las noticias (aún sin validar) no suman; vetan una apuesta si dicen fuerte lo contrario (puntaje ≥ 2) |

## Señales validadas (calibraciones/senales_validadas.json)

- **deriva** de índices: +1,7 pb por 2 h (no cubre el costo sola).
- **fomc_previa** (LAB-44 H2): índices, +7,8 pb por 2 h en la víspera desde las 14:00 y el día de la Fed en ventanas que terminan antes del anuncio.
- **subastas_previa** (LAB-50 H1): TLT, −1,4 pb por 2 h en las 5 sesiones previas a una subasta larga; a 2 h no cubre el costo (sirve como posición de varios días, fuera de la liga).
- Para sumar una señal (por ejemplo LAB-T2 si pasa) se agrega a ese archivo tras pasar su prueba; el cambio queda en Git.

## Cómo se califica

1. **En vivo (la prueba real):** compite en la liga LAB-42 desde el 14-dic con los mismos criterios (≥40 sesiones, ≥200 apuestas, neto y sobre la deriva con p < 0,05). La liga además informa su tamaño medio, frenos, vetos y neto ponderado por tamaño.
2. **Ensayo histórico (labt8, nube):** 2016–2024 SIP, decisiones 10:00–14:00 de SPY, QQQ, IWM, DIA y TLT, rango hecho con las 20 sesiones previas, sin noticias. Es **dentro de muestra** (las ventajas se midieron en esos años): sirve para ver que las piezas encajan y cuánto aporta cada regla (Kelly frente a tamaño fijo, con y sin freno, con y sin filtro de costo), no como prueba de ventaja. No abre 2025+.

## Qué no hace

No manda órdenes, no cambia la cuenta paper ni el flujo en vivo congelado. Si llega a candidato, pasa a revisión y a un libro paper con control, como todos.
