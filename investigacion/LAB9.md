# LAB-9 · Aprendizaje automático con validación walk-forward (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-9` antes de entrenar ningún modelo con datos reales. Fecha: 2026-12-08.

## Por qué

- Rivera pidió "entrenar el modelo de todas las formas posibles".
- Hasta ahora cada laboratorio probó reglas fijas, escritas a mano. LAB-9 deja que modelos de aprendizaje automático combinen las señales:
  - tendencia a varios plazos;
  - reversión a 3 años;
  - volatilidad;
  - tasas y crédito;
  - clase de activo.
- Así pueden aprender interacciones (p. ej., la tendencia funciona en divisas pero no en acciones) que una regla fija no capta.
- **Referencias:**
  - Gu, Kelly y Xiu (2020): los árboles y las redes mejoran la predicción de acciones;
  - López de Prado (2018) y Bailey et al. (2014): el riesgo principal es el sobreajuste, sobre todo por ajustar hiperparámetros mirando resultados.

## Datos

- Mismo universo y mismos rendimientos en exceso que LAB-8: 16 mercados, mensual, 1971–2024.
- Se suman TERM y CREDIT de LAB-7, retrasados un mes.
- El VIX queda fuera porque empieza en 1990 y acortaría el entrenamiento.

## Rasgos (por mercado y mes, conocidos al cierre)

- Rendimiento acumulado a 1, 3, 6, 12 y 36 meses, dividido por la volatilidad del plazo.
- Logaritmo de la volatilidad anual (24 meses).
- TERM y CREDIT.
- Indicadores de clase de activo.
- **Objetivo:** rendimiento en exceso del mes siguiente dividido por la volatilidad.

## Modelos (hiperparámetros fijos, sin ajuste)

| Variante | Modelo |
|---|---|
| RIDGE | Regresión ridge (α = 10) sobre rasgos estandarizados |
| GBM | Gradient boosting por histogramas: profundidad 3, tasa 0,05, 200 iteraciones, hoja mínima 50, L2 = 1 |
| BOSQUE | Bosque aleatorio: 300 árboles, profundidad 4, hoja mínima 50, 50 % de rasgos |
| ENSAMBLE | Promedio de los tres pronósticos |

Semilla 20261208. Los hiperparámetros son valores por defecto prudentes y con mucha regularización. No se prueban otros.

## Walk-forward

- Reentrenamiento cada 12 meses, con ventana creciente.
- Solo se usan pares cuyo objetivo ya era conocido en la fecha de decisión.
- Se exigen al menos 120 meses de historia.
- Una prueba automática verifica que alterar el futuro no cambia ningún pronóstico pasado.

## Operación

Posición en cada mercado: signo del pronóstico × (10 % / volatilidad anual), con tope de 2. Es el mismo escalado y el mismo costo (0,10 % por unidad de rotación) que LAB-8, para comparar en igualdad.

## Periodos (por mes objetivo)

| Uso | Periodo |
|---|---|
| Diseño | 1990-01 a 2009-12 (240 meses, pronósticos fuera de muestra) |
| Validación | 2010-01 a 2024-12 (180 meses) |
| Prueba final | desde 2025: sellada |

**Contaminación declarada:** el periodo de validación ya se miró en LAB-8 para las reglas de tendencia. Los rasgos y modelos de LAB-9 se fijaron después de ver que la tendencia falló en 2010–2024. No se quitaron los rasgos de tendencia por eso: se incluyen todos los que la literatura justifica. Aun así, Codex debe tenerlo en cuenta.

## Criterios

- Iguales a LAB-8: rendimiento neto mensual con Reality Check max-t y SPA sobre las 4 variantes.
  - **Diseño:** p ajustado < 0,05.
  - **Validación:** p unilateral < 0,05/k para las que pasen.
- **Descriptivo:**
  - correlación con TSMOM_COMB, para saber si el modelo aporta algo distinto de la tendencia;
  - Sharpe;
  - caída máxima;
  - pesos del ridge.

## Potencia

- Si el aprendizaje automático solo redescubre la tendencia, debe pasar el diseño, que incluye 1990–2009, y fallar la validación, como LAB-8.
- Si aporta algo nuevo, el Sharpe de validación debería ser ≥ 0,3. Aun así, la potencia en 15 años es ≈ 0,3.
