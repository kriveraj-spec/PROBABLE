# Decisiones del cerebro (datos hasta 2024-12)

Generado por `herramientas/decidir.py`. Cada decisión dice qué se decidió, con qué contexto y evidencia, con qué probabilidad e incertidumbre, por qué, y qué la cambiaría. Historial completo en `decisiones.jsonl`.

## ¿Operar alguna señal propia (en simulación)?

**Decisión: no operar.**

- Predicción: Ninguna señal propia tiene predicción validada.
- Decisión simulada: no operar
- Resultado económico: Sin P&L: no hay posiciones simuladas abiertas.
- Horizonte: todas las hipótesis. Cobertura: 37 hipótesis registradas. Versión: decisor-1. Motivo de abstención: sin ventaja demostrada. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Ninguna hipótesis superó diseño y validación fuera de muestra.
- El agente de riesgo (C4) veta cualquier orden sin ventaja validada (regla L9).
- Incertidumbre: umbral de la próxima prueba final 0.0304.
- Contexto: hipótesis registradas 37; variantes probadas 9756.
- Qué la cambiaría: Una hipótesis que pase validación y prueba final pre-registradas.

## Riesgo del mercado de EE. UU. el próximo mes

**Decisión: riesgo normal o bajo: tamaño habitual.**

- Predicción: Distribución del exceso del próximo mes: intervalo 5–95 % de -6.86 % a 6.75 %; P(caída > 5 %) 9.95 %. No predice dirección.
- Decisión simulada: riesgo normal o bajo: tamaño habitual
- Resultado económico: No aplica: es una medida de riesgo, no una estrategia con P&L.
- Horizonte: 1 mes. Cobertura: mercado de EE. UU. (French), 1927–2024; intervalo validado al 91 % en 1970–2024. Versión: decisor-1. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Con la volatilidad de este mes (15.1 % anual), 10,000 escenarios dan un intervalo 5–95 % de -6.9 % a 6.8 % para el exceso del próximo mes.
- Probabilidad de caer más de 5 %: 10.0 % (en un mes típico: 9.8 %).
- El centro de los escenarios es la media histórica: el contexto no anticipa la dirección (lección L6), así que P(sube) no es una señal.
- Segunda opinión (logística progresiva de Codex): P(caída) 10.6 %. Ambos modelos superan a la frecuencia histórica en 1970–2024 (coordinacion/Revision_PR49.md).
- Incertidumbre: media % 0.74; mediana % 1.29; p5 % -6.86; p95 % 6.75; P(sube) % 62.38; P(caída) % 9.95.
- Contexto: régimen tension|alcista|invertida; volatilidad anual % 15.1; distancia a la media de 10 meses % 6.9; curva 10a−3m (pp) -0.06; caída desde el máximo % -2.7.
- Qué la cambiaría: Un cambio de volatilidad del mes; Que la cobertura del simulador se degrade en la vigilancia.

## G01-v1: Rechazo de nivel en velas de 15 min (SPY)

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00010 por periodo (p = 0.2)
- Horizonte: intradía. Cobertura: precio propio. Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.2 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia velas; información precio propio; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## G01-v2: G01 sin la vela de 9:30, 10 ETF

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00009 por periodo (p = 0.65)
- Horizonte: intradía. Cobertura: precio propio. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.65 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia velas; información precio propio; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-1: 24 reversiones diarias con filtros de régimen

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00000 por periodo (p = 0.99)
- Horizonte: diaria. Cobertura: precio propio. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.99 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia reversión; información precio propio; frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-2/3: 36 variantes intradía de momentum y rupturas (Codex)

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00012 por periodo (p = 0.86)
- Horizonte: intradía. Cobertura: precio y volumen propios. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.86 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia momentum intradía; información precio y volumen propios; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-4: Rotación, tendencia y calendario

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00420 por periodo (p = 0.67)
- Horizonte: mensual. Cobertura: fuerza relativa y calendario. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.67 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia baja frecuencia; información fuerza relativa y calendario; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-5-TOM: Cambio de mes del mercado de EE. UU. con historia larga

**Decisión: descartar.**

- Predicción: t de la última fase -0.22
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00370 por periodo (p = 0.138)
- Horizonte: mensual. Cobertura: calendario con historia larga (1926-2024). Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.138 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 10.8 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia calendario; información calendario con historia larga (1926-2024); frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-5-IND: Momentum de 10 industrias con historia larga

**Decisión: descartar.**

- Predicción: t de la última fase 0.96
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00153 por periodo (p = 0.5)
- Horizonte: mensual. Cobertura: fuerza relativa de industrias con historia larga. Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.5 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 6.6 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia momentum transversal; información fuerza relativa de industrias con historia larga; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-6-TOM: Ventana ancha −4/+3 del cambio de mes (elegida tras LAB-5)

**Decisión: descartar.**

- Predicción: t de la última fase 1.96
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00350 por periodo (p = 0.059)
- Horizonte: mensual. Cobertura: calendario: ventana ancha internacional y en ETF. Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.059 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 20.5 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia calendario; información calendario: ventana ancha internacional y en ETF; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-7: Predicción mensual del mercado con VIX, prima de varianza, tasas y crédito

**Decisión: descartar.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.05220 por periodo (p = 0.206)
- Horizonte: mensual. Cobertura: volatilidad implicita y tasas de interes. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.206 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia predicción del mercado; información volatilidad implicita y tasas de interes; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-8: Seguimiento de tendencia en 16 mercados (acciones, divisas, petróleo, bonos)

**Decisión: descartar.**

- Predicción: t de la última fase -1.67
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00000 por periodo (p = 0.487)
- Horizonte: mensual. Cobertura: tendencia propia de 16 mercados de varias clases de activo. Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.487 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 1.1 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia tendencia multiactivo; información tendencia propia de 16 mercados de varias clases de activo; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-9: Aprendizaje automático (ridge, boosting, bosque, ensamble) en 16 mercados

**Decisión: descartar.**

- Predicción: t de la última fase -1.40
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00030 por periodo (p = 0.589)
- Horizonte: mensual. Cobertura: aprendizaje automático sobre 16 mercados multiactivo. Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.589 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 1.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia aprendizaje automático; información aprendizaje automático sobre 16 mercados multiactivo; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-10: Cartera de primas de riesgo (acciones, plazo, carry, volatilidad) contra solo acciones

**Decisión: descartar.**

- Predicción: t de la última fase -1.20
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00300 por periodo (p = 0.886)
- Horizonte: mensual. Cobertura: primas de riesgo de cuatro clases (acciones, plazo, carry y volatilidad). Versión: decisor-1. Motivo de abstención: estado descartada_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.886 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 0.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia primas de riesgo; información primas de riesgo de cuatro clases (acciones, plazo, carry y volatilidad); frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-11: Lector de mercado propio: CNN, LSTM y boosting leen el gráfico de 60 días y deciden sube o baja en 65 mercados

**Decisión: descartar.**

- Predicción: t de la última fase 0.58
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00030 por periodo (p = 0.11)
- Horizonte: diaria. Cobertura: secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.11 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia lectura de gráficos; información secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-12: Réplica fuera de muestra (2010-2024) del mejor lector de LAB-11: GBM a 5 días, sin cambios

**Decisión: descartar.**

- Predicción: t de la última fase -2.41
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00050 por periodo (p = 0.993)
- Horizonte: diaria. Cobertura: secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.993 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.4 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia lectura de gráficos; información secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-13: Fábrica de tendencias: 198 reglas (momentum, cruces, rupturas) en 65 mercados diarios contra el mercado

**Decisión: descartar.**

- Predicción: t de la última fase 0.96
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00010 por periodo (p = 0.563)
- Horizonte: diaria. Cobertura: tendencia diaria de 65 mercados (rejilla de 198 reglas). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.563 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia tendencia; información tendencia diaria de 65 mercados (rejilla de 198 reglas); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-14: Tendencia lenta de 65 mercados como complemento del mercado de EE. UU.

**Decisión: descartar.**

- Predicción: t de la última fase 1.55
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00012 por periodo (p = 0.056)
- Horizonte: diaria con rebalanceo mensual. Cobertura: mercado de EE. UU. más tendencia lenta de 65 mercados. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.056 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia tendencia; información mercado de EE. UU. más tendencia lenta de 65 mercados; frecuencia diaria con rebalanceo mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-15: Reversión de corto plazo: 108 reglas en 65 mercados diarios

**Decisión: descartar.**

- Predicción: t de la última fase 0.30
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00009 por periodo (p = 0.953)
- Horizonte: diaria. Cobertura: reversión de corto plazo de 65 mercados (rejilla de 108 reglas). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.953 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia reversion; información reversión de corto plazo de 65 mercados (rejilla de 108 reglas); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-16: Bajo riesgo: 64 reglas de volatilidad y beta en 65 mercados

**Decisión: descartar.**

- Predicción: t de la última fase 0.89
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00022 por periodo (p = 0.599)
- Horizonte: semanal y mensual. Cobertura: volatilidad y beta de 65 mercados (rejilla de 64 reglas). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.599 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia riesgo_bajo; información volatilidad y beta de 65 mercados (rejilla de 64 reglas); frecuencia semanal y mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-17: Mercado de EE. UU. gestionado por volatilidad (3 variantes)

**Decisión: descartar.**

- Predicción: t de la última fase -1.23
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00010 por periodo (p = 0.6)
- Horizonte: mensual. Cobertura: volatilidad realizada del mes anterior del mercado de EE. UU.. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.6 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información volatilidad realizada del mes anterior del mercado de EE. UU.; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-18: Cuenta del agente: tamaño por riesgo + tendencia (3 variantes)

**Decisión: descartar.**

- Predicción: t de la última fase 0.67
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00150 por periodo (p = 0.207)
- Horizonte: diaria. Cobertura: VIX diario y media de 200 sesiones del mercado de EE. UU.. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.207 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia agente; información VIX diario y media de 200 sesiones del mercado de EE. UU.; frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-19: Estructura del VIX (VIX/VIX3M) para los próximos días (3 variantes)

**Decisión: descartar.**

- Predicción: t de la última fase 0.33
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00010 por periodo (p = 0.671)
- Horizonte: diaria. Cobertura: VIX/VIX3M diario (FRED). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.671 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información VIX/VIX3M diario (FRED); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-21: Promedio simple del simulador y la logística para P(caída > 5 % a un mes)

**Decisión: descartar.**

- Predicción: t de la última fase -0.90
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00040 por periodo (p = 0.836)
- Horizonte: mensual. Cobertura: volatilidad mensual del mercado. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.836 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia combinacion_riesgo; información volatilidad mensual del mercado; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-22: Diferencial de crédito Baa-Aaa añadido a la volatilidad para P(caída > 5 % a un mes)

**Decisión: descartar.**

- Predicción: t de la última fase -0.90
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00017 por periodo (p = 0.44)
- Horizonte: mensual. Cobertura: diferencial Baa-Aaa (FRED), volatilidad mensual. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.44 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia credito_riesgo; información diferencial Baa-Aaa (FRED), volatilidad mensual; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-23: Ejecutar las decisiones a la apertura siguiente en vez del cierre siguiente

**Decisión: candidata: siguiente fase pre-registrada.**

- Predicción: t de la última fase 1.90
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00076 por periodo (p = 0.0302)
- Horizonte: diaria. Cobertura: SPY diario con apertura y cierre, VIX. Versión: decisor-1. Motivo de abstención: estado pendiente_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: pendiente_validacion.
- Falta evidencia de las fases siguientes.
- Probabilidad prudente de ventaja real tras costos: 5.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia ejecucion; información SPY diario con apertura y cierre, VIX; frecuencia diaria.
- Qué la cambiaría: El resultado de la siguiente fase pre-registrada.

## LAB-24: Ensanchar el rango de acciones individuales en las ventanas con reporte de resultados

**Decisión: descartar.**

- Predicción: t de la última fase 0.68
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00109 por periodo (p = 0.249)
- Horizonte: diaria. Cobertura: cierres diarios de 5 acciones y fechas de 8-K ítem 2.02 (EDGAR). Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.249 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia eventos; información cierres diarios de 5 acciones y fechas de 8-K ítem 2.02 (EDGAR); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-25: Escala de riesgo con volatilidad realizada de barras de 15 minutos en vez de cierres diarios

**Decisión: candidata: siguiente fase pre-registrada.**

- Predicción: t de la última fase 3.40
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00043 por periodo (p = 0.0003)
- Horizonte: diaria. Cobertura: barras de 15 minutos y cierres diarios de 16 activos. Versión: decisor-1. Motivo de abstención: estado pendiente_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: pendiente_validacion.
- Falta evidencia de las fases siguientes.
- Probabilidad prudente de ventaja real tras costos: 5.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información barras de 15 minutos y cierres diarios de 16 activos; frecuencia diaria.
- Qué la cambiaría: El resultado de la siguiente fase pre-registrada.

## LAB-26: Impulso intradía: el signo de la noche y la primera media hora predice la última media hora de SPY

**Decisión: descartar.**

- Predicción: t de la última fase -1.80
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00024 por periodo (p = 0.967)
- Horizonte: intradía. Cobertura: barras de 15 minutos de SPY. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.967 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia intradia; información barras de 15 minutos de SPY; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-27: Deriva tras la reacción al reporte de resultados: abrir 20 días en la dirección de una reacción mayor a 3 %

**Decisión: descartar.**

- Predicción: t de la última fase 1.30
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00430 por periodo (p = 0.104)
- Horizonte: eventos. Cobertura: fechas de 8-K ítem 2.02 (EDGAR) y reacción del precio de 60 empresas grandes frente a SPY. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.104 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia eventos; información fechas de 8-K ítem 2.02 (EDGAR) y reacción del precio de 60 empresas grandes frente a SPY; frecuencia eventos.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-28: Deriva tras reportes (regla de LAB-27 sin cambios) evaluada solo con reportes futuros desde 2026-12-09

**Decisión: seguir investigando.**

- Predicción: sin evaluación
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: sin resultado
- Horizonte: eventos. Cobertura: fechas de 8-K ítem 2.02 (EDGAR) y precios en vivo de 59 empresas grandes frente a SPY. Versión: decisor-1. Motivo de abstención: estado preregistrada. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: preregistrada.
- Falta evidencia de las fases siguientes.
- Probabilidad prudente de ventaja real tras costos: 5.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 0.
- Contexto: familia eventos; información fechas de 8-K ítem 2.02 (EDGAR) y precios en vivo de 59 empresas grandes frente a SPY; frecuencia eventos.
- Qué la cambiaría: El resultado de la siguiente fase pre-registrada.

## LAB-29: Volatilidad HAR logarítmica (día, semana, mes) frente a la media exponencial de la varianza realizada

**Decisión: descartar.**

- Predicción: t de la última fase 0.40
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00007 por periodo (p = 0.349)
- Horizonte: diaria. Cobertura: varianza realizada diaria de barras de 15 minutos de 16 activos. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.349 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información varianza realizada diaria de barras de 15 minutos de 16 activos; frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-30: Mezcla 50/50 del VIX y la volatilidad realizada de 15 minutos frente a solo el VIX en 8 ETF de acciones

**Decisión: candidata: siguiente fase pre-registrada.**

- Predicción: t de la última fase 4.00
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00092 por periodo (p = 0)
- Horizonte: diaria. Cobertura: VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF. Versión: decisor-1. Motivo de abstención: estado pendiente_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: pendiente_validacion.
- Falta evidencia de las fases siguientes.
- Probabilidad prudente de ventaja real tras costos: 5.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF; frecuencia diaria.
- Qué la cambiaría: El resultado de la siguiente fase pre-registrada.

## LAB-31: Volatilidad realizada de 15 minutos frente a la de cierres diarios en BTC/USD y ETH/USD

**Decisión: descartar.**

- Predicción: t de la última fase -1.30
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00298 por periodo (p = 0.9)
- Horizonte: diaria. Cobertura: barras de 15 minutos de BTC/USD y ETH/USD. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.9 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información barras de 15 minutos de BTC/USD y ETH/USD; frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-32: Mezcla 50/50 del VIX y la realizada frente a solo el VIX en el rango a 5 sesiones de 8 ETF de acciones

**Decisión: candidata: siguiente fase pre-registrada.**

- Predicción: t de la última fase 3.40
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00231 por periodo (p = 0.0003)
- Horizonte: diaria (horizonte de 5 sesiones). Cobertura: VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF. Versión: decisor-1. Motivo de abstención: estado pendiente_validacion. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: pendiente_validacion.
- Falta evidencia de las fases siguientes.
- Probabilidad prudente de ventaja real tras costos: 5.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF; frecuencia diaria (horizonte de 5 sesiones).
- Qué la cambiaría: El resultado de la siguiente fase pre-registrada.

## LAB-33: Cuantiles del rango calibrados con los últimos 750 z cerrados frente a una calibración fija (pronóstico diario, 5 sesiones)

**Decisión: descartar.**

- Predicción: t de la última fase 0.40
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00037 por periodo (p = 0.366)
- Horizonte: diaria (horizonte de 5 sesiones). Cobertura: cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.366 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia calibracion; información cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario; frecuencia diaria (horizonte de 5 sesiones).
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-34: Búsqueda autónoma de miles de reglas intradía que aprende de sus errores (entrenar 2016–19, validar 2020–21, probar 2022–24 una vez)

**Decisión: descartar.**

- Predicción: t de la última fase 1.30
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00001 por periodo (p = 0.955)
- Horizonte: intradía. Cobertura: barras de 15 minutos de 16 activos y VIX diario. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.955 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia busqueda_autonoma; información barras de 15 minutos de 16 activos y VIX diario; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-35: Rango que corrige su nivel tras cada acierto o fallo (ACI) frente a la escala aprendida vigente (10 activos, 5 sesiones)

**Decisión: descartar.**

- Predicción: t de la última fase -0.90
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: -0.00032 por periodo (p = 0.805)
- Horizonte: diaria (horizonte de 5 sesiones). Cobertura: cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.805 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia calibracion; información cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario; frecuencia diaria (horizonte de 5 sesiones).
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-36: Mezcla VIX + realizada frente a solo el VIX a 5 sesiones en 8 ETF, ambos con la escala aprendida como en vivo

**Decisión: descartar.**

- Predicción: t de la última fase 0.90
- Decisión simulada: ninguna posición: el agente de riesgo la veta
- Resultado económico: exceso medio a igual riesgo frente al mercado: 0.00043 por periodo (p = 0.183)
- Horizonte: diaria (horizonte de 5 sesiones). Cobertura: barras de 15 minutos SIP y VIX diario de 8 ETF de acciones. Versión: decisor-1. Motivo de abstención: estado descartada_diseno. Próxima revisión: con los datos de vigilancia desde 2026-12-09 (2025-01 a 2026-12-08 sigue sellado), o cuando cambie el registro.

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.183 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia volatilidad; información barras de 15 minutos SIP y VIX diario de 8 ETF de acciones; frecuencia diaria (horizonte de 5 sesiones).
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.
