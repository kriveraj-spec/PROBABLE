# Fuentes y condiciones de decisión para SPY

El experimento horario registra las condiciones en el objeto contexto de cada pronóstico de herramientas.rango_spy. Se consultaron fichas editoriales, índices, el resumen de un capítulo y un artículo científico. Los libros orientan qué medir. Las fórmulas, ventanas y umbrales son elecciones de PROBABLE. Las variables nuevas quedan disponibles para evaluación posterior.

| Fuente | Pregunta que motiva | Medida implementada | Límite |
|---|---|---|---|
| John J. Murphy, Technical Analysis of the Financial Markets, capítulos sobre construcción de gráficos y tendencia | ¿En qué dirección se desplazó el precio antes de decidir? | Retorno entre cierres de hace una hora y ahora, y retorno desde la apertura regular | Descripciones retrospectivas. Una apertura ausente se registra como nula. |
| Ruey S. Tsay, Analysis of Financial Time Series, 3.ª ed., cap. 3 | ¿Cuál es la magnitud reciente de las fluctuaciones? | Desviación muestral de los últimos cuatro retornos de 15 minutos, multiplicada por dos, ya usada por el protocolo | Aproximación local sobre pocas velas. No se ha estimado un GARCH. |
| Andersen y Bollerslev, Intraday periodicity and volatility persistence in financial markets (1997) | ¿El movimiento es grande para esa hora del mercado? | Cociente entre la volatilidad actual y la mediana de hasta 20 sesiones previas con observación válida a la misma hora de Nueva York. Mínimo cinco. | El horario se interpreta con el calendario de la bolsa. La periodicidad debe comprobarse específicamente en SPY. |
| Larry Harris, Trading and Exchanges, cap. 21 | ¿Qué costo exige intervenir? | El diario identifica los 5 puntos básicos supuestos por lado. Los contrafactuales incluyen venta y recompra de la fracción negociada. | El costo es una hipótesis. Las velas disponibles no miden spread ejecutable ni profundidad. |

Fuentes: [Murphy, editorial](https://www.penguinrandomhouse.com/books/350647/technical-analysis-of-the-financial-markets-by-john-j-murphy/), [Tsay, editorial](https://qa.store.wiley.com/en-es/shop/general-introductory-statistics/analysis-of-financial-time-series-3rd-edition-p-9780470414354), [Andersen y Bollerslev, artículo](https://doi.org/10.1016/S0927-5398(97)00004-2), [Harris, capítulo](https://academic.oup.com/book/52292/chapter-abstract/421090015).

## Evidencia y continuidad

La revisión SIP de Claude en el PR #66 comprende 7.499 ventanas de diseño. Reducir perdió en promedio 5,5 pb frente a mantener durante las 934 reducciones. Salir perdió 7,8 pb durante las 286 salidas. Los nuevos campos sirven para investigar el comportamiento condicional; el estudio SIP anterior no los validó. El protocolo de almacenamiento v2 conserva los registros v1 por separado.

Repetición de la muestra pública Yahoo del documento rango_spy_muestra_publica.md: 78 pronósticos con contexto, 54 con referencia horaria suficiente, 42 con decisión evaluada después de formación y disponibilidad de resultado. Reproducir con el mismo comando del PR. Revisar si el error de rango depende de la volatilidad relativa, informando el número de sesiones y ventanas por grupo; fijar cualquier cambio antes de evaluarlo en fechas posteriores. No promover una regla de posición con esta muestra.
