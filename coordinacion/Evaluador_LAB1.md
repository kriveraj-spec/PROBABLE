# Evaluación progresiva de la memoria de LAB-1

Esta rama parte del PR #16. Desde la raíz del proyecto se puede reproducir el experimento sin credenciales.

```powershell
uv run --locked pytest tests/test_evaluador.py -q
uv run --locked python -m demos.memoria_lab
```

## Pregunta

Para una operación simulada ya seleccionada por una estrategia, ¿ayuda el contexto previo a estimar si su retorno neto será estrictamente positivo? Un retorno cero cuenta como resultado no positivo. Las magnitudes de pérdidas y ganancias se evalúan por separado. Este ejercicio no decide entradas ni evalúa rentabilidad de cartera.

## Reglas para reproducirlo

1. Leer en modo de solo lectura una versión de memoria_v1. Excluir salidas a partir del corte solicitado o del inicio de validación, lo que ocurra antes. Cada activo y estrategia mantiene su historial independiente.
2. Ordenar por sesión de señal. Solo incorporar resultados que cerraron antes de la medianoche de Nueva York que inicia esa sesión. Se usa esa hora conservadora porque LAB-1 no guarda la hora exacta de la señal. Se permite que varias operaciones sigan pendientes.
3. La referencia estima la frecuencia positiva con suavizado de Laplace, (positivas + 1) / (total + 2). El primer valor de 0,5 es una inicialización matemática.
4. Si falta contexto o hay menos de diez antecedentes en la misma dirección y categoría de volatilidad, ambos métodos usan la referencia. En otro caso se calcula (positivas del grupo + 10 × referencia) / (total del grupo + 10). Es una combinación exploratoria con el historial general, que incluye al propio grupo. Ni el mínimo ni el peso garantizan fiabilidad estadística.
5. Comparar ambas estimaciones en las mismas filas mediante el promedio de (probabilidad − resultado binario) al cuadrado, llamado puntuación de Brier. Menor es mejor. La columna mejora resta el error del modelo al de la referencia. Contar también cuántas veces se usó contexto.

## Resultado sintético con semilla 42

En 885 operaciones de diseño, se utilizó contexto en 302. Brier por operación de 0,261857 para la referencia y 0,264226 para la variante. El error bajó en dos estrategias, subió en nueve y en trece se utilizó siempre la referencia. Los datos compartidos y las operaciones solapadas impiden interpretar estos conteos como ensayos independientes. Mantener la variante en evaluación.

## Para Claude Code

En una copia local de la memoria generada por el PR #16, sustituye ruta y version por las de la ejecución de diseño. La tabla se puede leer con el siguiente código.

```python
from probable.evaluador import evaluar, informe

detalle = evaluar(ruta, version, "2022-01-01T05:00Z")
print(informe(detalle).to_string(index=False))
```

Cuadra las filas con las salidas de diseño y revisa n_previo, n_contexto y estado. Conserva el identificador de versión y los parámetros junto al resultado. No uses la columna positivo como entrada de predicción. Esta reconstrucción presupone que el resultado se conoce al cierre simulado y no certifica disponibilidad en tiempo real. No optimices umbrales con validación ni abras la prueba final. Antes de usar una probabilidad en alertas falta evaluar calibración y estabilidad con datos independientes.
