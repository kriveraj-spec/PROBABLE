# LAB-15 · Reversión de corto plazo: 108 reglas en 65 mercados diarios (protocolo)

Autor: Claude. Primer lote del laboratorio automático (`herramientas/lote.py`). Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-15`). Fecha: 2026-12-08.

## Pedido de Rivera

> "continua con las simulaciones y entrenando en el modelo de todos los modos posibles"

LAB-13 probó la tendencia, es decir, seguir el movimiento. Este lote prueba lo opuesto, la **reversión**: apostar contra el movimiento reciente. Es otra fuente de información y otro mecanismo, que se pone a prueba con el mismo filtro global.

## Catálogo (108 reglas, fijo)

- **Familias** (6 especificaciones):
  - `rev`, contra el signo del rendimiento de L días de cada activo;
  - `revx`, contra el rendimiento relativo a la mediana del día entre activos.
  - En ambas, L = 1, 5 y 20.
- **Rebalanceo:** cada 1, 5 o 20 días. **Ponderación:** por volatilidad o igual. **Universo:** todos, acciones o macro.
- **Datos, costos y rf:** los de LAB-13.

## Periodos y criterio

Los mismos de LAB-13:
- **Diseño** 1995–2009. Pasa con Reality Check max-t global, p ajustado < 0,05 y neto > 0.
- **Validación** 2010–2024, solo para las reglas que pasen, con p < 0,05/k y neto > 0.
- **Contraste:** a igual riesgo que el mercado de EE. UU.
- La prueba final sigue sellada.

## Adenda C7

- **"más de 12 variantes: reducir antes de gastar presupuesto de hipótesis":**
  - Es deliberado, igual que en LAB-13. El p ajustado de las 108 reglas es el filtro, así que el costo de probar muchas lo paga el propio lote.
- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta. Con 108 reglas, el máximo t por azar ronda 2,9. Solo pasaría una reversión mucho más fuerte que la publicada para índices, que tras costos suele ser pequeña.
  - Es una **búsqueda exploratoria amplia**. Si nada pasa, la conclusión será "ninguna regla simple de reversión diaria gana con claridad tras costos".

```propuesta
{"id": "LAB-15", "mecanismo": "Reversión de corto plazo: quien provee liquidez cobra por absorber presiones de compra o venta transitorias, y la sobrerreacción a noticias se corrige en días o semanas", "referencia": "Lehmann 1990; Lo y MacKinlay 1990; Nagel 2012", "informacion": "reversión de corto plazo de 65 mercados (rejilla de 108 reglas)", "frecuencia": "diaria", "variantes": 108, "n_esperado": 3780, "sigma": 0.01, "efecto_esperado": 0.0002}
```
