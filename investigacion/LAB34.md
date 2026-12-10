# LAB-34 · Búsqueda autónoma de miles de reglas intradía que aprende de sus errores (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-34`). Fecha: 2026-12-10.

## Por qué

Rivera pidió que el agente intente miles de veces por su cuenta y aprenda de sus errores hasta encontrar lo que gana. También pidió que memorice lo que funcione y analice el patrón. Entre miles de intentos, muchos «ganan» por suerte. Por eso lo que se pre-registra aquí no es una regla sino **el procedimiento completo**: buscar, aprender, seleccionar y validar una sola vez con datos que la búsqueda nunca vio. También se fija el control de pruebas múltiples.

## Diseño fijo

- **Datos:** barras SIP de 15 minutos de los 16 activos de LAB-25 (sesión regular, 26 franjas). VIX diario de FRED. El bloque 2025+ sigue sellado.
- **Tres tramos, separados por fecha:**
  - **Entrenamiento 2016–2019:** la búsqueda solo ve estos datos.
  - **Validación 2020–2021:** juzga los errores y elige.
  - **Prueba 2022–2024:** se abre una sola vez, al final, para las reglas elegidas.
- **Qué es una regla:** activo, condición, ventana de entrada, horizonte, dirección y filtro de VIX.
  - **Condición:** uno o dos rasgos por encima del percentil 80 o por debajo del 20. Los percentiles salen solo de entrenamiento.
  - **Rasgos al cierre de la barra t:**
    - rendimiento de la última barra;
    - rendimiento de las últimas 4 barras;
    - rendimiento desde el cierre previo;
    - salto de la noche;
    - posición del cierre dentro del rango del día hasta t.
  - **Ventana:** apertura (franjas 1–4), media sesión (5–16) o tarde (17 en adelante).
  - **Horizonte:** 2, 4 u 8 barras.
  - **Dirección:** comprar o vender.
  - **Filtro de VIX** (del día anterior): todos, VIX < 20 o VIX ≥ 20.
- **Cómo opera una regla:**
  - Como mucho una operación por día: la primera barra de la ventana que cumple la condición.
  - Entra al cierre de esa barra y sale H barras después, el mismo día.
  - Paga el costo de ida y vuelta de `intradia.costo_ida_vuelta`.
  - El resultado del día es el rendimiento neto, o 0 si no operó.
- **Cómo aprende de sus errores:**
  - **Ronda 0:** la rejilla completa de reglas de un rasgo, 8.640 reglas.
  - **Rondas siguientes:** se toman las 50 mejores del entrenamiento y se generan variantes. Cada una combina una de esas reglas con una segunda condición, o cambia su horizonte, ventana o filtro.
  - Después de cada ronda, cada regla se califica en **validación**, que es el «error» del que aprende.
  - La búsqueda para cuando 2 rondas seguidas no mejoran la mejor t de validación, o a las 10 rondas.
  - Todas las reglas evaluadas quedan guardadas, ganadoras y perdedoras, en la memoria de patrones `salidas/lab34_memoria.parquet`. En Git solo van agregados.
- **Selección:** las 10 reglas con mejor t en validación, pero solo entre las que también tienen t > 0 en entrenamiento.
- **Control de suerte en validación:** Reality Check de White sobre todas las reglas evaluadas.
  - Es el máximo de t en validación frente a 500 réplicas de bootstrap estacionario por días (bloque medio de 10), con las series centradas.
  - Se informa como p_RC.
- **H1 (prueba, una sola vez):** alguna de las 10 elegidas tiene rendimiento neto medio diario > 0 en 2022–2024.
  - p unilateral por bootstrap de bloques de 20 días (4000 réplicas, semilla 20261209).
  - Corrección de Holm sobre las 10 y α 0,05.
- **Adopción:** las reglas que pasen Holm aparecen en la ficha de su activo como «patrón en observación» y una cuenta simulada en vivo las sigue. Antes de cualquier otro uso, se validan en vivo.
- **Análisis del patrón (descriptivo):**
  - Qué rasgos, ventanas, horizontes y direcciones dominan entre las mejores.
  - La correlación de rangos (Spearman) entre la t de entrenamiento, la de validación y la de prueba de todas las reglas: si lo que gana en un tramo sigue ganando en el siguiente.

## Adenda C7

```propuesta
{"id": "LAB-34", "mecanismo": "Si existieran ineficiencias intradía repetibles en la reacción a movimientos recientes, al salto de la noche o a la posición en el rango del día, una búsqueda amplia guiada por la validación las encontraría y se mantendrían en datos posteriores; el procedimiento completo es la única variante pre-registrada", "referencia": "White 2000 (A reality check for data snooping, Econometrica); Harvey, Liu y Zhu 2016 (... and the cross-section of expected returns); Bailey y López de Prado 2014 (The deflated Sharpe ratio)", "informacion": "barras de 15 minutos de 16 activos (precio de cierre) y VIX diario", "frecuencia": "intradía (una operación diaria como máximo por regla)", "variantes": 1, "n_esperado": 750, "sigma": 0.003, "efecto_esperado": 0.0003}
```
