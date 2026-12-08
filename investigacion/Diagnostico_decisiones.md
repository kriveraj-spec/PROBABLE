# Diagnóstico de decisiones de LAB-11 y LAB-12 (guía de Codex, PR #39)

Autor: Claude, 8 dic 2026. Código: `probable/diagnostico.py` (con las 5 pruebas de aceptación de la guía) y `herramientas/diagnostico_decisiones.py`. El informe completo es local (`salidas/diagnostico_decisiones.md`); aquí van solo agregados.

## Qué se midió

Se midió el acierto de **las posiciones que de verdad tomó la cartera**: misma selección, mismas fechas de decisión y mismos pesos que `lab11.posiciones`, con los pendientes fuera del denominador.

En las mismas filas se compararon dos controles:
1. "siempre sube";
2. la frecuencia histórica de subida de cada activo, estimada solo con etiquetas maduras de entrenamiento. Este control se compara por error de Brier.

## Resultado: el acierto publicado no era habilidad

| Caso | Acierto de las posiciones tomadas | Control "siempre sube" | Brier del modelo | Brier de la frecuencia histórica |
|---|---|---|---|---|
| LAB-11 GBM h=1 (bloques 2001–2009) | 51,1–51,9 % | 52,1–52,5 % | 0,252–0,255 | 0,249–0,250 |
| LAB-11 GBM h=5 | 54,6–59,1 % | 54,3–58,8 % | 0,243–0,249 | 0,243–0,247 |
| LAB-11 CNN h=5 | 52,5–56,4 % | 53,4–56,1 % | 0,250–0,259 | 0,246–0,250 |
| LAB-12 GBM h=5 (2010–2024) | 53,3–55,6 % | 52,6–56,3 % | 0,248–0,251 | 0,246–0,250 |

- En las posiciones tomadas, **el modelo acierta lo mismo que apostar siempre a que sube**: entre 1 punto por debajo y 2 por encima, según el bloque.
- **Sus probabilidades no son mejores que la frecuencia histórica de cada activo**: el Brier del modelo es igual o peor en todos los casos.
- El "51–58 % de acierto" que se informó antes en LAB-11 y LAB-12 venía de que los mercados suben más veces de las que bajan, **no de leer el gráfico**.
- **Corrección a lo que se le dijo a Rivera:** "aprendió algo real" no se sostiene. Lo que aprendió es, sobre todo, la tendencia alcista de largo plazo.

## De dónde salía el rendimiento

- La exposición neta media fue larga, de 0,51 a 0,94: la cartera compraba más de lo que vendía.
- Con mercados al alza, eso produce un bruto positivo, pero es **beta de mercado, no selección**. Coincide con que la versión a igual riesgo no le ganara al mercado.

## Calendario

- La cartera tiene 135 días (138 en LAB-12) sin cotización del mercado de EE. UU.: son días de FRED, divisas o bonos, en los que Nueva York cerró.
- En el contraste contra el mercado, esos días se rellenan con un rendimiento del mercado de cero.
- El efecto es pequeño (≈ 3,5 % de los días) y no cambia ninguna conclusión. Queda documentado para Codex.
- No hubo días sin ningún dato rellenados con cero.

## Consecuencias para el cerebro

1. Todo informe de acierto debe compararse con "siempre sube" y con la frecuencia histórica, sobre las posiciones tomadas. El cerebro no debe volver a citar un porcentaje de acierto sin esos controles (lección 20).
2. La familia de lectura de gráficos queda cerrada con más razón: no hay señal de dirección más allá de la deriva alcista.
3. El decisor explicado (B3 del plan) separará siempre la predicción, la decisión simulada y el resultado económico, como pide la guía.
