# LAB-12 · Réplica fuera de muestra del mejor lector de LAB-11 (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py`, que exige responder las objeciones del revisor C7 antes de crear la etiqueta git `LAB-12`. Fecha: 2026-12-08.

## Pregunta

En el diseño de LAB-11 (1995–2009), la mejor variante fue GBM a 5 días: 7,6 % anual neto y Sharpe 0,88 frente a 0,33 del mercado. No pasó el filtro (t 2,0; p ajustado 0,11 con 8 variantes) y la validación no se abrió.

**¿Esa variante, exactamente como estaba, le gana al mercado a igual riesgo en 2010–2024?** Ese modelo nunca vio ese periodo.

## Qué se prueba (sin cambios respecto de LAB-11)

- **Datos:** los mismos 65 mercados diarios de `lab11.panel_diario()`, con los mismos costos y la tasa libre de riesgo.
- **Modelo:** GBM sobre los 12 rasgos técnicos, con los mismos hiperparámetros y la misma semilla.
- **Entrenamiento:** walk-forward por bloques de 3 años (2010–12, 2013–15, 2016–18, 2019–21 y 2022–24). Cada bloque se entrena con todo lo anterior, con purga y un embargo de 10 días hábiles.
- **Operación:** cada 5 días se opera el 20 % más confiado de los activos, en la dirección del modelo, con peso inverso a la volatilidad y la suma de |pesos| = 1.

## Criterio (una sola variante, k = 1)

- **Contraste:** x_t = r_GBM_h5,t · σ_mercado/σ_GBM_h5 − r_mercado,t, con rendimientos diarios en exceso del mercado de EE. UU.
- **Prueba:** bootstrap estacionario con bloques de media 10 días, 2000 réplicas y semilla 20261208.
- **Pasa** si el p unilateral es < 0,05 **y** el rendimiento neto medio es > 0.
- **Descriptivo, sin contraste:**
  - el mismo modelo a 20 días (GBM_h20), donde los costos pesan menos;
  - la variante AZAR a 5 días;
  - el acierto, el AUC, la caída máxima y los resultados por bloque.

## Contaminación declarada

- El periodo 2010–2024 se usó en LAB-8, LAB-9 y LAB-10 para otras estrategias. Parte de los mercados coincide: regiones, divisas y bonos.
- Nunca se usó para LAB-11 ni para nada que lea la secuencia diaria con estos modelos.
- La elección de GBM_h5 se hizo mirando el diseño. Por eso el contraste es de **una sola variante en datos nuevos**: el sesgo de selección afecta a la elección, no al p de esta prueba.

## Adenda C7

- **"la información 'secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting)' ya se probó y se descartó":**
  - Es cierto, y es a propósito. LAB-12 no es una variación nueva que reabra la búsqueda: es la réplica de una sola variante fija, sobre datos que no se habían mirado.
  - Si pasa, se registra como evidencia de validación de esa variante, sin cambiar el estado descartado de LAB-11 como familia.
  - Si falla, la familia queda cerrada.
- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Con 3 780 días, σ ≈ 1 % y un efecto de 3 pb diarios, el t esperado es ≈ 1,8. La potencia frente al umbral de 0,05 unilateral es ≈ 0,55.
  - Se acepta así. Un fracaso no refuta la lectura de gráficos en general; un éxito sería evidencia moderada y abriría la prueba final.

```propuesta
{"id": "LAB-12", "mecanismo": "Réplica: patrones técnicos de la secuencia diaria reciente (tendencia, volatilidad, rango) anticipan la dirección a 5 días por subreacción y flujos de seguimiento de tendencia", "referencia": "Gu, Kelly y Xiu 2020; Jiang, Kelly y Xiu 2023; LAB-11 diseño", "informacion": "secuencia de precios diarios de 65 mercados (lectura de gráficos con redes neuronales y boosting)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 3780, "sigma": 0.01, "efecto_esperado": 0.0003}
```
