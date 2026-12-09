# LAB-16 · Bajo riesgo: 64 reglas de volatilidad y beta en 65 mercados (protocolo)

Autor: Claude. Segundo lote del laboratorio automático (`herramientas/lote.py`). Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-16`). Fecha: 2026-12-09.

## Por qué

Hasta ahora se probaron precio y dirección (tendencia, reversión, lectores de gráficos), calendario, macro y primas clásicas. Falta una fuente de información distinta: **el riesgo de cada activo**. La anomalía de bajo riesgo dice que los activos tranquilos rinden más por unidad de riesgo que los agitados, porque muchos inversores no pueden apalancarse y compran los volátiles para buscar rendimiento. Es de las anomalías más replicadas, y la meta "ganar más que el mercado a igual riesgo" la mide de forma directa.

## Catálogo (64 reglas, fijo)

- **Familias** (8 especificaciones):
  - `bajavol`: compra el tercio de menor volatilidad de L días;
  - `bajavolx`: lo mismo, y además vende el tercio de mayor volatilidad;
  - `bajabeta` y `bajabetax`: igual que las anteriores, con la beta frente al promedio del universo en lugar de la volatilidad.
  - En todas, L = 60 o 250 días.
- **Rebalanceo:** 5 o 20 días. **Ponderación:** por volatilidad o igual. **Universo:** acciones (49 industrias y 5 mercados) o todos.
- **Datos, costos y rf:** los de LAB-13.

## Periodos y criterio

Los mismos de LAB-13 y LAB-15:
- **Diseño** 1995–2009. Pasa con Reality Check max-t global, p ajustado < 0,05 y neto > 0.
- **Validación** 2010–2024, solo para las reglas que pasen, con p < 0,05/k.
- **Contraste:** a igual riesgo que el mercado de EE. UU.
- La prueba final sigue sellada.

## Adenda C7

- **"más de 12 variantes: reducir antes de gastar presupuesto de hipótesis":**
  - Es deliberado, como en los otros lotes. El p ajustado de las 64 reglas paga su propio costo.
- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta. Entre industrias, el efecto publicado de bajo riesgo es menor que entre acciones individuales, así que esto es una búsqueda exploratoria.
  - Si nada pasa, la conclusión será "el bajo riesgo entre industrias y mercados no gana con claridad a igual riesgo", no que la anomalía no exista.

```propuesta
{"id": "LAB-16", "mecanismo": "Anomalía de bajo riesgo: inversores con restricciones de apalancamiento sobrepagan los activos volátiles o de beta alta, así que los tranquilos rinden más por unidad de riesgo", "referencia": "Frazzini y Pedersen 2014; Baker, Bradley y Wurgler 2011; Blitz y van Vliet 2007", "informacion": "volatilidad y beta de 65 mercados (rejilla de 64 reglas)", "frecuencia": "semanal y mensual", "variantes": 64, "n_esperado": 3780, "sigma": 0.01, "efecto_esperado": 0.0002}
```
