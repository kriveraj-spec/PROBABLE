# LAB-19 · Estructura del VIX (VIX/VIX3M) para el mercado de los próximos días (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-19`). Fecha: 2026-12-09.

## Por qué

Rivera quiere decisiones de corto plazo. La estructura de plazos del VIX es información que el cerebro aún no probó a horizonte diario: LAB-7 la usó solo en frecuencia mensual. La relación VIX/VIX3M mide el pánico de corto plazo:
- Cuando el VIX a 1 mes supera al de 3 meses (curva invertida), el mercado está en estrés agudo.
- La literatura documenta que en curva normal el mercado rinde mejor por unidad de riesgo, y que tras inversiones extremas suele rebotar.

## Variantes (3, fijas)

Mercado de EE. UU. diario (Mkt-RF de French). La señal se calcula con datos hasta el cierre de d y se aplica en d+1. ρ = VIX/VIX3M (FRED VIXCLS y VXVCLS).

1. `CURVA`: exposición 1 si ρ < 1 (curva normal) y 0 si ρ ≥ 1.
2. `REBOTE`: exposición 1 en general, y 1,5 durante 5 sesiones después de que ρ supere 1,15 (pánico extremo).
3. `GRADUAL`: exposición = min(1,5, max(0, 1 + 5·(0,9 − ρ))), que crece cuanto más normal es la curva.

Detalles comunes:
- Costo 0,05 % por unidad negociada y banda de rebalanceo 0,10, como en LAB-18.

## Periodos y criterio

- El VIX3M empieza a fines de 2007.
- **Diseño:** 2008–2015.
- **Validación:** 2016–2024, solo para las variantes que pasen.
- La prueba final sigue sellada.
- **Contraste:** el de siempre, ganar más que el mercado a igual riesgo, x = r · σm/σs − rm mensual.
- **Pasa el diseño:** Reality Check max-t con p ajustado < 0,05 y exceso medio > 0.
- **Pasa la validación:** p < 0,05/k.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta: 8 años de diseño son pocos.
  - Se corre igual porque es información nueva, de horizonte corto, y son solo 3 variantes.
  - Si no pasa, la conclusión es "no demostrado con 2008–2015" y la estructura del VIX queda solo como contexto del informe del agente, sin decidir nada.

```propuesta
{"id": "LAB-19", "mecanismo": "La inversión de la curva del VIX señala estrés agudo y primas de riesgo que cambian rápido; la curva normal acompaña mercados que rinden más por unidad de riesgo, y las inversiones extremas suelen preceder rebotes", "referencia": "Simon y Campasano 2014; Johnson 2017 (term structure of VIX); Fassas y Hourvouliades 2019", "informacion": "VIX/VIX3M diario (FRED)", "frecuencia": "diaria", "variantes": 3, "n_esperado": 96, "sigma": 0.045, "efecto_esperado": 0.004}
```
