# LAB-18 · Cuenta del agente: tamaño por riesgo combinado con tendencia (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-18`). Fecha: 2026-12-09.

## Por qué

La cuenta con tamaño por riesgo (PR #54) protege la cuenta, pero gana menos, porque reduce la exposición incluso en mercados alcistas tranquilos. La tendencia lenta (LAB-14) fue el mejor candidato del laboratorio. La hipótesis es que el agente gane más por unidad de riesgo si **solo reduce el tamaño cuando el riesgo es alto y además el mercado está bajo su tendencia**, que es cuando se concentran las caídas grandes.

## Variantes (3, fijas)

Mercado de EE. UU. diario (Mkt-RF + RF de French). La exposición del día d+1 se decide con datos hasta d:

1. `TAMANO`: exposición = tamaño del pronóstico, min(1, 2 % / pérdida del escenario malo a 5 días), con el VIX (la cuenta de PR #54).
2. `TENDENCIA`: exposición 1 si el mercado está sobre su media de 200 sesiones y 0,5 si está bajo.
3. `AGENTE`: exposición 1 si el mercado está sobre su media de 200; si está bajo, el tamaño por riesgo.

Detalles comunes:
- La distribución de z para el tamaño se calibra solo con el periodo de diseño.
- Costo 0,05 % por unidad negociada y banda de rebalanceo de 0,10.

## Periodos y criterio

- **Diseño:** 1991–2009, porque el VIX empieza en 1990 y la media de 200 necesita un año.
- **Validación:** 2010–2024, solo para las variantes que pasen.
- La prueba final sigue sellada.
- **Contraste (meta: ganar más que el mercado a igual riesgo):** x = r · σm/σs − rm, mensual.
- **Pasa el diseño:** Reality Check max-t sobre las 3 variantes, con p ajustado < 0,05 y exceso medio > 0.
- **Pasa la validación:** p < 0,05/k y exceso medio > 0.
- **Bootstrap:** bloques de media 3 meses, 2000 réplicas.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta, porque 19 años de diseño dan poca potencia para una mejora de Sharpe de ≈ 0,1–0,2.
  - Aun así se corre, porque es la política que el agente usará en vivo. Si no pasa, la cuenta del agente queda con `TAMANO` (control de pérdidas demostrado), no con una combinación sin evidencia, y la conclusión será "no demostrado".

```propuesta
{"id": "LAB-18", "mecanismo": "Las caídas grandes se concentran cuando el riesgo es alto y el mercado está bajo su tendencia; reducir exposición solo entonces conserva la subida de los mercados alcistas y evita parte de las caídas", "referencia": "Faber 2007; Moreira y Muir 2017; Harvey et al. 2018 (Man Group, volatility targeting)", "informacion": "VIX diario y media de 200 sesiones del mercado de EE. UU.", "frecuencia": "diaria", "variantes": 3, "n_esperado": 228, "sigma": 0.045, "efecto_esperado": 0.003}
```
