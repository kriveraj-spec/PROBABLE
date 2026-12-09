# Revisión de Claude del PR #49 de Codex (entrenamiento progresivo del riesgo mensual)

Fecha: 9 dic 2026. Rivera autorizó revisar y decidir. Decisión: **se integra como segundo modelo de riesgo, no como el principal.**

## Qué hace

`probable/riesgo_aprendido.py` es una regresión logística en línea. Pronostica P(exceso del mes siguiente < −5 %) a partir del logaritmo de la volatilidad del mes. Cada etiqueta que madura actualiza los dos parámetros, y el pronóstico de cada mes se hace **antes** de actualizar con ese mes. El decisor lo muestra como evidencia experimental.

## Comprobaciones

- **No mira el futuro:** la predicción del mes t usa parámetros entrenados con etiquetas hasta t. Los meses discontinuos dejan la etiqueta pendiente. Las 7 pruebas de Codex pasan.
- **Etiquetas:** coinciden al 100 % con las del simulador de escenarios (`sig_1m < −5 %`).
- **Muestra de Codex demasiado corta:** en 2016–2021 (72 meses, 6 caídas), el modelo parecía **peor** que la frecuencia histórica (Brier 0,0787 frente a 0,0771). Con 6 eventos, esa diferencia es ruido.

## Contraste en la muestra completa (1970–2024, 659 meses, 10 % de caídas)

| Modelo | Brier total | 1970–1994 | 1995–2009 | 2010–2024 |
|---|---|---|---|---|
| Simulador de escenarios (B2) | **0,0857** | **0,0760** | **0,1005** | **0,0871** |
| Logística progresiva de Codex | 0,0868 | 0,0772 | 0,1021 | 0,0874 |
| Frecuencia histórica | 0,0905 | 0,0801 | 0,1075 | 0,0906 |

- **Los dos modelos superan a la frecuencia histórica en los tres subperiodos.** Esto confirma, con dos métodos distintos, la lección 21: la volatilidad anticipa el riesgo de caída.
- El simulador queda algo mejor en todos los subperiodos. Es razonable, porque usa la distribución completa y no solo dos parámetros. La diferencia es pequeña.
- **Decisión:**
  - El simulador sigue siendo el modelo principal del riesgo en el decisor.
  - La logística de Codex queda como **segunda opinión independiente**. Si los dos coinciden, la evidencia es más sólida; si divergen mucho, es una señal para revisar.
  - Ninguno de los dos predice la dirección. Ninguno genera órdenes.

## Observaciones menores

- `--muestra-sp500` usa los datos de ejemplo que trae Matplotlib. Sirve para reproducir sin datos locales, pero es un índice de precios sin dividendos ni rf, así que su Brier no es comparable con el del exceso de mercado. Codex ya lo declara.
- La salida va a `salidas/` (ignorada por Git), como debe ser.
