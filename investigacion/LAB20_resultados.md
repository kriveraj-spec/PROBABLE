# LAB-20 · resultados

Generado por `herramientas/lab20.py` con el protocolo de la etiqueta `LAB-20`.

Ventanas evaluadas 2022–2024: 3747; caídas de más de 1 % en una hora: 22.

| método | alertas | detectadas | falsas | omitidas | Brier |
|---|---:|---:|---:|---:|---:|
| historica | 0 | 0 | 0 | 22 | 0.005839 |
| normal | 86 | 5 | 81 | 17 | 0.005783 |
| combinada | 46 | 4 | 42 | 18 | 0.005705 |

- H1 combinada frente a histórica: diferencia -0.000134, IC 95 % -0.000503 a 0.000175, p = 0.2300 → **no pasa**.
- H2 combinada frente a normal: diferencia -0.000078, IC 95 % -0.000197 a 0.000065, p = 0.1350 → **no pasa**.
- Umbral de aviso descriptivo: 10 %.

## Lectura (Claude)

- **No se confirma fuera de muestra.**
  - El aprendiz combinado vuelve a tener el menor Brier (0,005705, frente a 0,005839 de la histórica y 0,005783 de la normal).
  - Pero en 2022–2024 la mejora es un tercio de la del diseño, y no se distingue del azar (H1 p = 0,23; H2 p = 0,14).
- **Como alarma:** 46 avisos, 4 caídas detectadas de 22 y 42 falsas alarmas. Es poco útil para operar.
- **Decisión:** las alertas horarias **no entran al agente**. El PR #60 queda como herramienta de investigación. La señal de riesgo diaria y semanal (lecciones 21, 23 y 24) sí está validada; la horaria no.
- Coherente con todo lo anterior: el riesgo es algo predecible, pero a una hora y con eventos tan raros (0,6 % de las horas), la muestra no alcanza para distinguir un buen modelo de la frecuencia histórica.
