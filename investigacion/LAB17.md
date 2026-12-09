# LAB-17 · El mercado gestionado por volatilidad (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-17`). Fecha: 2026-12-09.

## Por qué

Es lo único que el cerebro comprobó que funciona fuera de muestra. La volatilidad del mes **anticipa el riesgo** del siguiente (lecciones 21 y 23), aunque no su dirección. Si el rendimiento esperado no sube tanto como el riesgo en los meses agitados, exponerse **menos** cuando la volatilidad es alta y **más** cuando es baja da más rendimiento por unidad de riesgo que el mercado.

Antecedente: LAB-10 usó una volatilidad objetivo lenta (12 meses) sobre una cartera de primas. Aquí se usa la especificación original, el mercado de EE. UU. con la volatilidad del mes anterior, en casi un siglo de datos.

## Variantes (3, fijas)

La exposición al mercado del mes t+1 se decide al cierre de t con la volatilidad realizada diaria del mes t (σ_t):

1. `VAR`: exposición ∝ 1/σ_t² (Moreira y Muir 2017).
2. `VOL`: exposición ∝ 1/σ_t.
3. `TERCIL`: exposición 1,5, 1 o 0,5 según el tercil de σ_t en su propia historia (régimen de calma, normal o tensión de `contexto.py`).

En todas, la exposición se normaliza con la mediana de σ de los 10 años anteriores (escala ex ante) y se limita a [0, 2], sin apalancamiento mayor a 2×. El costo es 0,03 % por unidad de cambio de exposición. Rendimiento: exposición × exceso del mercado (Mkt-RF de French).

## Periodos

- **Diseño:** 1937–1975 (los primeros 10 años sirven solo de historia para la escala).
- **Validación:** 1976–2024, solo para las variantes que pasen.
- La prueba final sigue sellada.

## Criterio

- **Contraste** (meta: ganar más que el mercado a igual riesgo): x_t = r_t · σ_mercado/σ_estrategia − r_mercado,t, mensual, con σ dentro de cada periodo.
- **Pasa el diseño:** Reality Check max-t sobre las 3 variantes, p ajustado < 0,05 y exceso medio > 0.
- **Pasa la validación:** p bruto < 0,05/k y exceso medio > 0.
- Bootstrap de bloques de media 3 meses, 2000 réplicas, semilla 20261208.

## Adenda C7

- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Se acepta. La mejora de Sharpe publicada para el mercado es de ≈ 0,1 a 0,15 anual. Con 39 años de diseño, eso da un t esperado de ≈ 0,8–1,2, así que la potencia es baja.
  - Se usa la historia más larga disponible, y solo 3 variantes, para no diluirla más.
  - Si falla, la conclusión será "no se demostró", no "la gestión por volatilidad no sirve". Su valor para **controlar el riesgo** ya está demostrado por las lecciones 21 y 23, y el decisor ya lo usa para dimensionar.

```propuesta
{"id": "LAB-17", "mecanismo": "La volatilidad es persistente y el rendimiento esperado no sube en proporción al riesgo cuando el mercado se agita; reducir exposición en meses volátiles mejora el rendimiento por unidad de riesgo", "referencia": "Moreira y Muir 2017; Fleming, Kirby y Ostdiek 2001; Barroso y Santa-Clara 2015", "informacion": "volatilidad realizada del mes anterior del mercado de EE. UU.", "frecuencia": "mensual", "variantes": 3, "n_esperado": 468, "sigma": 0.045, "efecto_esperado": 0.003}
```
