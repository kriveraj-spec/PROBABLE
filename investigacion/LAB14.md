# LAB-14 · La tendencia como complemento del mercado (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-14`). Fecha: 2026-12-08.

## Por qué

En LAB-13 ninguna regla de tendencia le ganó sola al mercado, pero todas se movieron **al revés** que él: correlación de −0,2 a −0,35 y caídas máximas de −9 % a −20 %. Una cartera que **sume** la tendencia al mercado, en vez de reemplazarlo, podría ganar más que el mercado a igual riesgo. Es la idea de "crisis alpha" (Hurst, Ooi y Pedersen 2017).

## Cartera (una sola variante, fija)

- **Tendencia:** el promedio de los pesos de tres reglas lentas y clásicas de la literatura, momentum de 250 días, cruce 50/200 y ruptura de 250 días. Se aplica a los 65 mercados de `lab11.panel_diario`, ponderando por el inverso de la volatilidad de 60 días, con rebalanceo cada 20 días hábiles y los costos y la rf de LAB-13.
- **Combinación:** cada día, exceso del mercado de EE. UU. (Mkt-RF de French) + tendencia × σ_mercado / σ_tendencia. Las dos σ son de los 252 días **anteriores**, así que la combinación es implementable sin mirar el futuro. A igual riesgo, cada pata pesa lo mismo.
- **Sesgo declarado:** la elección de reglas lentas, ponderación por volatilidad, universo amplio y rebalanceo de 20 días coincide con lo que mejor fue en el diseño descriptivo de LAB-13 (1995–2009). Por eso el diseño **no es independiente**, y la decisión recae en la validación 2010–2024, que nunca se abrió para la tendencia diaria.

## Criterio

- **Contraste:** x_t = r_combinación,t · σ_mercado/σ_combinación − r_mercado,t, con σ dentro de cada periodo (igual que LAB-13).
- **Prueba:** bootstrap de bloques estacionario (media de 10 días, 2000 réplicas, semilla 20261208), unilateral.
- **Pasa el diseño (1995–2009):** p < 0,05 y neto medio de la combinación > neto medio del mercado.
- **Pasa la validación (2010–2024):** p < 0,05 y la misma condición. Solo se abre si pasa el diseño.
- **Descriptivo:** Sharpe, caída máxima y correlación de cada pata.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Es cierto y se acepta. Con el efecto esperado (Sharpe de 0,33 a ≈ 0,70 a igual riesgo), el t esperado en 15 años es ≈ 1,7, así que la potencia a p < 0,05 unilateral ronda el 50 %.
  - Se usa una sola variante para no gastar más potencia, y con 15 años por periodo no hay más datos diarios de estos 65 mercados.
  - Si falla, la conclusión será "no se demostró con estos datos", no "el complemento no sirve". Como la combinación tiene un mecanismo publicado, se dejaría a la vigilancia en vivo.

```propuesta
{"id": "LAB-14", "mecanismo": "La tendencia gana en las caídas largas del mercado (crisis alpha) porque los flujos que persiguen precios prolongan las bajadas; sumada al mercado reduce el riesgo más de lo que reduce el rendimiento", "referencia": "Hurst, Ooi y Pedersen 2017; Moskowitz, Ooi y Pedersen 2012", "informacion": "mercado de EE. UU. más tendencia lenta de 65 mercados", "frecuencia": "diaria con rebalanceo mensual", "variantes": 1, "n_esperado": 3780, "sigma": 0.01, "efecto_esperado": 0.00028}
```
