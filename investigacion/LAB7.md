# LAB-7 · Predicción del mercado con volatilidad y tasas (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-7` antes de calcular cualquier resultado con estos datos. Fecha: 2026-12-08.

## Por qué

- Todo lo probado hasta LAB-6 salía del precio o del calendario.
- LAB-7 usa **información de otros mercados**: el precio de la volatilidad (VIX y su estructura de plazos) y las tasas de interés.
- Con eso intenta predecir el exceso del mercado de acciones de EE. UU. del mes siguiente.

## Literatura y expectativa

| Predictor | Base | Expectativa honesta |
|---|---|---|
| VRP (prima de varianza: VIX²/12 − varianza realizada del mes) | Bollerslev, Tauchen y Zhou (2009): predice el rendimiento a 1–4 meses | El candidato más fuerte. R² mensual publicado ≈ 1–2 %. |
| VIX (nivel) | Primas de riesgo variables | Débil por sí solo. |
| TERM (10 años − 3 meses) | Fama y French (1989); Goyal, Welch y Zafirov (2024): la mitad de los predictores falla fuera de muestra | Débil. |
| CREDIT (BAA − AAA) | Ídem | Débil. |
| SLOPE (VIX / VIX a 3 meses) | Johnson (2017); CBOE: la señal solo funciona en las grandes caídas | Muestra corta (desde 2008); potencia muy baja. |
| COMB (promedio de VIX, VRP, TERM y CREDIT) | Rapach, Strauss y Zhou (2010): combinar pronósticos es lo más robusto fuera de muestra | El segundo candidato. |

**Excluido:** el posicionamiento COT de la CFTC. Su sitio bloquea las descargas automáticas con una verificación anti-robots, que no se salta. Queda pendiente de que Rivera lo descargue a mano.

## Datos

- **FRED:** VIXCLS (diario, desde 1990), VXVCLS (VIX a 3 meses, desde dic 2007), GS10, TB3MS, BAA y AAA (promedios mensuales).
- **French:** mercado diario (Mkt-RF + RF) y RF.
- Todo cortado al 2024-12-31.
- **Momento de la información:**
  - El VIX y la varianza realizada se toman al cierre del mes t.
  - Las series mensuales de FRED se retrasan un mes, porque son promedios que se publican después de que el mes termina.
  - El objetivo es el exceso del mercado en t+1.

## Método

- **Pronóstico recursivo** con ventana creciente: MCO univariado de y sobre el predictor, con al menos 60 meses de historia (36 para SLOPE).
- **Referencia:** la media histórica del exceso hasta t, que es la que vencer según Goyal y Welch.
- **Métricas:**
  - R² fuera de muestra (Campbell y Thompson 2008);
  - prueba de Clark y West (2007) sobre f_t = e_ref² − (e_mod² − (ŷ_ref − ŷ_mod)²).
- **Valor económico** (descriptivo): ganancia anual de equivalente cierto para un inversor con γ = 3, peso en acciones entre 0 y 1,5, varianza de 60 meses y costo de SPY por cambio de peso.

## Periodos (por mes objetivo)

| Uso | Periodo |
|---|---|
| Diseño | 1996-01 a 2015-12. SLOPE solo tiene pronósticos desde ≈ 2011. |
| Validación | 2016-01 a 2024-12 (108 meses). Esos rendimientos ya se usaron en laboratorios de precio, pero nunca con estos predictores. |
| Prueba final | Desde 2025: sellada. |

## Criterios

- **Diseño:**
  - Reality Check max-t sobre las series f_t de las 6 variantes, con remuestreo por mes, bloques de media 3, 2000 réplicas y semilla 20261208;
  - se pasa con p ajustado < 0,05 y R²_OOS > 0.
- **Validación**, solo para las variantes que pasen y sin cambios: Clark y West unilateral con p < 0,05/k y R²_OOS > 0.

## Potencia

Con R² = 1 % y 240 meses, el t esperado de Clark y West es ≈ √(240 · 0,01) ≈ 1,55, así que la potencia en diseño es ≈ 0,45. En validación (108 meses) baja a ≈ 0,25. Es la limitación conocida de toda la literatura de predicción del mercado, y se registrará así en el cerebro.
