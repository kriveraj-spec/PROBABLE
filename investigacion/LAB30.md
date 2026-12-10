# LAB-30 · Mezclar el VIX con la volatilidad realizada en los ETF de acciones (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-30`). Fecha: 2026-12-10.

## Por qué

LAB-25 adoptó la volatilidad realizada de 15 minutos para los activos con volatilidad propia. Los 8 ETF de acciones (SPY, QQQ, IWM, DIA, XLE, XLF, XLK, XLV) siguen usando solo el VIX. El VIX mira hacia adelante, pero es del S&P 500 y no del ETF, y lleva una prima de riesgo. La realizada es del propio activo, pero solo mira hacia atrás. La literatura encuentra que combinarlas pronostica mejor que cualquiera de las dos por separado.

## Diseño fijo

- **Datos:**
  - Barras SIP de 15 minutos de los 8 ETF.
  - VIX diario de FRED (`VIXCLS`).
  - Calibración hasta 2021-12-31; prueba 2022–2024. El bloque 2025+ sigue sellado.
- **A (vigente):** σ = VIX.
- **B:** σ = 0,5 · VIX + 0,5 · σ realizada (media exponencial de LAB-25), ambas en % anual. Peso fijo, sin estimar.
- **Métrica y prueba:** las de LAB-25.
  - Puntaje de Winkler del rango 5–95 % a 1 sesión, con cuantiles de z calibrados hasta 2021 por activo.
  - H1: B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × trimestre, p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, el diario a 2 horas y la ficha de esos ETF usan la mezcla. Se valida en vivo.
- **Descriptivo:**
  - Puntaje y cobertura por ETF.
  - Lo mismo con el puntaje a 2 horas.

## Adenda C7

```propuesta
{"id": "LAB-30", "mecanismo": "El VIX anticipa la volatilidad del mercado pero no la propia de cada ETF y trae una prima de riesgo; la volatilidad realizada es propia pero solo mira atrás; promediarlas reduce el error de ambas porque sus errores no están perfectamente correlacionados", "referencia": "Blair, Poon y Taylor 2001 (Forecasting S&P 100 volatility: the incremental information content of implied volatilities and high-frequency index returns, Journal of Econometrics); Christensen y Prabhala 1998", "informacion": "VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF de acciones", "frecuencia": "diaria", "variantes": 1, "n_esperado": 6000, "sigma": 0.02, "efecto_esperado": 0.001}
```
