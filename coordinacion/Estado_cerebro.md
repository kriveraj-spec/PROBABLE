# Estado del cerebro de PROBABLE

Generado automáticamente por `probable/explicador.py` a partir de `coordinacion/registro_hipotesis.json`. No editar a mano.

**Conclusión: sin ventaja demostrada.** Se han probado 7 hipótesis (74 variantes en diseño) y 5 quedaron descartadas. Por eso PROBABLE no recomienda ninguna operación, ni siquiera ficticia.

Cómo se decide: una hipótesis empieza con una probabilidad del 5 % de tener ventaja real. Superar el diseño no la sube, porque con esos datos se eligió. Solo los periodos que no se usaron para diseñarla la suben. La próxima hipótesis que llegue a la prueba final necesitará p < 0.0304.

## Hipótesis

### G01-v1: Rechazo de nivel en velas de 15 min (SPY)

Usa precio propio, con frecuencia intradía.
En diseño la superó: p = 0.001 (umbral 0.05), exceso medio +0.020 %, 1 variante(s). Diseño prometedor.
En validación (fuera de muestra) no la superó: p = 0.2 (umbral 0.05), exceso medio +0.010 %, 1 variante(s). Validación SIP no confirma; IEX cambia de signo.
Probabilidad prudente de ventaja real: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/G01_v1_resultados.md`.

### G01-v2: G01 sin la vela de 9:30, 10 ETF

Usa precio propio, con frecuencia intradía.
En diseño no la superó: p = 0.65 (umbral 0.05), exceso medio -0.009 %, 1 variante(s).
Probabilidad prudente de ventaja real: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/G01_v2_resultados.md`.

### LAB-1: 24 reversiones diarias con filtros de régimen

Usa precio propio, con frecuencia diaria.
En diseño no la superó: p = 0.99 (umbral 0.05), exceso medio +0.000 %, 24 variante(s).
Probabilidad prudente de ventaja real: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/Laboratorio_resultados.md`.

### LAB-2/3: 36 variantes intradía de momentum y rupturas (Codex)

Usa precio y volumen propios, con frecuencia intradía.
En diseño no la superó: p = 0.86 (umbral 0.05), exceso medio +0.012 %, 36 variante(s).
Probabilidad prudente de ventaja real: 2.7 %. Decisión: **descartar**. Detalle en `coordinacion/Impulso_revision.md`.

### LAB-4: Rotación, tendencia y calendario

Usa fuerza relativa y calendario, con frecuencia mensual.
En diseño no la superó: p = 0.67 (umbral 0.05), exceso medio +0.420 %, 12 variante(s). Potencia baja: 58 meses.
Probabilidad prudente de ventaja real: 3.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB4_resultados.md`.

### LAB-5-TOM: Cambio de mes del mercado de EE. UU. con historia larga

Usa calendario con historia larga (1926-2024), con frecuencia mensual.
Todavía no tiene resultados.
Probabilidad prudente de ventaja real: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB5.md`.

### LAB-5-IND: Momentum de 10 industrias con historia larga

Usa fuerza relativa de industrias con historia larga, con frecuencia mensual.
Todavía no tiene resultados.
Probabilidad prudente de ventaja real: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB5.md`.
