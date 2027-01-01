# Estado del cerebro de PROBABLE

Generado automáticamente por `probable/explicador.py` a partir de `coordinacion/registro_hipotesis.json`. No editar a mano.

**Conclusión: sin ventaja demostrada.** Se han probado 161 hipótesis (10320 variantes en diseño) y 138 quedaron descartadas. El informe es descriptivo. La vigilancia simulada requiere una decisión independiente.

El modelo parte de una previa del 5 %. Sus estimaciones no son tasas de acierto calibradas. Superar el diseño no la sube, porque con esos datos se eligió. Solo los periodos que no se usaron para diseñarla la suben. La próxima hipótesis que llegue a la prueba final necesitará p < 0.0304.

## Hipótesis

### G01-v1: Rechazo de nivel en velas de 15 min (SPY)

Usa precio propio, con frecuencia intradía.
En diseño la superó: p = 0.001 (umbral 0.05), exceso medio +0.020 %, 1 variante(s). Diseño prometedor.
En validación (fuera de muestra) no la superó: p = 0.2 (umbral 0.05), exceso medio +0.010 %, 1 variante(s). Validación SIP no confirma; IEX cambia de signo.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/G01_v1_resultados.md`.

### G01-v2: G01 sin la vela de 9:30, 10 ETF

Usa precio propio, con frecuencia intradía.
En diseño no la superó: p = 0.65 (umbral 0.05), exceso medio -0.009 %, 1 variante(s).
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/G01_v2_resultados.md`.

### LAB-1: 24 reversiones diarias con filtros de régimen

Usa precio propio, con frecuencia diaria.
En diseño no la superó: p = 0.99 (umbral 0.05), exceso medio +0.000 %, 24 variante(s).
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/Laboratorio_resultados.md`.

### LAB-2/3: 36 variantes intradía de momentum y rupturas (Codex)

Usa precio y volumen propios, con frecuencia intradía.
En diseño no la superó: p = 0.86 (umbral 0.05), exceso medio +0.012 %, 36 variante(s).
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `coordinacion/Impulso_revision.md`.

### LAB-4: Rotación, tendencia y calendario

Usa fuerza relativa y calendario, con frecuencia mensual.
En diseño no la superó: p = 0.67 (umbral 0.05), exceso medio +0.420 %, 12 variante(s). Potencia baja: 58 meses.
Estimación interna de ventaja: 3.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB4_resultados.md`.

### LAB-5-TOM: Cambio de mes del mercado de EE. UU. con historia larga

Usa calendario con historia larga (1926-2024), con frecuencia mensual.
En diseño la superó: p = 0.0005 (umbral 0.05), exceso medio +0.485 %, 2 variante(s). Réplica 1926–1987, p ajustado < 0,001 en ambas ventanas.
En validación (fuera de muestra) no la superó: p = 0.138 (umbral 0.05), exceso medio +0.370 %, 2 variante(s). La ventana −1/+3 desaparece (−0,03 %); la −4/+3 sigue (+0,37 %, p 0,046, no supera 0,0167).
Estimación interna de ventaja: 10.8 %. Decisión: **descartar**. Detalle en `investigacion/LAB5.md`.

### LAB-5-IND: Momentum de 10 industrias con historia larga

Usa fuerza relativa de industrias con historia larga, con frecuencia mensual.
En diseño la superó: p = 0.005 (umbral 0.05), exceso medio +0.224 %, 2 variante(s). IND_6_0 pasa; IND_12_1 no (p 0,056).
En validación (fuera de muestra) no la superó: p = 0.5 (umbral 0.05), exceso medio +0.153 %, 1 variante(s). Exceso +0,15 %, t 0,96.
Estimación interna de ventaja: 6.6 %. Decisión: **descartar**. Detalle en `investigacion/LAB5.md`.

### LAB-6-TOM: Ventana ancha −4/+3 del cambio de mes (elegida tras LAB-5)

Usa calendario: ventana ancha internacional y en ETF, con frecuencia mensual.
En diseño la superó: p = 0.046 (umbral 0.05), exceso medio +0.370 %, 1 variante(s). La validación de LAB-5 hace de diseño: la ventana se eligió después de verla.
En validación (fuera de muestra) no la superó: p = 0.059 (umbral 0.05), exceso medio +0.350 %, 1 variante(s). Internacional pasa (p 0,029); ETF de acciones queda en p 0,059 y no cumple el segundo criterio; placebo TLT+GLD nulo.
Estimación interna de ventaja: 20.5 %. Decisión: **descartar**. Detalle en `investigacion/LAB6.md`.

### LAB-7: Predicción mensual del mercado con VIX, prima de varianza, tasas y crédito

Usa volatilidad implicita y tasas de interes, con frecuencia mensual.
En diseño no la superó: p = 0.206 (umbral 0.05), exceso medio +5.220 %, 6 variante(s). Mejor: VRP, R² OOS 5,2 % y t de Clark y West 1,74; la mitad de la ganancia viene de 2008-09 y 2011.
Estimación interna de ventaja: 3.0 %. Decisión: **descartar**. Detalle en `investigacion/LAB7_resultados.md`.

### LAB-8: Seguimiento de tendencia en 16 mercados (acciones, divisas, petróleo, bonos)

Usa tendencia propia de 16 mercados de varias clases de activo, con frecuencia mensual.
En diseño la superó: p = 0.0005 (umbral 0.05), exceso medio +0.320 %, 6 variante(s). Réplica 1975-2009: las 6 pasan, t de 3,0 a 5,0.
En validación (fuera de muestra) no la superó: p = 0.487 (umbral 0.05), exceso medio +0.000 %, 6 variante(s). 2010-2024: ninguna pasa; la mejor (TSMOM_6) rinde 0,0 % anual neto y las demás pierden.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB8_resultados.md`.

### LAB-9: Aprendizaje automático (ridge, boosting, bosque, ensamble) en 16 mercados

Usa aprendizaje automático sobre 16 mercados multiactivo, con frecuencia mensual.
En diseño la superó: p = 0.001 (umbral 0.05), exceso medio +0.290 %, 4 variante(s). 1990-2009 fuera de muestra: pasan ridge, bosque y ensamble; el boosting no.
En validación (fuera de muestra) no la superó: p = 0.589 (umbral 0.05), exceso medio -0.030 %, 3 variante(s). 2010-2024: los tres pierden; correlación 0,6-0,7 con la regla de tendencia.
Estimación interna de ventaja: 1.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB9_resultados.md`.

### LAB-10: Cartera de primas de riesgo (acciones, plazo, carry, volatilidad) contra solo acciones

Usa primas de riesgo de cuatro clases (acciones, plazo, carry y volatilidad), con frecuencia mensual.
En diseño la superó: p = 0.013 (umbral 0.05), exceso medio +0.400 %, 3 variante(s). 1994-2009: Sharpe 0,86-1,09 frente a 0,33 de solo acciones; las 3 pasan.
En validación (fuera de muestra) no la superó: p = 0.886 (umbral 0.05), exceso medio -0.300 %, 3 variante(s). 2010-2024: acciones excepcionales (Sharpe 0,86); la cartera rinde 3,5 % con caída de -10 % pero no supera el Sharpe.
Estimación interna de ventaja: 0.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB10_resultados.md`.

### LAB-11: Lector de mercado propio: CNN, LSTM y boosting leen el gráfico de 60 días y deciden sube o baja en 65 mercados

Usa secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting), con frecuencia diaria.
En diseño no la superó: p = 0.11 (umbral 0.05), exceso medio +0.030 %, 8 variante(s). 1995-2009: ninguna supera al mercado; mejor GBM a 5 días (t 2,0; p ajustado 0,11); acierto 51-54 %.
Estimación interna de ventaja: 3.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB11_resultados.md`.

### LAB-12: Réplica fuera de muestra (2010-2024) del mejor lector de LAB-11: GBM a 5 días, sin cambios

Usa secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting), con frecuencia diaria.
En diseño no la superó: p = 0.993 (umbral 0.05), exceso medio -0.050 %, 1 variante(s). Réplica 2010-2024 de GBM_h5 (registrada como única fase): 1,5 % anual frente a 13,4 % del mercado; t -2,4.
Estimación interna de ventaja: 2.4 %. Decisión: **descartar**. Detalle en `investigacion/LAB12_resultados.md`.

### LAB-13: Fábrica de tendencias: 198 reglas (momentum, cruces, rupturas) en 65 mercados diarios contra el mercado

Usa tendencia diaria de 65 mercados (rejilla de 198 reglas), con frecuencia diaria.
En diseño no la superó: p = 0.563 (umbral 0.05), exceso medio +0.010 %, 198 variante(s). 1995-2009: ninguna de 198 reglas supera al mercado (mejor t 0,96); la tendencia tiene correlación -0,3 con el mercado.
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB13_resultados.md`.

### LAB-14: Tendencia lenta de 65 mercados como complemento del mercado de EE. UU.

Usa mercado de EE. UU. más tendencia lenta de 65 mercados, con frecuencia diaria con rebalanceo mensual.
En diseño no la superó: p = 0.056 (umbral 0.05), exceso medio +0.012 %, 1 variante(s). 1995-2009: Sharpe 0,70 frente a 0,32 del mercado, p 0,056; validación no abierta.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB14_resultados.md`.

### LAB-15: Reversión de corto plazo: 108 reglas en 65 mercados diarios

Usa reversión de corto plazo de 65 mercados (rejilla de 108 reglas), con frecuencia diaria.
En diseño no la superó: p = 0.953 (umbral 0.05), exceso medio +0.009 %, 108 variante(s). Lote reversion: 0 de 108 reglas pasan el diseño (mejor t 0.30).
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB15_resultados.md`.

### LAB-16: Bajo riesgo: 64 reglas de volatilidad y beta en 65 mercados

Usa volatilidad y beta de 65 mercados (rejilla de 64 reglas), con frecuencia semanal y mensual.
En diseño no la superó: p = 0.599 (umbral 0.05), exceso medio +0.022 %, 64 variante(s). Lote riesgo_bajo: 0 de 64 reglas pasan el diseño (mejor t 0.89).
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB16_resultados.md`.

### LAB-17: Mercado de EE. UU. gestionado por volatilidad (3 variantes)

Usa volatilidad realizada del mes anterior del mercado de EE. UU., con frecuencia mensual.
En diseño no la superó: p = 0.6 (umbral 0.05), exceso medio +0.010 %, 3 variante(s). 1937-1975: ninguna variante supera al mercado a igual riesgo (mejor t 0,04).
Estimación interna de ventaja: 4.0 %. Decisión: **descartar**. Detalle en `investigacion/LAB17_resultados.md`.

### LAB-18: Cuenta del agente: tamaño por riesgo + tendencia (3 variantes)

Usa VIX diario y media de 200 sesiones del mercado de EE. UU., con frecuencia diaria.
En diseño no la superó: p = 0.207 (umbral 0.05), exceso medio +0.150 %, 3 variante(s). 1991-2009: Sharpe 0,49-0,54 frente a 0,43 del mercado, sin significancia (mejor t 1,16).
Estimación interna de ventaja: 4.0 %. Decisión: **descartar**. Detalle en `investigacion/LAB18_resultados.md`.

### LAB-19: Estructura del VIX (VIX/VIX3M) para los próximos días (3 variantes)

Usa VIX/VIX3M diario (FRED), con frecuencia diaria.
En diseño no la superó: p = 0.671 (umbral 0.05), exceso medio +0.010 %, 3 variante(s). 2008-2015: ninguna supera al mercado a igual riesgo (mejor t 0,33).
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB19_resultados.md`.

### LAB-21: Promedio simple del simulador y la logística para P(caída > 5 % a un mes)

Usa volatilidad mensual del mercado, con frecuencia mensual.
En diseño no la superó: p = 0.836 (umbral 0.05), exceso medio -0.040 %, 1 variante(s). Promedio sim+log Brier 0,08613 frente a 0,08573 del simulador; correlación 0,92.
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB21_resultados.md`.

### LAB-22: Diferencial de crédito Baa-Aaa añadido a la volatilidad para P(caída > 5 % a un mes)

Usa diferencial Baa-Aaa (FRED), volatilidad mensual, con frecuencia mensual.
En diseño no la superó: p = 0.44 (umbral 0.05), exceso medio +0.017 %, 2 variante(s). Brier base 0,08647; nivel 0,08681; cambio 0,08631 (p 0,44).
Estimación interna de ventaja: 4.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB22_resultados.md`.

### LAB-23: Ejecutar las decisiones a la apertura siguiente en vez del cierre siguiente

Usa SPY diario con apertura y cierre, VIX, con frecuencia diaria.
En diseño la superó: p = 0.0302 (umbral 0.05), exceso medio +0.076 %, 1 variante(s). CVaR 5% semanal -2,52% (apertura) frente a -2,59% (cierre); rend. anual 7,05% frente a 7,01%.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB23_resultados.md`.

### LAB-24: Ensanchar el rango de acciones individuales en las ventanas con reporte de resultados

Usa cierres diarios de 5 acciones y fechas de 8-K ítem 2.02 (EDGAR), con frecuencia diaria.
En diseño no la superó: p = 0.249 (umbral 0.05), exceso medio +0.109 %, 1 variante(s). Winkler medio A 0,15801, B 0,15692; cobertura en ventanas de reporte 75,7% (A) frente a 93,7% (B).
Estimación interna de ventaja: 3.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB24_resultados.md`.

### LAB-25: Escala de riesgo con volatilidad realizada de barras de 15 minutos en vez de cierres diarios

Usa barras de 15 minutos y cierres diarios de 16 activos, con frecuencia diaria.
En diseño la superó: p = 0.0003 (umbral 0.05), exceso medio +0.043 %, 1 variante(s). Winkler medio 1 sesión A 0,06805, B 0,06761 (−0,6 %); mejora en 13 de 16 activos; cobertura 89,4% frente a 89,1%.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB25_resultados.md`.

### LAB-26: Impulso intradía: el signo de la noche y la primera media hora predice la última media hora de SPY

Usa barras de 15 minutos de SPY, con frecuencia intradía.
En diseño no la superó: p = 0.967 (umbral 0.05), exceso medio -0.024 %, 1 variante(s). SPY 2022-2024: acierto del signo 50,0%, bruto -0,07 pb/día, neto -2,43 pb/día; 2016-2021 corr +0,09 pero acierto 47%.
Estimación interna de ventaja: 3.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB26_resultados.md`.

### LAB-27: Deriva tras la reacción al reporte de resultados: abrir 20 días en la dirección de una reacción mayor a 3 %

Usa fechas de 8-K ítem 2.02 (EDGAR) y reacción del precio de 60 empresas grandes frente a SPY, con frecuencia eventos.
En diseño no la superó: p = 0.104 (umbral 0.05), exceso medio +0.430 %, 1 variante(s). 2022-2024: 412 eventos, CAR neto firmado +0,43% (IC -0,24 a +1,05); tras caídas -0,94%, tras subidas +0,05%; 2016-2021 +0,04%.
Estimación interna de ventaja: 3.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB27_resultados.md`.

### LAB-28: Deriva tras reportes (regla de LAB-27 sin cambios) evaluada solo con reportes futuros desde 2026-12-09

Usa fechas de 8-K ítem 2.02 (EDGAR) y precios en vivo de 59 empresas grandes frente a SPY, con frecuencia eventos.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `coordinacion/Reportes_vivo.md`.

### LAB-29: Volatilidad HAR logarítmica (día, semana, mes) frente a la media exponencial de la varianza realizada

Usa varianza realizada diaria de barras de 15 minutos de 16 activos, con frecuencia diaria.
En diseño no la superó: p = 0.349 (umbral 0.05), exceso medio +0.007 %, 1 variante(s). Winkler A 0,06761, B 0,06755 (−0,1 %); 9 de 16 activos mejoran; cobertura 89,1 % frente a 89,0 %.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB29_resultados.md`.

### LAB-30: Mezcla 50/50 del VIX y la volatilidad realizada de 15 minutos frente a solo el VIX en 8 ETF de acciones

Usa VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF, con frecuencia diaria.
En diseño la superó: p = 0 (umbral 0.05), exceso medio +0.091 %, 1 variante(s). Winkler A (VIX) 0,05317, B (mezcla) 0,05226 (−1,7 %); 7 de 8 ETF mejoran; cobertura 88,5 % frente a 88,4 %, más pareja entre ETF.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB30_resultados.md`.

### LAB-31: Volatilidad realizada de 15 minutos frente a la de cierres diarios en BTC/USD y ETH/USD

Usa barras de 15 minutos de BTC/USD y ETH/USD, con frecuencia diaria.
En diseño no la superó: p = 0.9 (umbral 0.05), exceso medio -0.298 %, 1 variante(s). Winkler A 0,13212, B 0,13510 (+2,3 %, peor); peor en BTC y ETH, también a 2 horas; cobertura 89,0 % en ambos.
Estimación interna de ventaja: 2.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB31_resultados.md`.

### LAB-32: Mezcla 50/50 del VIX y la realizada frente a solo el VIX en el rango a 5 sesiones de 8 ETF de acciones

Usa VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF, con frecuencia diaria (horizonte de 5 sesiones).
En diseño la superó: p = 0.0003 (umbral 0.05), exceso medio +0.231 %, 1 variante(s). H1 pasa: Winkler A 0,12011, B 0,11780 (−1,9 %), 7 de 8 ETF; pero cobertura de B 86,999 % < 87 % pre-registrado: no se adopta. A cubre 86,7 %.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB32_resultados.md`.

### LAB-33: Cuantiles del rango calibrados con los últimos 750 z cerrados frente a una calibración fija (pronóstico diario, 5 sesiones)

Usa cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario, con frecuencia diaria (horizonte de 5 sesiones).
En diseño no la superó: p = 0.366 (umbral 0.05), exceso medio +0.037 %, 1 variante(s). Winkler A 0,11458, B 0,11421 (−0,3 %); cobertura 87,6 % frente a 87,8 %; mejora XLK (75,5 → 82,4 %) pero empeora otros.
Estimación interna de ventaja: 2.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB33_resultados.md`.

### LAB-34: Búsqueda autónoma de miles de reglas intradía que aprende de sus errores (entrenar 2016–19, validar 2020–21, probar 2022–24 una vez)

Usa barras de 15 minutos de 16 activos y VIX diario, con frecuencia intradía.
En diseño no la superó: p = 0.955 (umbral 0.05), exceso medio +0.001 %, 9254 variante(s). 9254 reglas en 3 rondas; Reality Check en validación p 0,158; 0 de 10 elegidas pasan Holm en 2022-2024 (mejor p Holm 0,955).
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB34_resultados.md`.

### LAB-35: Rango que corrige su nivel tras cada acierto o fallo (ACI) frente a la escala aprendida vigente (10 activos, 5 sesiones)

Usa cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario, con frecuencia diaria (horizonte de 5 sesiones).
En diseño no la superó: p = 0.805 (umbral 0.05), exceso medio -0.032 %, 1 variante(s). Winkler A (escala aprendida) 0,11289, B (ACI) 0,11321; cobertura 89,2 % frente a 89,1 %. La escala aprendida ya corrige la falta de cobertura (sin ella, 87,6 % en LAB-33).
Estimación interna de ventaja: 2.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB35_resultados.md`.

### LAB-36: Mezcla VIX + realizada frente a solo el VIX a 5 sesiones en 8 ETF, ambos con la escala aprendida como en vivo

Usa barras de 15 minutos SIP y VIX diario de 8 ETF de acciones, con frecuencia diaria (horizonte de 5 sesiones).
En diseño no la superó: p = 0.183 (umbral 0.05), exceso medio +0.043 %, 1 variante(s). Con la escala aprendida en ambos: Winkler A 0,11750, B 0,11707 (−0,4 %), cobertura 89,7 % los dos. La corrección absorbe casi toda la ventaja de la mezcla (−1,9 % sin ella, LAB-32).
Estimación interna de ventaja: 2.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB36_resultados.md`.

### LAB-42-CODEX-v1: Dirección condicional en sombra a dos horas. Solo prospectiva en LAB-42

Usa Diario prospectivo de 15 minutos de LAB-42 y predicciones externas selladas de codex-v1, con frecuencia intradía a dos horas.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB42_Codex_v1.md`.

### LAB-43: Rincones de dirección a 2 horas por activo, hora y movimiento del día; la tabla congelada compite en vivo en LAB-42 como rincones-v1

Usa Barras SIP de 15 minutos de 16 activos, 2016–2024, con frecuencia intradía a dos horas.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.047 %, 240 variante(s). El mejor de 240 rincones.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB43.md`.

### LAB-44: Días FOMC: ensanchar el rango de 2 horas que cruza el anuncio de las 14:00 (H1) y deriva previa al anuncio (H2)

Usa Calendario de la Reserva Federal verificado y barras SIP de 15 minutos de 16 activos, 2016–2024, con frecuencia intradía a dos horas y 24 horas.
En diseño la superó: p = 0.036 (umbral 0.05), exceso medio +0.164 %, 2 variante(s). Víspera de la Fed, sobre un día normal y con costos; años ya conocidos. La otra, el rango, no pasó.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB44.md`.

### LAB-45: Calendario del mercado: semana de vencimiento de opciones, semana siguiente y víspera de feriado

Usa Calendario del NYSE y cierres diarios SIP de 4 índices, 2016–2024, con frecuencia diaria.
En diseño no la superó: p = 0.686 (umbral 0.05), exceso medio +0.073 %, 3 variante(s). Víspera de feriado, la mejor de tres fechas.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB45.md`.

### LAB-44b: Rango de 2 horas en días FOMC con cuantiles que aprenden de las reuniones anteriores

Usa Calendario FOMC y barras SIP de 15 min, 16 activos, 2016–2024, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB44b.md`.

### LAB-46: Prima por anuncio en los días del informe de empleo y del IPC (8:30)

Usa Fechas de publicación de la BLS y cierres diarios SIP de 4 índices, 2016–2024, con frecuencia diaria.
En diseño no la superó: p = 0.564 (umbral 0.05), exceso medio +0.104 %, 3 variante(s). Día del informe de empleo, la mejor de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB46.md`.

### LAB-47: Noticias leídas por Claude como rasgos (activo, signo, intensidad) y regla congelada noticias-v1 en la liga

Usa Titulares de Alpaca y comunicados de la Fed, en vivo desde 2026-12-14, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB47.md`.

### LAB-48: Modo a presión: forzado-v1 siempre vota sube o baja con probabilidad congelada (deriva, Fed, noticias)

Usa Diario intradía en vivo, calendario FOMC y rasgos de noticias, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB48.md`.

### LAB-49: Modo a presión como vida real: logístico en línea y mezclador de expertos sin memoria, siempre sube o baja, miles de simulaciones

Usa Barras SIP de 15 min, 16 activos, 2016–2024, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.011 %, 2 variante(s). Decidir siempre, sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB49.md`.

### LAB-50: Subastas del Tesoro a 10/20/30 años: TLT baja antes y se recupera después

Usa Fechas de subasta de fiscaldata.treasury.gov y cierres diarios SIP de TLT, 2016–2024, con frecuencia diaria.
En diseño la superó: p = 0.0202 (umbral 0.05), exceso medio +0.095 %, 2 variante(s). TLT en los cinco días que terminan en una subasta larga.
En validación (fuera de muestra) no la superó: p = 0.142 (umbral 0.05), exceso medio +0.089 %, 1 variante(s). LAB-SUB1: con fechas que ya eran públicas, 2022–2024, no pasa.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB50.md`.

### LAB-51: Prima por anuncio de resultados: subida en los 5 días previos y en la ventana del anuncio

Usa Fechas de 8-K 2.02 (EDGAR) y cierres diarios ajustados de Alpaca de 60 empresas, 2016–2024, con frecuencia diaria.
En diseño no la superó: p = 0.263 (umbral 0.05), exceso medio +0.170 %, 2 variante(s). Cinco sesiones antes de resultados.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB51.md`.

### LAB-50b: Competidor congelado subastas-v1: TLT baja en las 5 sesiones previas a subastas largas ya anunciadas

Usa Subastas anunciadas en fiscaldata.treasury.gov y diario intradía en vivo, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB50b.md`.

### LAB-52: La cripto de la noche (BTC 16:00→9:45) anticipa QQQ/SPY de 9:45 a 11:45

Usa Barras de 15 min de BTC/ETH (Alpaca) y SIP de acciones, 2021–2024, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.005 %, 4 variante(s). QQQ sigue la noche de BTC, la mejor de cuatro.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB52.md`.

### LAB-T1: Mano caliente: copiar en la liga al competidor con mejor neto de las 20 sesiones previas si su t ≥ 1,645

Usa Resultados de la propia liga de dirección en vivo (desde 2026-12-14), con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_T1.md`.

### LAB-T2: Liquidez de la Fed (Druckenmiller): la semana tras subir la liquidez neta o los activos de la Fed rinde más

Usa FRED WALCL, WDTGAL, RRPONTSYD y cierres diarios SIP de 4 índices, 2016–2024, con frecuencia semanal.
En diseño no la superó: p = 0.613 (umbral 0.05), exceso medio +0.124 %, 2 variante(s). Liquidez neta de la Fed, por semana.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_T2.md`.

### LAB-53: Miles de escenarios diarios con justificación (10 familias × 10 activos × 3 horizontes × 1.000 caminos) calificados solos contra lo real

Usa Pronóstico diario en vivo, calendario FOMC, subastas y noticias, desde 2026-12-14, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB53.md`.

### LAB-T8: Decisor integral: todas las señales validadas + costo + noticias como veto + 1/4 de Kelly + freno por racha

Usa Señales validadas (LAB-44, LAB-50), rango vigente, noticias LAB-47 y diario de la liga; ensayo con SIP 2016–2024, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_T8.md`.

### LAB-T3: Índice COT (Williams/Briese): tras especuladores muy cortos la semana rinde más que tras muy largos (SPY, TLT, GLD)

Usa Informes COT de la CFTC 2012–2024 y cierres diarios SIP 2016–2024, con frecuencia semanal.
En diseño no la superó: p = 0.929 (umbral 0.05), exceso medio +0.217 %, 3 variante(s). TLT según el informe COT, el mejor de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_T3.md`.

### LAB-54: Autoaprendiz: siempre dice sube o baja a 2 h con rasgos de velas y volumen, y corrige sus pesos con cada ventana vencida

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.058 %, 3 variante(s). Votar siempre, neto por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB54.md`.

### LAB-55: Autoaprendiz v2: un paso por hora de vencimiento, paso menor y tasa base lenta (tras el fallo de v1)

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga, ya vista con v1); en vivo desde 2026-12-17, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.038 %, 3 variante(s). Votar siempre, neto por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB55.md`.

### LAB-56: Análisis técnico de gráficos (soportes, líneas, figuras, Fibonacci, Gann, RSI/MACD/Bollinger): reglas del manual y rasgos del autoaprendiz v3

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.015 %, 13 variante(s). La figura con menor p de trece, sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB56.md`.

### LAB-57: explorador-v1: muestreo de Thompson sobre ideas simples (rasgos de velas, volumen, noticias y gráficos, y mezclas nuevas al azar) que aprende de todas

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía.
En diseño no la superó: p = 0.982 (umbral 0.05), exceso medio -0.016 %, 1 variante(s). Sobre la deriva, por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB57.md`.

### LAB-58: Diagnóstico de por qué pierde explorador-v1 y explorador-v2 (acierto neto de costos, previa contra rachas de suerte, creencias por condición del mercado, memoria de errores)

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.020 %, 2 variante(s). Sobre la deriva, por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB58.md`.

### LAB-59: cerebro-v1: un solo cerebro con 69 observaciones (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos) que decide esperar o sube/baja a 2 h, al cierre, a mañana o a 5 días, y aprende de cada resultado

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía y días.
En diseño no la superó: p = 0.354 (umbral 0.05), exceso medio +0.014 %, 2 variante(s). Lo que suma el análisis de gráficos; al entrar pierde contra la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB59.md`.

### LAB-60: cerebro-v2: el cerebro integrado se autocalibra (aprende cuánto de su predicción se cumple, β por plazo) y solo entra cuando el límite bajo de β es > 0; inclinación a 2 h calibrada

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía y días.
En diseño no la superó: p = 0.915 (umbral 0.05), exceso medio +0.058 %, 3 variante(s). Mejora frente a cerebro-v1 por esperar; no entró nunca.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB60.md`.

### LAB-61: cerebro-v3: jurado de rasgos. Cada rasgo (gráficos, velas, volumen, diario, otros mercados, Fed) se califica solo por plazo y solo votan los que ya demostraron acertar; el voto común pasa por la autocalibración de v2

Usa SIP 15 min 2016–2024 de 16 activos (2022–2024 se juzga); en vivo desde 2026-12-17, con frecuencia intradía y días.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.000 %, 2 variante(s). No entró nunca.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB61.md`.

### LAB-62: Metaetiquetado dentro del cerebro: la víspera de la Fed y las subastas del Tesoro proponen; el cerebro decide si entra y con cuánta fuerza según el contexto (tendencia, volatilidad, último evento)

Usa SIP 15 min 2016–2024 (TLT y 4 índices), fechas FOMC y subastas; 2022–2024 se juzga, con frecuencia eventos (1–5 días).
En diseño no la superó: p = 0.78 (umbral 0.05), exceso medio -0.032 %, 2 variante(s). Filtrar por fuerza contra tomar todos los eventos.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB62.md`.

### LAB-63: Venta en corto del día (FINRA, sorpresa del cociente corto/total frente a 60 sesiones) anticipa 1 y 5 sesiones en 16 activos

Usa FINRA CNMSshvol ago-2018–2024 + SIP 2016–2024; 2022–2024 se juzga, con frecuencia días.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.112 %, 2 variante(s). Plazo de cinco sesiones, sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB63.md`.

### LAB-64: Gimnasio a ciegas: el cerebro integrado vive miles de vidas en mundos remuestreados de 2016–2021, aprende entre vidas qué forma de aprender rinde (Thompson sobre 216 configuraciones) y qué rasgos tienen signo estable; se verifica una vez en 2022–2024 en orden de reloj

Usa SIP 15 min 2016–2024, 16 activos, 63 rasgos; gimnasio solo 2016–2021; 2022–2024 se juzga, con frecuencia 2 h a 5 días.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.000 %, 3 variante(s). Sobre la deriva; aprendió a comprar siempre.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB64.md`.

### LAB-64b: Gimnasio a ciegas que solo premia la dirección: nota de cada vida = pb por oportunidad sobre «siempre sube» en el mismo plazo; rasgos que no varían no pueden ser robustos

Usa SIP 15 min 2016–2024, 16 activos, 63 rasgos; gimnasio solo 2016–2021; 2022–2024 se juzga, con frecuencia 2 h a 5 días.
En diseño no la superó: p = 0.932 (umbral 0.05), exceso medio -0.431 %, 3 variante(s). Sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB64b.md`.

### LAB-65: Gimnasio a ciegas en días–semanas (1 día a 1 mes) con 78 activos a la vez y 17 rasgos diarios (impulso, reversión, puestos entre activos, volumen, mercado); nota sobre «siempre sube»

Usa Barras diarias SIP 2016–2024 de 78 activos; gimnasio solo 2016–2021; 2022–2024 se juzga, con frecuencia 1 a 20 días.
En diseño no la superó: p = 0.929 (umbral 0.05), exceso medio -0.307 %, 3 variante(s). Sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB65.md`.

### LAB-66: Seguidor de tendencia con salida móvil (ruptura de canal 20/55 + stop candelabro 2/3 ATR, opción 3 escalas) en 78 activos diarios; contra cero y contra placebo con entradas al azar y mismas salidas

Usa Barras diarias SIP 2015–2024 de 78 activos; elige en 2016–2021; 2022–2024 se juzga, con frecuencia días a semanas.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.001 %, 2 variante(s). Por día, 2022–2024.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB66.md`.

### LAB-67: Impulso intradía con zona de ruido (Zarattini, Aziz y Barbon 2024): ruptura de la zona por hora del día (14 sesiones), stop con borde o VWAP, cierre a las 16:00; parámetros del artículo

Usa Velas SIP de 15 min de 16 activos 2016–2024; 2022–2024 se juzga, con frecuencia intradía (horas).
En diseño no la superó: p = 0.999 (umbral 0.05), exceso medio -0.031 %, 2 variante(s). Cartera de 16 activos; SPY solo sí ganaba (p 0,042), pero hacían falta las dos.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB67.md`.

### LAB-68: Ruptura del rango de apertura (primera vela de 15 min, stop en su extremo, objetivo 10R o cierre) en QQQ y en «acciones en juego» con volumen relativo ≥ 1,5

Usa Velas SIP de 15 min de 16 activos 2016–2024; 2022–2024 se juzga, con frecuencia intradía (horas).
En diseño no la superó: p = 0.352 (umbral 0.05), exceso medio +0.026 %, 2 variante(s). QQQ por día.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB68.md`.

### LAB-69: Ruptura de canal 20/55 con stop 3 ATR (LAB-66) filtrada por tendencia limpia (eficiencia de Kaufman ≥ 0,3; R² 60 sesiones ≥ 0,5) o calma (ATR20 ≤ promedio de 100); contra cero y contra placebo

Usa Barras diarias SIP 2015–2024 de 79 activos; elige en 2016–2021; 2022–2024 se juzga, con frecuencia días a semanas.
En diseño no la superó: p = 0.922 (umbral 0.05), exceso medio +0.000 %, 2 variante(s). Por día, 2022–2024.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB69.md`.

### LAB-70: Evolución de estrategias: población de 200 combinaciones de 27 piezas (gráficos, impulso, puestos, reversión, calendario) y 5 filtros; compiten en mundos barajados de 2016–2021, se cruzan y mutan; decide el grupo de las 20 mejores; nota sobre «siempre comprado»

Usa Barras diarias SIP 2015–2024 de 79 activos; 2016–2021 aprende; 2022–2024 se juzga (primera corrida), con frecuencia 1 día.
En diseño no la superó: p = 0.752 (umbral 0.05), exceso medio -0.009 %, 2 variante(s). Por día, sobre siempre comprado.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB70.md`.

### LAB-71: Más eventos con fecha conocida: IEF antes de subastas de notas a 2/3/5/7 años, TLT los 3 últimos días del mes, SPY en semanas pares del ciclo de la Fed

Usa Barras diarias SIP 2016–2024 (IEF, TLT, SPY) + fechas de subastas de fiscaldata; 2022–2024 juzga con Holm, 2016–2021 misma dirección, con frecuencia 1 día.
En diseño no la superó: p = 0.138 (umbral 0.05), exceso medio +0.168 %, 3 variante(s). Fin de mes en TLT, la mejor de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB71.md`.

### LAB-72: Gráficos a 1 minuto: 10 reglas clásicas × 1/5/15 min y modelo de gradiente con 17 rasgos de gráfico/volumen; entrada en la vela siguiente, netos de spread

Usa Velas de 1 minuto SIP 2016–2024 de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA, AMD; 2022–2024 juzga, con frecuencia 1–15 minutos.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.033 %, 2 variante(s). Mejor regla de un minuto, por operación.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB72.md`.

### LAB-73: «Hasta dónde toca»: 7 figuras de gráfico (línea de tendencia, soporte/resistencia, canal, Fibonacci, doble suelo/techo, bandera, VWAP) operadas con entrada, objetivo y stop, contra placebo con el mismo objetivo y stop

Usa Velas de 1 y 5 minutos SIP 2016–2024 de 8 activos líquidos y diarias de 79 activos; 2022–2024 juzga, con frecuencia 1 minuto a 20 días.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.194 %, 20 variante(s). Línea de tendencia diaria, la mejor de veinte.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB73.md`.

### LAB-74: Rebalanceo de fin de mes: si en el mes SPY le ganó a TLT, en las 5 sesiones finales SPY rinde menos que TLT (y al revés)

Usa Barras diarias SIP 2016–2024 (SPY, TLT); calendario de fin de mes; 2022–2024 juzga, con frecuencia 5 días al mes.
En diseño la superó: p = 0.014 (umbral 0.05), exceso medio +0.832 %, 1 variante(s). Rebalanceo de fin de mes, por mes, 2022–2024.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB74.md`.

### LAB-75: Flujos obligados: corto USO/UNG en el roll del S&P GSCI (días 5–9 de bolsa) y rebalanceo de fin de mes en 4 pares acciones−bonos; más cuenta simulada en US$ (12.000 con margen, 100 sin margen)

Usa Barras diarias SIP 2016–2024 (SPY, TLT, IEF, QQQ, IWM, EFA, USO, UNG); 2022–2024 juzga, Holm sobre 3, con frecuencia 5 días al mes.
En diseño la superó: p = 0.012 (umbral 0.05), exceso medio +0.679 %, 3 variante(s). Rebalanceo en cuatro pares, por mes; el traspaso de petróleo y gas no pasó.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB75.md`.

### LAB-76: FLUJOS-01 (protocolo de Codex): 6 flujos obligados — ETF apalancados, S&P trimestral, Russell de junio, traspaso VX, pensiones trimestrales, reembolso del Tesoro — y auditoría adversaria de las 3 señales que pasaron

Usa Barras SIP 15 min y diarias 2016–2024, UPRO/SPXU sin ajustar, liquidaciones VX de Cboe, fechas de reembolso del Tesoro; 2022–2024 juzga, Holm sobre 6, con frecuencia eventos.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.107 %, 6 variante(s). Russell de junio, tres eventos; la menor p de seis.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/FLUJOS_01_PRE.md`.

### LAB-77: Gráficos activo por activo: figura elegida por activo con 2016–21 (7 figuras de lineas), juzgada en 2022–24 contra placebo

Usa Barras diarias SIP 2016–2024 de 79 activos; 2022–2024 juzga, con frecuencia varias por mes.
En diseño no la superó: p = 0.935 (umbral 0.05), exceso medio -0.454 %, 1 variante(s). Por operación.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB77.md`.

### LAB-SUB1: ¿La subasta larga del Tesoro figuraba en un calendario tentativo público (primera captura de la Wayback Machine) a T−5? Repite LAB-50 H1 marcando solo las subastas conocidas

Usa PDF Tentative Auction Schedule del Tesoro vía Wayback CDX, subastas de fiscaldata, barras SIP de TLT 2016–2024; juicio 2022–2024, cobertura mínima 80 %, con frecuencia eventos.
En diseño no la superó: p = 0.142 (umbral 0.05), exceso medio +0.089 %, 1 variante(s). TLT antes de subastas con fecha ya pública.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_SUB1.md`.

### LAB-78: Replay ciego diario: 24 estrategias de gráficos (Ichimoku, Heikin-Ashi, Supertrend, Gann, etc.) en 79 activos y un jurado que pesa por acierto reciente; 2016–21 elige, 2022–24 verifica

Usa Barras diarias SIP 2016–2024 de 79 activos; 2022–2024 verifica, con frecuencia diaria.
En diseño no la superó: p = 0.828 (umbral 0.05), exceso medio -0.179 %, 1 variante(s). Sobre la deriva.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB78.md`.

### LAB-79: Aprender cuándo apostar: modelo de árboles reentrenado cada año solo con el pasado estima P(sube mañana) en 79 activos; apuesta solo si se aleja de 50 % más que un umbral elegido en 2018–21; 2022–24 verifica acierto contra el esperado sin elegir días

Usa Barras diarias SIP 2016–2024 de 79 activos; 2022–2024 verifica, con frecuencia diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.019 %, 2 variante(s). Por apuesta.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB79.md`.

### LAB-FD1: Seis fechas nuevas con flujo obligado o anuncio: cobertura de divisas a fin de mes, pago de dividendos, inventario semanal de gas, efectivo de fin de mes, rebalanceo entre países e informe WASDE

Usa Barras diarias SIP 2016–2024 (SPY, EFA, EEM, UNG, divisas y granos), dividendos de Alpaca, fechas WASDE del USDA; 2022–2024 juzga, Holm sobre 6, con frecuencia eventos.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.294 %, 6 variante(s). Efectivo de fin de mes, la menor p de seis fechas.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_FD1.md`.

### LAB-OJ1: Mirar la sesión en velas de 15 min y estimar si el máximo y el mínimo del día ya se hicieron y hasta dónde llegarán; los detalles del gráfico contra solo la hora y la distancia al extremo (no es dirección)

Usa velas SIP de 15 minutos de 79 activos: extremos de la sesión y rango restante, con frecuencia intradía (hasta el cierre).
En diseño la superó: p = 0.00025 (umbral 0.05), exceso medio +0.160 %, 1 variante(s). No es dirección. H2 (detalles del gráfico frente a hora + distancia) pasa con mejora pequeña: Brier 0,1315 a 0,1299 (1,2 %), acierto 80,8 a 81,0 %. H1 y H3 pasan. p < 1/4000. Solo en sombra.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_OJ1_resultados.md`.

### LAB-EX1: Examen final del cerebro entero (consejo con pesos que aprenden + defensa de tendencia) contra solo SPY, contra la moneda y sin cada pieza, en miles de caminos

Usa Barras SIP 2016–2024 por bloques de meses; 9 escenarios × 3 supuestos de ventaja; retrospectivo, 2025+ sellado, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_EX1.md`.

### LAB-EX2: Revisar día, semana y mes (tendencia y máximos/mínimos) antes de cada señal del consejo y frenarla si van en contra o si está pegada al extremo

Usa Barras diarias SIP 2016–2024; dos frenos, contra frenar la misma cantidad al azar; p < 0,025 y mejora en los dos tramos, con frecuencia eventos.
En diseño la superó: p = 0.0078 (umbral 0.05), exceso medio +0.003 %, 2 variante(s). Frenar pegado al extremo, por operación; frenar por tendencia no pasó.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_EX2.md`.

### LAB-EX3: La defensa de tendencia (medio SPY si la media 50 está bajo la 200) gana a tener siempre la misma proporción media

Usa Mercado total de EE. UU. diario 1926–2015 (Kenneth French); bootstrap por bloques, p < 0,05 y positiva en 2 de 3 épocas, con frecuencia diaria.
En diseño no la superó: p = 0.252 (umbral 0.05), exceso medio +0.002 %, 1 variante(s). Por día.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_EX3.md`.

### LAB-EX4: Qué múltiplo de los tamaños del consejo se puede usar sin que duela si las ventajas son cero o van al revés

Usa Caminos de LAB-EX1; multiplicadores 1, 2, 3, 4 y 6; reglas de tope fijadas antes; no aporta evidencia de ventaja, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_EX4.md`.

### LAB-81: Compras en bolsa de directivos y consejeros (formulario 4 de la SEC): ¿la acción le gana a SPY y a otras acciones con compras en las 1–4 semanas siguientes?

Usa Conjuntos trimestrales de la SEC 2016–2024 (dato que no sale del precio) y barras diarias SIP; plazo 5 o 21 sesiones elegido en 2016–21, 2022–24 juzga, con frecuencia eventos.
En diseño no la superó: p = 0.566 (umbral 0.05), exceso medio +0.140 %, 2 variante(s). Frente a acciones de control.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB81.md`.

### LAB-82: Cómo salió cada subasta del Tesoro (cobertura y parte de operadores primarios): contra el bono si salió floja, a favor si salió fuerte, desde las 13:15 hasta el cierre del mismo día o del siguiente

Usa API fiscaldata del Tesoro 2015–2024 (dato fuera del precio) y velas de 15 min SIP de TLT e IEF; 2016–21 elige la salida, 2022–24 juzga, con frecuencia eventos.
En diseño no la superó: p = 0.937 (umbral 0.05), exceso medio -0.065 %, 1 variante(s). Por subasta.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB82.md`.

### LAB-83: Picos de visitas a Wikipedia (el triple de lo normal) por empresa del S&P 500: ¿la acción le gana o pierde frente a otras del índice en las 1–4 semanas siguientes?

Usa API de visitas de Wikimedia 2015–2024 (dato fuera del precio) y barras diarias SIP; plazo y dirección elegidos en 2016–21, 2022–24 juzga, con frecuencia eventos.
En diseño no la superó: p = 0.866 (umbral 0.05), exceso medio -1.010 %, 1 variante(s). Por evento.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB83.md`.

### LAB-85: Seis indicadores populares de TradingView (Supertrend, UT Bot, Chandelier Exit, Squeeze Momentum, WaveTrend, Hull) en 15 min y diario con las reglas de una guía de robots: stop obligatorio y riesgo de 0,5 % por operación, contra la misma señal sin ellas y contra «siempre comprado»

Usa Barras SIP de 15 min (16 activos) y diarias (79 activos) 2016–2024 con seis indicadores de TradingView y reglas de stop y riesgo, con frecuencia 15 min y diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.000 %, 3 variante(s). Mejor indicador, por día.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB85.md`.

### LAB-CM1: Muchas cuentas simuladas que se mueven toda la sesión: seis estilos de gráficos y noticias en velas de 5 min y un cerebro que elige razones según su memoria por situación

Usa velas de 5 minutos de 14 activos y titulares, con memoria de razones por situación, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.038 %, 7 variante(s). Cuenta cerebro, por sesión; la menor p de siete.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CM1.md`.

### LAB-CM2: Revisar 7 temporalidades y sus máximos y mínimos antes de cada entrada: ¿las aprobadas van mejor que las rechazadas?

Usa tendencia y extremos de 7 temporalidades (mes a 5 minutos) de 14 activos, con frecuencia intradía.
En diseño no la superó: p = 0.636 (umbral 0.05), exceso medio +0.007 %, 2 variante(s). Aprobadas menos rechazadas, por operación.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CM2.md`.

### LAB-CM3: Repetir la revisión de 7 temporalidades con la operación abierta y reducir, salir o darse la vuelta: ¿mejora frente a dejar correr?

Usa tendencia y extremos de 7 temporalidades repetidos mientras la operación está abierta, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.015 %, 2 variante(s). Seguir contra dejar correr, por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CM3.md`.

### LAB-CM4: Comprar intradía los 2 activos más fuertes del día frente a SPY, elegida en 2022–2024 y juzgada en 2016–2021

Usa fuerza relativa intradía de 14 activos frente a SPY en velas de 5 minutos, 2016-2021, con frecuencia intradía.
En diseño no la superó: p = 0.55 (umbral 0.05), exceso medio -0.003 %, 2 variante(s). Neto por sesión; elegir sí sumaba antes de costos, pero hacían falta las dos.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CM4.md`.

### LAB-CM5: Comprar una vez por sesión las 4 acciones más fuertes de la primera hora frente a SPY, entre 31 grandes de 2015, y vender antes del cierre

Usa fuerza relativa de la primera hora de 31 acciones grandes de 2015 frente a SPY, velas de 30 minutos, con frecuencia diaria.
En diseño no la superó: p = 0.998 (umbral 0.05), exceso medio -0.044 %, 2 variante(s). Neto por sesión.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CM5.md`.

### LAB-R1: Cuatro ideas enseñadas en YouTube y blogs: cierre pegado al mínimo del día (IBS), martes de rebote, barrido de liquidez (CRT / Turtle Soup) y «Oops» de Larry Williams

Usa Barras diarias SIP 2016–2024 de 79 activos; 2022–2024 juzga, Holm sobre 4, con frecuencia diaria.
En diseño no la superó: p = 0.952 (umbral 0.05), exceso medio +0.053 %, 4 variante(s). Cierre en el mínimo, la mejor de cuatro.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R1.md`.

### LAB-R2: Tres ideas más de redes: «bala de plata» de ICT (barrido + hueco de valor de 10 a 11 NY, velas de 1 minuto), Smash Day de Larry Williams y lunes de caída en acciones con tendencia

Usa Velas de 1 minuto SIP de 8 activos y barras diarias de 79, 2016–2024; 2022–2024 juzga, Holm sobre 3, con frecuencia intradía y diaria.
En diseño no la superó: p = 0.128 (umbral 0.05), exceso medio +0.020 %, 3 variante(s). Smash Day, la mejor de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R2.md`.

### LAB-FP1: Leer el footprint (compra y venta agresiva por precio) de BTC y ETH en velas de 15 min y comprobar si añade algo al precio y al volumen para la dirección, el rango y una operación de una hora con costes

Usa volumen de compra y de venta agresiva por nivel de precio (footprint) de BTC y ETH, con frecuencia intradía (15 min a 1 hora).
En diseño no la superó: p = 0.998 (umbral 0.05), exceso medio +0.000 %, 1 variante(s). No anticipa la dirección: en 2022–2024, con Bitcoin y Ether, añadir el footprint no mejoró la predicción a 15 minutos ni a 1 hora, y operar con él acertó 49 % y no pagó los costes. Solo mejora 0,4 % la estimación de cuánto se moverá el precio en la próxima hora. Describe quién empujó; no vota. En acciones aún no se ha medido..
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_FP1_resultados.md`.

### LAB-PR1: Practicar a ciegas predicciones de sube/baja y de ganarle a su grupo en 51 activos a 1 hora, cierre, 1, 3 y 5 días, con un modelo que aprende en línea a qué herramientas de gráficos hacer caso

Usa velas de 30 minutos y diarias de 51 activos, 35 herramientas de gráficos en dos temporalidades y 15 medidas del precio, con frecuencia intradía.
En diseño no la superó: p = 0.07 (umbral 0.05), exceso medio +0.600 %, 10 variante(s). Qué acción le gana a su grupo a una hora; la ventaja son puntos de acierto, no dinero.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PR1.md`.

### LAB-PR2: Qué acción le gana a su grupo a una hora y al cierre, con el método de LAB-PR1 congelado, en 44 acciones nuevas y cobrándolo con costos

Usa velas de 30 minutos y diarias de 44 acciones no usadas antes, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.038 %, 3 variante(s). Cobrarlo tras costos; acertar sí pasó, pero no paga.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PR2.md`.

### LAB-ML1: Memoria larga: volver a juzgar en 1994–2015 las ideas de la mente que pasaron el diseño y buscar ahí una idea por fecha con flujo obligado, comprobada en 2016–24

Usa industrias y mercado de Kenneth French, curva del Tesoro, fechas de la Fed, el Tesoro y la BLS, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_ML1.md`.

### LAB-RT1: Retador: siete ataques fijos (años viejos, costos dobles, sin suerte, fecha corrida, épocas, sin crisis, sin muletas) a las señales que votan y a las ideas confirmadas

Usa industrias y mercado de Kenneth French, curva del Tesoro 1994–2015; barras diarias SIP 2016–2024, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_RT1.md`.

### LAB-RT2: Retar la víspera de la Fed con siete ataques: velas de 15 minutos en 2016–24 y cierre a cierre con sustitutos en 1994–2015

Usa velas de 15 minutos SIP de SPY, QQQ, IWM y DIA 2016–2024; industrias y mercado de Kenneth French 1994–2015, con frecuencia intradía.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_RT2.md`.

### LAB-M03: Dos vísperas monetarias europeas, dos rebalanceos regionales y pagos gotobi en Japón. Auditoría separada de LAB-E1

Usa Vencimientos comerciales japoneses en múltiplos de cinco y dirección diaria USD/JPY, con frecuencia eventos.
En diseño no la superó: p = 0.534 (umbral 0.05), exceso medio +0.023 %, 5 variante(s). Gotobi, única innovación. Holm sobre cinco contrastes de dirección, neto económico sobre cero y potencia por defecto sin estimar. Ningún pase de diseño por Holm. Juicio de falsación previamente previsto en Respuesta_Codex_03.md..
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_M03.md`.

### LAB-PD1: Cuota primaria adjudicada en bonos nominales frente a seis subastas previas del mismo plazo y dirección de TLT entre las 14 y 16 NY

Usa Cuota adjudicada a intermediarios primarios en la adjudicación competitiva del Tesoro, con frecuencia eventos.
En diseño no la superó: p = 0.986 (umbral 0.05), exceso medio +0.038 %, 1 variante(s). P de diferencia pareada de acierto en diseño por signos mensuales, 62/143 frente a 78/143. Exceso monetario sobre cero. Potencia predeterminada del registro, sin estimar. Juicio de falsación en Respuesta_Codex_02.md, sin habilitar fases posteriores..
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PD1.md`.

### LAB-CAL1: Calibración de la certeza del consejo: elegir 6 años, comprobar 3 y ver si los 3 siguientes cumplen lo prometido, en 11 ventanas entre 1994 y 2015

Usa industrias y mercado de Kenneth French, curva del Tesoro 1994–2015; fechas oficiales, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_CAL1.md`.

### LAB-CAL2: Qué votaría y cuánto apostaría el consejo con la certeza corregida (previa de 2,5 pb y evidencia de 1994–2015); descriptivo, no aplica cambios

Usa industrias y mercado de Kenneth French, curva del Tesoro 1994–2015; fechas oficiales, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_CAL2.md`.

### LAB-R3: POC intacto («naked POC»), idea de redes que mandó Rivera: ¿el precio con más volumen de una sesión, si no se tocó en la siguiente, atrae al precio más que otro precio igual de lejos?

Usa Velas de 1 minuto SIP de 8 activos, 2016–2024; 2022–2024 juzga, Holm sobre 2, con frecuencia 1 a 5 sesiones.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.177 %, 2 variante(s). Ir hacia el POC, frente al azar.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R3.md`.

### LAB-R4: Tres ideas de blogs juzgadas en años que sus autores no miraron: mes de resultados según el trimestre anterior (1935–1992), correlaciones entre industrias que se aceleran (1927–1998) y vender el hueco a la baja en acciones (2022–2024)

Usa Mercado y 10 industrias de Kenneth French, diarios; barras diarias SIP de 48 acciones; Holm sobre 3, con frecuencia diaria y mensual.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.033 %, 3 variante(s). Mes de resultados, la menor p de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R4.md`.

### LAB-MM1: Cinco señales de corto plazo en mercados distintos: fondos de países de noche contra el movimiento de SPY, prima de volatilidad (corto VIXY cubierto), tendencia semanal en BTC/ETH/LTC, petróleo y gas de 11:00 al cierre tras el inventario y 24 parejas de activos parecidos

Usa Barras SIP de 15 minutos y diarias 2016–2024, VIX y VIX3M de Cboe, cierres diarios de Coinbase; 2022–2024 juzga, Holm sobre 5, con frecuencia horas a una semana.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.068 %, 5 variante(s). Parejas parecidas, la menor p de cinco.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM1.md`.

### LAB-MM2: Tres señales semanales en contratos perpetuos de cripto: fuerza relativa de 3 semanas entre las 50 de más volumen, financiación barata contra cara, y cobrar la financiación de BTC y ETH con contado comprado y perpetuo vendido

Usa Precio, volumen y financiación diarios de Binance (archivo público, con contratos retirados) 2020–2024 y tasa de letras del Tesoro; 2022–2024 juzga, Holm sobre 3, con frecuencia semanal.
En diseño no la superó: p = 0.62 (umbral 0.05), exceso medio +0.265 %, 3 variante(s). Financiación barata contra cara, por semana.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM2.md`.

### LAB-R5: Tres ideas más de Quantpedia juzgadas en años que sus autores no miraron: vender el índice cuando el RSI de 6 días cruza 80 (1927–2010), venderlo en el vencimiento del petróleo WTI (1983–1997) y rotación mensual a las 3 industrias con mejor año (2010–2024)

Usa Mercado y 10 industrias de Kenneth French, diarios; Holm sobre 3, con frecuencia diaria y mensual.
En diseño no la superó: p = 0.299 (umbral 0.05), exceso medio +0.236 %, 3 variante(s). Rotación de sectores, por mes.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R5.md`.

### LAB-CX1: Salir a letras cuando acciones y bonos caen juntos (idea de Codex, CX04-B) probado en 1962–2015, con y sin oro

Usa mercado, letras y mineras de oro de Kenneth French; rendimiento a 10 años del H.15 de la Fed, con frecuencia diaria.
En diseño no la superó: p = 0.358 (umbral 0.05), exceso medio -3.400 %, 2 variante(s). Salir de acciones sin mirar el oro; la cifra es acumulada en 54 años, no por operación.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CX1.md`.

### LAB-SR1: Rotación de sectores en doce países fuera de EE. UU.: cada mes, los 3 sectores con mejor año contra todos los del país por igual, 1995–2024

Usa Rendimientos mensuales por sector y país de Jensen, Kelly y Pedersen; una sola prueba, con frecuencia mensual.
En diseño la superó: p = 0.0453 (umbral 0.05), exceso medio +0.137 %, 1 variante(s). Rotación de sectores fuera de EE. UU., por mes.
En validación (fuera de muestra) no la superó: p = 0.105 (umbral 0.05), exceso medio +0.101 %, 1 variante(s). Ataque posterior con costo doble: no pasa.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_SR1.md`.

### LAB-PR3: Operar solo cuando lo esperado frente al grupo supera el costo, aprendiendo el tamaño del movimiento, en 54 acciones movidas nuevas

Usa velas de 30 minutos y diarias de 54 acciones movidas no usadas antes, con frecuencia intradía.
En diseño no la superó: p = 0.564 (umbral 0.05), exceso medio +0.003 %, 3 variante(s). Operar solo si espera más que el costo; acertar sí pasó, pero no paga.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PR3.md`.

### LAB-RB1: Rebalanceo por umbral: vender acciones contra bonos cuando una cartera 60/40 se desvía, cualquier día

Usa desviación diaria de carteras 60/40 simuladas con 26 umbrales, con frecuencia diaria.
En diseño no la superó: p = 0.274 (umbral 0.05), exceso medio +0.004 %, 2 variante(s). H2, sin fin de mes, 1997–2015. No pasa: en 2016–24 p 0,18. H1 (todos los días) p 0,024 y 0,11; tampoco pasa..
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_RB1_resultados.md`.

### LAB-R6: Corrección de LAB-R5: el RSI de 6 días del VIX cruza 80 y se vende el mercado al día siguiente (1990–2010); aparte, la regla de Quantpedia con VIXM en 2016–2024

Usa VIX diario de Cboe, mercado de Kenneth French y barras diarias SIP de VIXM; una sola prueba, con frecuencia diaria.
En diseño no la superó: p = 0.721 (umbral 0.05), exceso medio -0.154 %, 1 variante(s). Vender tras la señal del VIX.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R6.md`.

### LAB-MM3: Dos flujos con fecha en décadas no miradas: bonos públicos a 10 años a fin de mes, en las 3 últimas sesiones (regla de LAB-71) en 1990–2015, y rebote de enero de las acciones perdedoras contra el mercado en 1994–2024

Usa Tasa pública diaria a 10 años desde 1990 y carteras diarias de Kenneth French; Holm sobre 2 y las dos mitades positivas, con frecuencia mensual y anual.
En diseño la superó: p = 0.0016 (umbral 0.05), exceso medio +2.658 %, 2 variante(s). Rebote de enero, por año; los bonos a fin de mes también pasan (p 0,0044).
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM3.md`.

### LAB-MM3B: Cinco ataques al rebote de enero de las acciones perdedoras: descontar su riesgo, solo empresas grandes, otros cambios de mes, solo 2010–2024 y entrar un día después

Usa Carteras diarias de Kenneth French 1992–2024, por rendimiento previo y por tamaño, con frecuencia anual.
En diseño la superó: p = 0.004 (umbral 0.05), exceso medio +2.280 %, 5 variante(s). Rebote de enero descontando el riesgo; aguanta los cinco ataques.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM3B.md`.

### LAB-FP2: Leer el footprint de SPY, QQQ y NVDA (lado estimado) en velas de 15 min y comprobar si añade algo al precio y al volumen para la dirección, el rango y una operación de una hora que entra una vela tarde, con costes

Usa volumen de compra y de venta agresiva por nivel de precio (footprint) de SPY, QQQ y NVDA, lado estimado, con frecuencia intradía (15 min a 1 hora).
En diseño no la superó: p = 0.122 (umbral 0.05), exceso medio +0.000 %, 1 variante(s). No anticipa la dirección, ni en acciones ni en cripto. En SPY, QQQ y NVDA (300 sesiones de 2022–2024) añadir el footprint no mejoró de forma demostrable la predicción a 15 minutos ni a 1 hora, y operar con él acertó 50,3 % y perdió 3,7 pb al día con costes. Con Bitcoin y Ether pasó lo mismo. En los dos mercados mejora 0,4 % la estimación de cuánto se moverá el precio en la próxima hora. Describe quién empujó; no vota..
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_FP2_resultados.md`.

### LAB-TR1: Dieciséis lecturas de gráfico juntas para elegir cada semana las 5 mejores de 49 industrias, sin decir si el mercado sube o baja, 1975–2024

Usa orden semanal entre 49 industrias con 16 lecturas de gráfico juntas y pesos aprendidos, con frecuencia semanal.
En diseño no la superó: p = 0.371 (umbral 0.05), exceso medio +0.017 %, 1 variante(s). No pasa: hacían falta los dos tramos. 1975–2024: +6,4 pb por semana con costo, p 0,018. 2010–2024: +1,7, p 0,37. La subida de 12 meses sola, que era la comparación, dio +9,5 (p 0,047) en 2010–2024 y sigue como pista..
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TR1_resultados.md`.

### LAB-MM4: El rebote de las acciones perdedoras en otros países según su año de impuestos: Europa y Japón en enero, Asia-Pacífico sin Japón en julio

Usa Carteras diarias regionales de Kenneth French 1990–2024, empresas grandes; Holm sobre 3 y las dos mitades positivas, con frecuencia anual.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.050 %, 3 variante(s). Asia-Pacífico en julio, la menor p de tres.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM4.md`.

### LAB-R7: Dos ideas más de Quantpedia en años que sus autores no miraron: ciclo de impulso y reversión de los sectores dentro del mes (1927–1998) y comprar tres caídas seguidas sobre la media de 200 días (1927–2005)

Usa Mercado y 10 industrias de Kenneth French, diarios; Holm sobre 2, con frecuencia diaria y mensual.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.056 %, 2 variante(s). Tres caídas en tendencia, por día.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R7.md`.

### LAB-RG1: Rango de 1, 2 y 5 sesiones para 79 activos con su volatilidad reciente y sus errores pasados

Usa rango de 1, 2 y 5 sesiones de 79 activos con volatilidad reciente y cuantiles de sus errores, con frecuencia diaria.
En diseño la superó: p = 0.0016 (umbral 0.05), exceso medio +2.300 %, 1 variante(s). Prueba única en 2022–2024. Pasa a 1 sesión (90,1 % dentro, puntaje +3,1 %, p 0,00005) y a 2 (89,6 %, +2,3 %, p 0,0016). A 5 no (89,4 %, +1,6 %, p 0,055). Es rango, no dirección: no da ventaja para operar. Se anota la p de 2 sesiones..
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_RG1_resultados.md`.

### LAB-PV1: Prever qué precios tocará el gráfico hoy y mañana con gráficos parecidos, y esperar un mejor precio para entrar

Usa velas SIP de 15 minutos de 79 activos: recorrido hasta el cierre de hoy y de mañana, con frecuencia intradía.
En diseño no la superó: p = 0.963 (umbral 0.05), exceso medio -0.009 %, 1 variante(s). Esperar un mejor precio sale 0,95 pb peor que entrar ya, y no se sabe qué precio toca primero (51,3 %). La probabilidad de tocar cada precio sí se cumple (dijo 62 %, pasó 63 %), pero sale de la distancia, la hora y cuánto se mueve el día. El dibujo añade 0,32 % hasta el cierre de hoy (p 0,0003), por debajo del 1 % exigido, y nada hasta mañana. No se adopta.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PV1_resultados.md`.

### LAB-PL1: Planes de un gráfico diario: sesgo, entrada, stop y objetivos en soportes y resistencias; si ganan tras costos y si sus probabilidades son ciertas

Usa velas diarias SIP de 79 activos: niveles, líneas y figuras con stop y objetivos, con frecuencia diaria (10 sesiones).
En diseño no la superó: p = 0.755 (umbral 0.05), exceso medio -0.072 %, 1 variante(s). 52.179 planes en 2022–2024: −7 pb por plan con costos, llega al objetivo 29 % y cae al stop 46 %. Mirar niveles suma 1,5 pb (p 0,19) y comprar siempre rinde más. Sus probabilidades sí son ciertas (H1 pasa): sirven para medir riesgo. No vota.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_PL1_resultados.md`.

### LAB-MM5: Acciones pequeñas o poco rentables contra las tranquilas: a favor el último día de la semana y en contra el lunes

Usa Carteras diarias de Kenneth French; años fuera del artículo de Birru (1928–1962 y 2014–2024); Holm sobre 3 y las dos mitades positivas, con frecuencia semanal.
En diseño no la superó: p = 0.997 (umbral 0.05), exceso medio -0.107 %, 3 variante(s). Pequeñas contra grandes, 2014–2024; existió en 1928–1962 y ya no paga.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM5.md`.

### LAB-R8: Calendario de energía de Lay Quant (gasolina, gas y petróleo, un mes fijo cada uno), con y sin filtro del VIX, en años que su autor no miró (hasta 2011)

Usa Futuros NYMEX diarios de la EIA y VIX; Holm sobre 2, con frecuencia mensual.
En diseño no la superó: p = 0.592 (umbral 0.05), exceso medio +1.090 %, 2 variante(s). Calendario de energía con filtro del VIX, por mes.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R8.md`.

### LAB-NV1: Qué publicaciones (SEC, Fed, empleo, inflación) avisan que un activo se va a mover más de lo normal

Usa clase y hora de cada documento presentado a la SEC y días de Fed, empleo e inflación, contra la frecuencia de días fuertes, con frecuencia diaria.
En diseño no la superó: p = 0.941 (umbral 0.05), exceso medio -0.460 %, 2 variante(s). 2022–2024, 15.511 casos. Con todas las publicaciones pasa (error −5 %, p 0,00005: prometió 30,6 % de días fuertes y hubo 30,4 %), pero solo por los resultados del trimestre (72 % contra 26 % normal). Sin ellos no pasa (error +0,5 %, p 0,94). Se anota la p de la segunda. Es riesgo, no dirección.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_NV1_resultados.md`.

### LAB-NV2: Si la bolsa y el bono del Tesoro se mueven más de lo normal los días de Fed, empleo e inflación, en 1994–2015

Usa días de Fed, empleo e inflación de 1994–2015 y cierres diarios de la bolsa y del bono a 10 años, con frecuencia mensual.
En diseño la superó: p = 0.0047 (umbral 0.05), exceso medio +5.000 %, 6 variante(s). 1994–2015. Pasan 4 de 6 con umbral 0,0083: bono en día de empleo (53,1 % de días fuertes contra 29,2 %, p 0,00005), bono con la Fed (36,9 %, p 0,0023), bolsa con empleo (37,5 % contra 29,8 %, p 0,0012) y bono con inflación (34,2 %, p 0,0047). No pasan la bolsa con la Fed (p 0,031) ni con inflación (p 0,011). Se anota la p más alta de las que pasan. Es riesgo, no dirección.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_NV2_resultados.md`.

### LAB-GB1: Práctica a ciegas de operaciones completas: esperar o entrar, lado, stop, objetivo y salida en 79 activos

Usa resultado de operaciones completas con stop, objetivo y plazo en 79 activos diarios, con frecuencia diaria.
En diseño no la superó: p = 0.469 (umbral 0.05), exceso medio -2.900 %, 2 variante(s). H2, contra el mismo lado y plan un día cualquiera, 2022–2024, en R por operación. H1 (gana neto) p 0,116. No pasa: aprendió a comprar (99 %). La práctica repetía días dentro de una vida; corregido en LAB-GB1b. LAB-GB1b, sin días repetidos: en 40.000 vidas la forma elegida es no operar; la mejor que opera pierde 1,02 milésimas de R contra un día cualquiera (error 0,21). Sin examen..
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_GB1_resultados.md`.

### LAB-TI1: Todo integrado: gráfico más noticias, miedo, crédito, empleo semanal, posiciones y fechas en un modelo semanal que solo actúa con convicción, 2005–2024

Usa sentimiento de noticias, incertidumbre, VIX, crédito, curva, solicitudes de desempleo, COT y fechas junto al precio, 1993–2024, con frecuencia semanal.
En diseño no la superó: p = 0.509 (umbral 0.05), exceso medio -0.010 %, 2 variante(s). H2, todo contra solo gráfico, 2005–2024, en volatilidades semanales. H1 (contra ese lado cualquier semana) p 0,469. No pasa: acierta 61,5 % pero ese lado acierta 58,0 % cualquier semana..
Estimación interna de ventaja: 1.6 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TI1_resultados.md`.

### LAB-CC1: Experto en cuándo comprar: diez momentos poco frecuentes del índice contra comprar un día cualquiera, de uno a seis meses, y si conviene esperarlos

Usa diez momentos poco frecuentes del índice y su rendimiento de uno a seis meses, 1926–2024 y otros países, con frecuencia mensual.
En diseño no la superó: p = 0.0792 (umbral 0.05), exceso medio +2.300 %, 2 variante(s). P ajustada por Holm (0,0396 sin ajustar). «Nuevo máximo» a seis meses en cuatro mercados, 1991–2024. «Noviembre» p 0,21. No pasa ninguno. Esperar un momento sale peor que comprar ya en los diez..
Estimación interna de ventaja: 1.6 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CC1_resultados.md`.

### LAB-CC2: Comprar cuando el índice hace su primer máximo anual tras tres meses sin ninguno y mantener seis meses, en otros países antes de 1991

Usa primer máximo anual tras tres meses sin ninguno en índices mensuales de otros países, 1960–1990, con frecuencia mensual.
En diseño no la superó: p = 0.156 (umbral 0.05), exceso medio +1.020 %, 1 variante(s). 15 países, 1960–1990, 259 compras a seis meses; gana en 10 de 15, pero no se distingue del azar. En mundos sin ventaja la prueba aprobaba 7,5 % en vez de 5 %: era algo blanda y aun así no pasa..
Estimación interna de ventaja: 1.6 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CC2_resultados.md`.

### LAB-MM6: Estacionalidad de sectores: cada mes, los 2 de 17 sectores que mejor rindieron en ese mismo mes de los 20 años anteriores contra los 2 peores

Usa Sectores de Kenneth French; años fuera del artículo de Keloharju, Linnainmaa y Nyberg (1947–1962 y 2012–2024); Holm sobre 2 y los dos tramos positivos, con frecuencia mensual.
En diseño no la superó: p = 0.136 (umbral 0.05), exceso medio +0.301 %, 2 variante(s). Sectores del mismo mes, antes de costos; en 2012–2024 pierde.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM6.md`.

### LAB-COT1: Índice COT de los comerciales («smart money»): comprar en 80 o más y vender en 20 o menos, en 13 mercados 1993–2015 y otra vez en 21 ETF 2016–2024, contra la misma regla solo con el precio

Usa Posiciones semanales de los comerciales (informe COT clásico) en 13 mercados 1993–2015 y 21 ETF 2016–2024, con frecuencia semanal.
En diseño no la superó: p = 0.758 (umbral 0.05), exceso medio -0.320 %, 3 variante(s). Ventana de 52 semanas, la mejor de tres, 13 mercados 1993–2015: Sharpe −0,14. En 21 ETF 2016–2024, Sharpe +0,19 y p 0,28: no pasa..
Estimación interna de ventaja: 2.2 %. Decisión: **descartar**. Detalle en `investigacion/LAB_COT1_resultados.md`.

### LAB-T4: Copiar a los grandes desde que se publica: 13F de 20 inversores famosos (compras nuevas y 5 mayores), 13D de activistas y compras de congresistas, 3 meses

Usa carteras 13F, participaciones 13D y operaciones de la Cámara de Representantes, desde su fecha de publicación: dato que no sale del precio, con frecuencia trimestral.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -1.200 %, 4 variante(s). Activistas con más de 5 %, contra SPY y por año; la que menos perdió de cuatro.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_T4.md`.

### LAB-NV3: Saltos de una empresa sin noticia en la SEC, en contra; con noticia, a favor (5 sesiones, cubierto con SPY)

Usa saltos diarios propios de 48 empresas separados según haya o no documento en la SEC, con frecuencia semanal.
En diseño no la superó: p = 0.351 (umbral 0.05), exceso medio +0.000 %, 2 variante(s). Juzgado en 2022–2024 con umbral 0,025. Sin documento en la SEC, en contra del salto: +38,2 pb netos en 2017–2021 (1164 saltos) y −38,7 pb en 2022–2024 (588, p 0,97). Con documento, a favor: +17,1 pb (537) y +6,6 pb (367, p 0,35). Ninguna pasa.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_NV3_resultados.md`.

### LAB-R9: Dólar y yen en los días de pago de Japón (gotobi), por minuto: vender tras la fijación de las 09:55 de Tokio y comprar antes de ella, en años que los autores no miraron (2004–2015)

Usa USD/JPY por minuto (HistData); Holm sobre 2, con frecuencia varias veces al mes.
En diseño la superó: p = 0.0001 (umbral 0.05), exceso medio +0.043 %, 2 variante(s). Comprar USD/JPY a las 03:00 y cerrar a las 09:55 de Tokio, 2004–2015; la p publicada es 0,0000 y se anota su tope ajustado. Vender a las 09:55 no pasó. En 2023 y 2024 el exceso es casi cero.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_R9.md`.

### LAB-MM7: Las acciones que más suben de noche en un mes siguen ganando de noche el mes siguiente, y pierden de día

Usa 134 empresas, velas diarias SIP 2016–2024, posteriores al artículo de Lou, Polk y Skouras (1993–2013); Holm sobre 2 y las dos mitades positivas, con frecuencia diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.052 %, 2 variante(s). P ajustada por Holm, neta de 8 pb. Noche −6,6 pb netos (+1,4 brutos, p 0,17); día −5,3 netos (+2,7 brutos, p 0,12). 2.245 sesiones, 2016–2024. No pasa ninguna. La etiqueta es el commit que subió las reglas antes de correr; la potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM7_resultados.md`.

### LAB-QC1: Qué comprar: mezcla fija de empresas grandes baratas, rentables, prudentes y con impulso contra el índice de su región, cuatro regiones, 1994–2024

Usa cuentas de las empresas (valor en libros, rentabilidad, crecimiento de activos) e impulso de doce meses en empresas grandes de cuatro regiones, con frecuencia mensual.
En diseño la superó: p = 0.047 (umbral 0.05), exceso medio +0.760 %, 1 variante(s). +0,76 % al año sobre el índice en 1994–2024 y en las cuatro regiones, pero +0,10 % desde 2010 (p 0,39) y negativa ahí en EE. UU., Europa y Japón. Con costo doble queda en +0,34 %..
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_QC1_resultados.md`.

### LAB-NM1: Quitarle el mercado a cada apuesta a dos horas: el autoaprendiz aprende y apuesta por el activo contra su beta de SPY, 2016–2024

Usa residuo a dos horas de cada activo contra su beta de SPY, aprendido en línea con velas, volumen y contexto, con frecuencia 2 horas.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.060 %, 2 variante(s). Cobrarlo tras costos. Acierta 50,5 % contra 50,1 % al azar (p 0,048; 0,096 con Holm) y pierde 6,0 pb por apuesta tras costos. Los errores comunes bajan de 71 % a 51 % y la peor sesión de −104 a −38 pb..
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_NM1_resultados.md`.

### LAB-MC1: Entre 4.000 cuentas con varias operaciones a la vez por mercado, las 40 elegidas cada 20 sesiones con lo pasado siguen ganando y superan a 1.000 monedas elegidas igual

Usa persistencia de 4.000 caminos intradía de hasta dos noches con varias operaciones simultáneas por mercado, elegidos cada 20 sesiones, frente a 1.000 monedas, con frecuencia diaria.
En diseño no la superó: p = 0.108 (umbral 0.05), exceso medio +0.013 %, 1 variante(s). Hacían falta las tres al 5 %: aparte de SPY +1,45 pb por sesión (p 0,091), tras costos +1,34 (p 0,108) y contra monedas elegidas igual +1,96 (p 0,025). La p es la mayor de las tres. 753 sesiones, 2022–2024. H4, entrar sin tope: −1,36 pb por dólar, p 0,96. La potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MC1.md`.

### LAB-TM1: Entrar seguido en ocho mercados a la vez (bolsa, bonos, monedas, coins y memecoins) con cuatro lecturas del gráfico, dos plazos y hasta 24 operaciones por activo, 2022–2024

Usa tendencia, ruptura, rebote y retroceso en velas de 30 minutos a 13 y 65 velas, en 63 activos, frente a copias del mismo activo y duración entradas al azar, con frecuencia horas.
En diseño no la superó: p = 0.77 (umbral 0.05), exceso medio -0.035 %, 1 variante(s). 148.456 operaciones, 36 meses. Deja −13,7 pb por operación tras costos y −3,5 pb frente a las copias (mitades −6,4 y −0,5). Coins −74,6 pb y memecoins −67,2 pb por operación, casi todo costo en las coins. La potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TM1_resultados.md`.

### LAB-MM8: Las acciones con más posiciones en corto para su volumen rinden menos que las que tienen pocas en las dos semanas siguientes a publicarse

Usa posiciones en corto que FINRA publica dos veces al mes, 1.000 empresas, junio de 2021 a 2024, posteriores al artículo de Hong y otros (1988–2012); Holm sobre 2 y las dos mitades positivas, con frecuencia quincenal.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.391 %, 2 variante(s). P ajustada por Holm, neta de costos. Menos contra más apostadas en contra −39,1 pb por periodo de dos semanas (−17,2 antes de costos, p 0,74); comprar las menos apostadas contra la media −47,5 (−42,0 antes de costos, p 0,97). 84 periodos, junio de 2021 a 2024. No pasa ninguna. La etiqueta es el commit que subió las reglas; cd8748e corrigió mercado y fondos antes de correr.
Estimación interna de ventaja: 3.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MM8_resultados.md`.

### LAB-DB1: Dibujar cómo seguirá el gráfico (12 formas con su probabilidad), medir el parecido con lo real y corregirse con la causa de cada fallo

Usa velas SIP de 15 minutos de 79 activos: forma entera del recorrido a una sesión y a una semana, con frecuencia intradía.
En diseño no la superó: p = 0.457 (umbral 0.05), exceso medio +0.003 %, 4 variante(s). P ajustada por Holm de la mejor de cuatro: seguir el rumbo del dibujo frente a comprar siempre, +0,29 pb. La forma del gráfico mejora el dibujo 0,07 % a una sesión y −0,01 % a una semana; corregirse, 0,13 %; se exigía 0,2 %. Las probabilidades se cumplen, pero salen de la agitación del mercado. No se adopta.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_DB1_resultados.md`.

### LAB-DB2: Mirar el gráfico de lo grande a lo chico (altos y bajos en días, tramos parecidos del mismo activo y confirmación en 15 min) y dibujar a ciegas la semana y el mes siguientes

Usa velas SIP de 79 activos: altos y bajos diarios, tramos parecidos del mismo activo y confirmación en 15 minutos, con frecuencia diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.019 %, 4 variante(s). P ajustada por Holm. Seguir el rumbo a un mes, −1,91 pb frente a comprar siempre. Los altos y bajos, los tramos parecidos del mismo gráfico y los 15 minutos suben el error 0,08 % a una semana y 0,15 % a un mes. En el ensayo, un patrón débil escondido solo se demostró en 2 de 4 mundos. No se adopta.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_DB2_resultados.md`.

### LAB-PO1: Si las ideas de canasta (la misma regla en muchas empresas contra su grupo) tienen la mitad de ruido que las de un activo sin dar falsas alarmas; método, no busca ganancias

Usa error típico y falsas alarmas de reglas de un activo y de canasta en 2019-2021, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_PO1_resultados.md`.

### LAB-R10: Hueco invertido (IFVG) a 1 minuto, con y sin romper el extremo de Asia, Londres o Nueva York, y bajo más bajo que se recupera según el volumen del segundo bajo

Usa Nasdaq 100 por minuto (HistData, 2011–2024) y ocho activos SIP con volumen (2016–2024); Holm sobre 4, con frecuencia varias veces al día.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.016 %, 4 variante(s). La mejor de las cuatro (IFVG tras romper Asia, Londres o Nueva York), por día y con costos; las cuatro pierden en las dos mitades.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R10.md`.

### LAB-MM9: Los fondos cerrados de bonos municipales rebotan en enero más que MUB, por las ventas para pagar menos impuestos en diciembre

Usa fondos cerrados municipales de NYSE y AMEX contra MUB, 17 eneros 2008–2024; Holm sobre 2, dos mitades y 2020–2024 positivas y enero mejor que los otros meses, con frecuencia anual.
En diseño la superó: p = 0.0082 (umbral 0.05), exceso medio +1.370 %, 2 variante(s). P ajustada por Holm de P1, hasta la 4.ª sesión de enero: +137 pb netos. P2, hasta fin de enero: +231, p 0,012. 17 eneros, 2008–2024. Pasan las dos, pero 2009 pesa mucho y 2020–2024, los años que ningún artículo miró, quedan en +5 y +28. La etiqueta es el commit que subió las reglas antes de correr.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM9_resultados.md`.

### LAB-MM9B: El rebote de enero de los fondos cerrados municipales aguanta costo doble, entrar un día después, quitar el mejor enero y descontar el riesgo

Usa los mismos 17 eneros de LAB-MM9; ataque escrito después de ver ese resultado; una ventana aguanta si cumple los cuatro, con frecuencia anual.
En diseño la superó: p = 0.0307 (umbral 0.05), exceso medio +1.070 %, 8 variante(s). P más alta de los ataques que la piden en la ventana corta: costo doble, +107 pb netos. Las dos ventanas aguantan los cuatro ataques. Entrar un día después deja +97 (p 0,051) y +191 (p 0,032). Son los mismos 17 eneros de LAB-MM9, no datos nuevos. La potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM9B_resultados.md`.

### LAB-AN1: Leer el gráfico paso a paso (tendencia en días, tramos parecidos, qué debería tocar, 15 minutos, conclusión) y calificar cada paso a 10 sesiones

Usa velas SIP de 79 activos: lectura por pasos, con nota separada para tendencia, tramos parecidos, niveles y 15 minutos, con frecuencia diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.144 %, 4 variante(s). P ajustada por Holm. Seguir la conclusión, −14,4 pb a 10 sesiones frente a comprar siempre o a repartir al azar. Por paso, frente al azar: tendencia −1,0 puntos, tramos parecidos +0,5, objetivo −0,5, 15 minutos +0,2, conclusión −0,2. La credibilidad por combinación no mejora a la base. No se adopta como señal.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_AN1_resultados.md`.

### LAB-AN2: Rango que se ensancha (altos más altos y bajos más bajos) como aviso de caída, y altos y bajos bajando como aviso de rebote, a 10 sesiones en 49 industrias 1926–2015

Usa cierres diarios de 49 industrias de Kenneth French 1926-2015: forma de los altos y bajos de la serpiente, con frecuencia diaria.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.068 %, 2 variante(s). P ajustada por Holm (H1 0,81; H2 0,56). 49 industrias, 1926–2015, 1.088.116 lecturas. Tras ensancharse rindió 6,8 pb más que el resto, al revés de la pista; el signo cambia entre mitades. Con altos y bajos bajando, −1,2 pb frente a subiendo. Una diferencia de 40 pb se habría visto. No se adopta.
Estimación interna de ventaja: 0.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_AN2_resultados.md`.

### LAB-WF1: Si lo que pasa el primer filtro del experimentador con seis años de pasado sigue ganando el año siguiente, repetido cada año de 2000 a 2024

Usa proceso completo de elección de ideas de fechas y momentos, repetido cada año con el pasado, 1994-2024, con frecuencia mensual.
En diseño no la superó: p = 0.792 (umbral 0.05), exceso medio -0.030 %, 1 variante(s). 4.534 operaciones, 2000–2024. Lo elegido deja −3,0 pb por operación tras costos (p 0,79); 8,3 pb mejor que lo no elegido (p 0,011). Un activo +0,5 y canasta −10,8. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_WF1_resultados.md`.

### LAB-R11: Estrategia de 5 pasos de Lewis Kelly en divisas: barrido de Asia, cambio de estructura y retroceso a favor de la tendencia de 15 minutos, en Londres y Nueva York

Usa EUR/USD, GBP/USD y USD/JPY por minuto (HistData, 2010–2022); Holm sobre 2, con frecuencia varias veces al mes.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.002 %, 2 variante(s). Ventana de Nueva York, la mejor de dos (p sin ajustar 0.60).
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_R11.md`.

### LAB-WF2: Si lo que elige el experimentador con seis años de pasado gana neto el año siguiente cuando se mantiene de uno a tres meses, cada año de 2000 a 2024

Usa proceso completo de elección de ideas mantenidas 20, 40 y 60 sesiones, repetido cada año con el pasado, 1994-2024, con frecuencia mensual.
En diseño no la superó: p = 0.0689 (umbral 0.05), exceso medio +0.330 %, 1 variante(s). 9.614 operaciones, 2000–2024: +33,3 pb por operación. En 48 mercados inventados la misma cuenta da +27,4 y 40 % de falsas alarmas: la p es optimista y la ganancia es de la medida. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_WF2_resultados.md`.

### LAB-MC2: En cripto y en fondos de otros mercados, las cuentas elegidas cada 20 sesiones con lo pasado siguen ganando tras costos y superan a monedas elegidas igual

Usa persistencia de 2.000 caminos de hasta dos noches elegidos cada 20 sesiones en 25 criptos 2021–2024 y en 24 fondos de materias primas, divisas, bonos, países y sectores 2016–2024, frente a 500 monedas, con frecuencia diaria.
En diseño no la superó: p = 0.906 (umbral 0.05), exceso medio -0.002 %, 2 variante(s). Hacían falta las tres al 2,5 % en alguno de los dos mundos; se anota la p mayor de las tres. Cripto, 2023–2024, 731 sesiones: aparte de BTC +1,90 pb por sesión (p 0,271), tras costos +4,15 (p 0,135), contra monedas elegidas igual +7,10 (p 0,005). Otros mercados, 2022–2024, 753 sesiones: aparte de SPY −0,13 (p 0,761), tras costos −0,21 (p 0,906), contra monedas +1,15 (p 0,018). La potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MC2.md`.

### LAB-MM10: Los fondos cerrados municipales más baratos de lo normal frente a lo que valen sus bonos rinden más el mes siguiente que los demás

Usa precio y valor diario de los fondos cerrados municipales en Yahoo, 2009–2024; Holm sobre 2 y las dos mitades positivas, la segunda posterior al artículo de 2017, con frecuencia mensual.
En diseño la superó: p = 0.0001 (umbral 0.05), exceso medio +0.389 %, 2 variante(s). P ajustada por Holm, por debajo de 0,0001. Comprar el 20 % más barato contra la media del grupo: +38,9 pb netos por mes, +43,6 hasta junio de 2017 y +33,5 después. Comprar baratos y vender caros: +54,5. 190 meses, 57 fondos. Faltan 51 fondos que Yahoo ya no tiene o que no traen valor. La etiqueta es el commit que subió las reglas antes de correr.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM10_resultados.md`.

### LAB-MM10B: Comprar los fondos cerrados municipales más baratos de lo normal aguanta costo doble, quitar eneros y crisis, entrar una semana después, limpiar valores raros y compararse con MUB

Usa los mismos 190 meses de LAB-MM10; ataques escritos después de ver ese resultado; aguanta si cumple los cinco, con frecuencia mensual.
En diseño la superó: p = 0.0002 (umbral 0.05), exceso medio +0.205 %, 5 variante(s). P más alta de los cinco ataques (contra MUB, descontando el riesgo: +46,8 pb por mes, +16,8 desde julio de 2017) y ganancia más baja (entrar una semana después: +20,5). Aguanta los cinco. Son los mismos 190 meses de LAB-MM10, no datos nuevos. La potencia no se declaró y queda la de por defecto.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM10B_resultados.md`.

### LAB-MC3: Una coin muy por debajo de su precio medio del día que ya giró hacia arriba sube en dos horas más de lo que cuesta

Usa rebote intradía a dos horas de coins muy por debajo de su VWAP del día, con todas las coins de Binance también las retiradas, 2018–2020, y coins fuera de LAB-MC2, 2021–2024, con frecuencia intradía.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.855 %, 1 variante(s). Hacían falta las tres al 5 % en los dos tramos; se anota la p mayor. Años no vistos, 2018–2020, 465 casos en 95 sesiones: +21,6 pb tras costos (p 0,203), +7,6 aparte de BTC (p 0,361) y +106,7 contra la misma coin otro día (p menor de 0,0001). Coins no vistas, 2021–2024, 4.713 casos en 717 sesiones: −85,5 (p 1,0), −97,7 (p 1,0) y −2,3 (p 0,546). La potencia queda en la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MC3.md`.

### LAB-MM11: Los fondos cerrados que no son municipales también rinden más el mes siguiente cuando están más baratos de lo normal frente a su valor

Usa precio y valor diario de fondos cerrados de acciones, bonos y otros en Yahoo, 2009–2024; una sola prueba con la regla de LAB-MM10 y seis ataques escritos antes, con frecuencia mensual.
En diseño la superó: p = 0.0148 (umbral 0.05), exceso medio +0.196 %, 1 variante(s). Pasa la prueba principal (+19,6 pb netos por mes; +22,2 hasta junio de 2017 y +16,7 después) pero no aguanta tres de seis ataques: costo doble +6,3 (p 0,24), sin eneros ni crisis +13,4 (p 0,063) y entrar una semana después +8,6 (p 0,14). Antes de costos +33,0 (p 0,0003). 190 meses, 70 fondos. No se usa. La etiqueta es el commit con las reglas y las correcciones del sondeo, antes de correr.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM11_resultados.md`.

### LAB-MM12: Los bonos rebajados por debajo de grado de inversión, que muchos fondos deben vender, rinden más que otros con el mismo riesgo

Usa precio diario de ANGL, HYG, IEF, JNK y FALN en Yahoo, 2013–2024; una sola prueba y cinco ataques escritos antes, con frecuencia mensual.
En diseño la superó: p = 0.0318 (umbral 0.05), exceso medio +0.169 %, 1 variante(s). Pasa la prueba principal (+16,9 pb netos por mes; +21,8 hasta 2018 y +12,1 desde 2019) pero no aguanta tres de cinco ataques: costo doble +11,9 (p 0,093), sin la ola de 2020 +13,1 (p 0,066) y cambiar HYG por ANGL sin descontar riesgo +14,1 (p 0,053). Todos los signos son positivos y los tres quedan cerca: con 140 meses falta potencia. No se usa. La etiqueta es el commit con las reglas, antes de correr.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM12_resultados.md`.

### LAB-VL1: Si buscar ideas en 1994–2015 y comprobarlas una vez en 2016–24 ve ganancias más chicas que buscar en seis años y comprobar en tres, sin falsas alarmas de más; método

Usa error típico y falsas alarmas de reglas comprobadas en 2016-2024 frente a 2022-2024, en industrias, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_VL1_resultados.md`.

### LAB-VL2: Si comprobar canastas en nueve años en vez de tres baja el error a 65 % o menos sin falsas alarmas de más, con ideas y años nuevos; método

Usa error típico y falsas alarmas de canastas de industrias comprobadas en nueve años frente a tres, 2004-2012 y 2016-2024, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_VL2_resultados.md`.

### LAB-MC4: Subir a 2x y 3x solo después de ganar hace crecer más el dinero de las cuentas elegidas que quedarse en 1x, con préstamo y quiebras

Usa tamaño 1x, 2x, 3x y escalera según las 120 sesiones anteriores, con préstamo y quiebra, en las cuentas elegidas cada 20 sesiones de LAB-MC1 y LAB-MC2, con frecuencia diaria.
En diseño no la superó: p = 0.529 (umbral 0.05), exceso medio -0.002 %, 3 variante(s). Hacían falta las dos al 1,67 % en algún mundo; se anota la p mayor del mejor, coins. Escalera, crecimiento por sesión: coins +3,50 pb (p 0,236) y −0,23 contra 1x (p 0,529); bolsa +0,99 (p 0,209) y −0,30 (p 0,807); otros mercados −0,21 (p 0,914) e igual que 1x (p 1,0). La potencia queda en la de por defecto.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_MC4.md`.

### LAB-VP1: Si dar a cada caso un tamaño según lo revuelto del grupo antes de entrar deja ver mejor las ganancias, sin falsas alarmas de más; método

Usa claridad y falsas alarmas de canastas de industrias con tamaño según la dispersión reciente del grupo, 2004-2024, con frecuencia diaria.
Todavía no tiene resultados.
Estimación interna de ventaja: 5.0 %. Decisión: **seguir investigando**. Detalle en `investigacion/LAB_VP1_resultados.md`.

### LAB-CN1: Juntar 1.500 ideas débiles de canasta en una sola cartera de 49 industrias, con el peso que ganó cada una en los seis años anteriores

Usa opinión conjunta de 1500 reglas de canasta sobre 49 industrias, cartera diaria larga y corta, 2000-2024, con frecuencia diaria.
En diseño no la superó: p = 0.998 (umbral 0.05), exceso medio -0.013 %, 1 variante(s). Cartera diaria de 49 industrias, 2000–2024: −3,1 % al año tras costos (p 0,9976) y −0,7 % antes (p 0,73); 6 años a favor de 25. En 48 mercados inventados del mismo tamaño no hay falsas alarmas. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CN1_resultados.md`.

### LAB-R12: Comprar una cripto que cae 15 % en 24 horas y vender 24 horas después, en monedas y años que el autor no enseñó; y cambio de tendencia con estructura diaria en divisas

Usa 15 criptos por hora (Bitstamp 2012–2016, Binance 2018–2024) y tres divisas por minuto (HistData, 2010–2022); Holm sobre 3, con frecuencia varios días al mes, a rachas.
En diseño la superó: p = 0.0003 (umbral 0.05), exceso medio +3.086 %, 3 variante(s). Catorce criptos, 2018–2024, por día con señal; p tope ajustada por tres. Bitcoin 2012–2016 p 0,09 y cambio de tendencia p 0,32 no pasan.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_R12.md`.

### LAB-OK1: Después de cada clase de aviso oficial a la SEC (8-K sin resultados) de unas 500 empresas, si el precio sigue 5 sesiones en la dirección de la primera reacción

Usa clase y hora de los avisos 8-K de unas 500 empresas de EE. UU., 2016-2024, con frecuencia diaria.
En diseño no la superó: p = 0.967 (umbral 0.05), exceso medio -0.295 %, 1 variante(s). Se anota la verificación 2022–24 de la única opción elegida con 2016–21 (cambios de estatutos): 588 casos, −29,5 pb netos por operación. En 2016–21 las siete opciones con 300 casos o más pierden, entre −1,5 y −19,5 pb. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_OK1_resultados.md`.

### LAB-MM13: En enero el precio de los fondos cerrados no municipales se acerca al valor de lo que tienen, por el fin de las ventas de diciembre por impuestos

Usa precio y valor diario de fondos cerrados no municipales en Yahoo, 17 eneros 2008–2024; las dos salidas y exigencias de LAB-MM9, con Holm, y cuatro ataques escritos antes, con frecuencia anual.
En diseño la superó: p = 0.008 (umbral 0.05), exceso medio +0.780 %, 2 variante(s). P de P1 ajustada por Holm. Pasan las dos salidas: +78 pb netos hasta la 4.ª sesión de enero y +125 hasta fin de mes (p 0,017), 17 eneros. No aguantan costo doble: +48 (p 0,077) y +95 (p 0,057). Aguantan entrar un día después, quitar el mejor enero y medirlo en dinero contra SPY, HYG e IEF (+99 y +212). Desde 2016 quedan +38 y +51. Misma causa que LAB-MM3 y LAB-MM9. No se usa. Se repitió la corrida al corregir los repartos, con el mismo veredicto. La etiqueta es el commit con las reglas, antes de correr.
Estimación interna de ventaja: 5.0 %. Decisión: **candidata: siguiente fase pre-registrada**. Detalle en `investigacion/LAB_MM13_resultados.md`.

### LAB-ER1: Comprar cinco sesiones antes del reporte de ganancias y vender antes de que salga, en unas 430 empresas que LAB-51 no miró

Usa fecha y hora de los reportes de ganancias (8-K 2.02) de unas 430 empresas de EE. UU., 2016-2024, con frecuencia diaria.
En diseño no la superó: p = 0.481 (umbral 0.05), exceso medio +0.002 %, 1 variante(s). 391 empresas nuevas y 11.269 reportes: +8,6 pb brutos y +0,2 netos. 2016–21 −7,8 netos, 2022–24 +13,1 (p 0,07). La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_ER1_resultados.md`.

### LAB-CR1: Manejar cada operación abierta con criterio (dejar correr, asegurar, dar tiempo o salir antes según lo que se ve) contra dejarla con su plan fijo y contra leer a ciegas

Usa precio, volumen y mercado general en velas SIP de 30 minutos mientras la operación está abierta, 2016-2021, con frecuencia 30 minutos.
En diseño no la superó: p = 0.94 (umbral 0.05), exceso medio -0.025 %, 2 variante(s). 85.531 operaciones, 2018–2021. Frente al plan fijo: criterio escrito −2,5 pb por operación (p 0,94), aprendido −1,5 (p 0,999); las dos peores en las dos mitades. Frente a leer a ciegas: +1,1 (p 0,16) y −0,7. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CR1.md`.

### LAB-TM2: Poner el dinero que ninguna operación usa en los 10 fondos o empresas que más suben, frente a ponerlo en SPY, 2022–2024

Usa tendencia a 65 velas de 30 minutos con velas del día anterior, en 44 fondos y empresas; el dinero libre de la cuenta de todos los mercados, con frecuencia diaria.
En diseño no la superó: p = 0.327 (umbral 0.05), exceso medio +0.095 %, 1 variante(s). 36 meses. Lo libre en los 10 que más suben contra lo libre en SPY: +0,10 puntos por mes. Se queda SPY. De paso: la regla del gráfico en coins dejó −48,5 % del dinero inicial en tres años; en fondos y empresas, +5,8 %.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TM2.md`.

### LAB-TT1: Estimar antes de abrir cuánto tarda cada operación en llegar a su objetivo o su freno y con qué probabilidad, y elegir con eso

Usa velas SIP de 30 minutos de la cuenta de todos los mercados: cómo y cuándo cierra cada operación según lectura, plazo, ánimo y mercado, con frecuencia 30 minutos.
En diseño no la superó: p = 0.132 (umbral 0.05), exceso medio -0.012 %, 2 variante(s). P ajustada por Holm. H1 se cumple: lo dicho y lo pasado no se separan más de 5 puntos en bolsa 2018–2021, bolsa 2022–2024 ni coins, y la mitad de las que llegan lo hace antes del tiempo dicho (49 %, 51 % y 53 %). H2 +0,071 puntos de Brier (p 0,066). H3: las elegidas, +11,4 pb tras costos pero −1,2 frente a entrar al azar (p 0,60). Se usa como información, no para elegir.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TT1_resultados.md`.

### LAB-TT2: Dos tiempos por operación (idea de Rivera): cerrar al pasar el tiempo ideal, o revisar y dar un segundo tiempo, frente al plazo único

Usa velas SIP de 30 minutos de la cuenta de todos los mercados: salida según el tiempo que tardaron las operaciones iguales, con frecuencia 30 minutos.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio -0.004 %, 2 variante(s). P ajustada por Holm. 84.707 operaciones de bolsa, 2018–2021. Cerrar al pasar el tiempo ideal, −1,5 pb frente a la salida de hoy (p 0,92); revisar y dar un segundo tiempo, −0,4 pb (p 0,75). Las dos mitades, negativas. Libera dinero antes (14,7 velas frente a 18,4), pero cada día de dinero puesto rinde lo mismo: +6,6 a +6,7 pb. No se cambia la salida.
Estimación interna de ventaja: 2.7 %. Decisión: **descartar**. Detalle en `investigacion/LAB_TT2_resultados.md`.

### LAB-HL2: Seguir las bóvedas públicas de Hyperliquid que venían ganando más o de forma más pareja, contando las que cerraron

Usa curvas de 3.500 bóvedas al azar (Hyperliquid, 2023–2024); Holm sobre 2, con frecuencia cada cuatro semanas.
En diseño no la superó: p = 0.912 (umbral 0.05), exceso medio +0.870 %, 2 variante(s). Las más parejas, la mejor de dos (p sin ajustar 0.46); 11 fechas.
Estimación interna de ventaja: 4.9 %. Decisión: **descartar**. Detalle en `investigacion/LAB_HL2.md`.

### LAB-CR2: Escoger en cada revisión la mejor opción para una operación abierta (dejarla, sacarla, cuidarla o dejarla correr) según lo que dejó cada una en situaciones iguales, contra su plan fijo y contra escoger a ciegas

Usa precio, volumen y mercado general en velas SIP de 30 minutos mientras la operación está abierta, y SPY como destino del dinero, 2016-2024, con frecuencia 30 minutos.
En diseño no la superó: p = 1 (umbral 0.05), exceso medio +0.000 %, 1 variante(s). Aprendió con 126.506 operaciones de 2016–2021 y se examinó en 62.916 de 2022–2024. En ninguna de las 180 situaciones otra opción superó al plan con 3 errores estándar (el mayor, 2,9), así que nunca se apartó y la diferencia es 0. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_CR2.md`.

### LAB-SV1: Salirse de una operación cuando el gráfico se pone en contra y volver a entrar cuando vuelve a apoyarla, con el mismo objetivo y plazo y pagando cada vuelta, contra seguir el plan y contra hacerlo a ciegas

Usa precio, volumen y mercado general en velas SIP de 30 minutos durante el plazo de la operación, y SPY como destino del dinero, 2016-2024, con frecuencia 30 minutos.
En diseño no la superó: p = 0.999 (umbral 0.05), exceso medio -0.017 %, 1 variante(s). Regla escogida entre 8 con 126.504 operaciones de 2016–2021 y examinada en 62.920 de 2022–2024: −1,70 pb por operación frente al plan (p 0,9985) y +0,26 frente a hacerlo a ciegas (p 0,35). Las vueltas cuestan 1,54 pb por operación. Las 8 reglas pierden también en 2016–2021. La potencia es la de por defecto.
Estimación interna de ventaja: 1.1 %. Decisión: **descartar**. Detalle en `investigacion/LAB_SV1.md`.
