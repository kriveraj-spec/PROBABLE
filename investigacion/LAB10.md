# LAB-10 · Cartera de primas de riesgo con riesgo controlado (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-10` antes de calcular ningún rendimiento de cartera. Fecha: 2026-12-08.

## Cambio de objetivo (aprobado por Rivera el 8 dic 2026)

- LAB-1 a LAB-9 buscaron **anomalías**, es decir, formas de ganarle al mercado. Ninguna sobrevive después de 2010.
- Rivera aprobó buscar también **primas de riesgo**: pagos que el mercado ofrece por asumir un riesgo que otros no quieren. Persisten porque son compensación, no ineficiencia (Ilmanen 2011; Asness, Moskowitz y Pedersen 2013; Koijen et al. 2018).
- La pregunta cambia de "¿hay una señal que gane?" a "¿se puede cobrar un conjunto de primas con mejor relación retorno/riesgo que solo tener acciones, controlando las caídas?".
- La comparación contra "solo acciones" es la vara honesta, porque es lo que Rivera podría hacer sin ningún sistema.

## Primas (mensuales, en exceso de la tasa libre de riesgo)

| Prima | Construcción | Fuente | Desde |
|---|---|---|---|
| ACCIONES | Mercado de EE. UU. | French | 1926 |
| PLAZO | Bono del Tesoro a 10 años, rendimiento total reconstruido (LAB-8) | FRED | 1962 |
| CARRY | 8 divisas G10 frente al dólar: compra las 3 de mayor tasa corta a 3 meses y vende las 3 de menor; cobra la variación al contado más el diferencial | FRED (OCDE) | 1982 |
| VOLATILIDAD | Venta de varianza del S&P 500 a 1 mes: ((VIX − 1 punto)² − varianza realizada) / (2·VIX), por unidad de nocional vega | FRED (VIX) + French | 1990 |

- La prima de volatilidad es una aproximación (Carr y Wu 2009). La auditoría la comparó con el índice PUT de CBOE (venta real de puts) en 2007–2009, dentro del diseño: correlación 0,66.
- El índice PUT solo tiene datos diarios desde 2007 y no sirve para el diseño.
- Las tasas de la OCDE son promedios mensuales: se usan como nivel conocido al cierre del mes, no como rendimiento.

## Carteras (3 variantes, cerradas)

| Variante | Regla |
|---|---|
| RP_IGUAL | Igual riesgo: cada prima pesa 10 % / su volatilidad de 36 meses (tope 2), dividido entre 4 |
| RP_TENDENCIA | Igual que RP_IGUAL, pero cada prima se mantiene solo si su exceso de 12 meses es positivo (freno contra caídas) |
| RP_VOLOBJ | RP_IGUAL escalada para apuntar a 10 % de volatilidad anual con la volatilidad de 12 meses de la cartera (Moreira y Muir 2017) |

- **Costos por unidad de peso que cambia:** 0,10 % en acciones, bonos y divisas, y 0,20 % en volatilidad. A eso se suma la rotación interna del carry.
- El costo de abrir y mantener la venta de varianza ya está en el punto de volatilidad que se resta.

## Periodos (por mes objetivo)

| Uso | Periodo |
|---|---|
| Diseño | 1994-01 a 2009-12 (192 meses; primer mes con las 4 primas y 36 meses de historia) |
| Validación | 2010-01 a 2024-12 (180 meses) |
| Prueba final | desde 2025: sellada |

El periodo de validación ya se usó en LAB-8 y LAB-9 para otras estrategias en parte de estos mercados, pero nunca para primas ni carteras de primas.

## Criterios

- **Contraste principal:** x_t = r_cartera,t · (σ_acciones / σ_cartera) − r_acciones,t, con σ calculada dentro del periodo. La media de x es σ_acciones × (Sharpe cartera − Sharpe acciones), así que x > 0 equivale a un Sharpe mayor que solo acciones.
  - Se aplica Reality Check max-t y SPA sobre las 3 variantes (remuestreo por mes, bloques de media 3, 2000 réplicas, semilla 20261208).
  - **Limitación conocida:** ignora la incertidumbre de estimar σ (Ledoit y Wolf 2008 la tratan mejor).
- **Diseño:** pasan las variantes que cumplen las tres condiciones:
  1. p ajustado < 0,05;
  2. exceso neto medio > 0;
  3. caída máxima menor que la de solo acciones.
- **Validación,** para las que pasen y sin cambios: p unilateral de x < 0,05/k y exceso neto medio > 0.
- **Descriptivo:**
  - Sharpe de cada prima;
  - correlaciones;
  - peor mes;
  - caída máxima;
  - comportamiento en 2008 y en 2020 (este último solo dentro de la validación, y solo si se abre).

## Potencia

- Sharpe esperado de una cartera de primas diversificada ≈ 0,7–0,9, frente a ≈ 0,4–0,5 de solo acciones, con una correlación de ≈ 0,5.
- El error estándar de la diferencia de Sharpe en 15 años es ≈ 0,25, así que el t esperado es ≈ 1,5 y la potencia ≈ 0,45. Es la misma limitación de siempre y se registra así.

## Riesgo declarado

- La venta de volatilidad y el carry pierden mucho y de golpe en las crisis: carry en 2008, volatilidad en 2008 y en febrero de 2018.
- Si una variante pasa, el agente de riesgo (C4) y la vigilancia (C5) tendrían que controlarla en paper trading, con un límite de caída antes de operar.

## Adenda previa a los resultados: aviso de potencia del cerebro (C7)

- El revisor de propuestas (`propuestas.revisar`) marcó la propuesta como **"potencia insuficiente"**: con σ ≈ 3 % mensual, 192 meses y un efecto esperado de 0,6 % mensual en el contraste de Sharpe, el efecto no se detectaría de forma fiable.
- Por error, la cadena de comandos siguió y etiquetó igual. Se corrige **antes de mirar ningún resultado** moviendo la etiqueta a este commit.
- **Decisión:** el estudio sigue como **exploratorio de baja potencia**.
  - Un fracaso **no refuta** las primas de riesgo y se registrará como "no concluyente por potencia".
  - Un éxito sería evidencia fuerte, justamente porque la potencia es baja.
- En la próxima versión, el revisor C7 debe detener la etiqueta automáticamente (Debilidades n.º 15).
