# Decisiones del cerebro (datos hasta 2024-12)

Generado por `herramientas/decidir.py`. Cada decisión dice qué se decidió, con qué contexto y evidencia, con qué probabilidad e incertidumbre, por qué, y qué la cambiaría. Historial completo en `decisiones.jsonl`.

## ¿Operar alguna señal propia (en simulación)?

**Decisión: no operar.**

- Ninguna hipótesis superó diseño y validación fuera de muestra.
- El agente de riesgo (C4) veta cualquier orden sin ventaja validada (regla L9).
- Incertidumbre: umbral de la próxima prueba final 0.0304.
- Contexto: hipótesis registradas 16; variantes probadas 306.
- Qué la cambiaría: Una hipótesis que pase validación y prueba final pre-registradas.

## Riesgo del mercado de EE. UU. el próximo mes

**Decisión: riesgo normal o bajo: tamaño habitual.**

- Con la volatilidad de este mes (15.1 % anual), 10,000 escenarios dan un intervalo 5–95 % de -6.9 % a 6.8 % para el exceso del próximo mes.
- Probabilidad de caer más de 5 %: 10.0 % (en un mes típico: 9.8 %).
- El centro de los escenarios es la media histórica: el contexto no anticipa la dirección (lección L6), así que P(sube) no es una señal.
- Incertidumbre: media % 0.74; mediana % 1.29; p5 % -6.86; p95 % 6.75; P(sube) % 62.38; P(caída) % 9.95.
- Contexto: régimen tension|alcista|invertida; volatilidad anual % 15.1; distancia a la media de 10 meses % 6.9; curva 10a−3m (pp) -0.06; caída desde el máximo % -2.7.
- Qué la cambiaría: Un cambio de volatilidad del mes; Que la cobertura del simulador se degrade en la vigilancia.

## G01-v1: Rechazo de nivel en velas de 15 min (SPY)

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.2 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia velas; información precio propio; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## G01-v2: G01 sin la vela de 9:30, 10 ETF

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.65 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia velas; información precio propio; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-1: 24 reversiones diarias con filtros de régimen

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.99 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia reversión; información precio propio; frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-2/3: 36 variantes intradía de momentum y rupturas (Codex)

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.86 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia momentum intradía; información precio y volumen propios; frecuencia intradía.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-4: Rotación, tendencia y calendario

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.67 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia baja frecuencia; información fuerza relativa y calendario; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-5-TOM: Cambio de mes del mercado de EE. UU. con historia larga

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.138 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 10.8 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia calendario; información calendario con historia larga (1926-2024); frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-5-IND: Momentum de 10 industrias con historia larga

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.5 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 6.6 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia momentum transversal; información fuerza relativa de industrias con historia larga; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-6-TOM: Ventana ancha −4/+3 del cambio de mes (elegida tras LAB-5)

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.059 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 20.5 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia calendario; información calendario: ventana ancha internacional y en ETF; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-7: Predicción mensual del mercado con VIX, prima de varianza, tasas y crédito

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.206 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.0 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia predicción del mercado; información volatilidad implicita y tasas de interes; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-8: Seguimiento de tendencia en 16 mercados (acciones, divisas, petróleo, bonos)

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.487 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 1.1 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia tendencia multiactivo; información tendencia propia de 16 mercados de varias clases de activo; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-9: Aprendizaje automático (ridge, boosting, bosque, ensamble) en 16 mercados

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.589 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 1.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia aprendizaje automático; información aprendizaje automático sobre 16 mercados multiactivo; frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-10: Cartera de primas de riesgo (acciones, plazo, carry, volatilidad) contra solo acciones

**Decisión: descartar.**

- Estado: descartada_validacion.
- No superó la fase de validacion (p = 0.886 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 0.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 2.
- Contexto: familia primas de riesgo; información primas de riesgo de cuatro clases (acciones, plazo, carry y volatilidad); frecuencia mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-11: Lector de mercado propio: CNN, LSTM y boosting leen el gráfico de 60 días y deciden sube o baja en 65 mercados

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.11 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 3.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia lectura de gráficos; información secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-12: Réplica fuera de muestra (2010-2024) del mejor lector de LAB-11: GBM a 5 días, sin cambios

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.993 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.4 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia lectura de gráficos; información secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-13: Fábrica de tendencias: 198 reglas (momentum, cruces, rupturas) en 65 mercados diarios contra el mercado

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.563 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 4.2 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia tendencia; información tendencia diaria de 65 mercados (rejilla de 198 reglas); frecuencia diaria.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.

## LAB-14: Tendencia lenta de 65 mercados como complemento del mercado de EE. UU.

**Decisión: descartar.**

- Estado: descartada_diseno.
- No superó la fase de diseno (p = 0.056 frente al umbral 0.05).
- Probabilidad prudente de ventaja real tras costos: 2.7 % (previa escéptica 5 %).
- Incertidumbre: fases completadas 1.
- Contexto: familia tendencia; información mercado de EE. UU. más tendencia lenta de 65 mercados; frecuencia diaria con rebalanceo mensual.
- Qué la cambiaría: Nada sobre esta misma hipótesis: reprobar no se revierte mirando otra vez los mismos datos; Solo una hipótesis nueva, pre-registrada con otra información o mecanismo.
