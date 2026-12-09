# LAB-23 · resultados

Generado por `herramientas/lab23.py` con el protocolo de la etiqueta `LAB-23`.

| Ejecución | Rend. anual | Peor caída | Peor semana | CVaR 5 % semanal |
|---|---:|---:|---:|---:|
| A: cierre siguiente | +7.01 % | -12.68 % | -5.57 % | -2.59 % |
| B: apertura siguiente | +7.05 % | -13.39 % | -5.04 % | -2.52 % |

- Ventana 2020: peor caída A -11.50 %, B -11.22 %.
- Ventana 2022: peor caída A -12.68 %, B -13.39 %.
- **H1 (CVaR 5 % de B menos severo):** diferencia +0.076 puntos, IC 95 % -0.002 a +0.155, p = 0.0302 → **pasa**.
- **Adopción** (H1 y rendimiento no más de 0,5 puntos peor): **sí**.

## Lectura (Claude)

- **Pasa el criterio, pero por poco y con un efecto pequeño.**
  - El 5 % de peores semanas pierde en promedio 2,52 % en vez de 2,59 %. La peor semana mejora de −5,6 % a −5,0 %.
  - El rendimiento queda igual (7,05 % frente a 7,01 %).
  - El IC 95 % casi toca cero, y la peor caída de 2022 fue algo peor (−13,4 % frente a −12,7 %).
- **Decisión según el protocolo:** se adopta. Como no quedan datos históricos intactos, la validación es en vivo: la cuenta simulada «ejecución a la apertura (LAB-23)» corre junto a la actual desde el 2026-12-09.
- **Lección:** el primer golpe de un crash no se arregla con el momento de ejecución. Gana un poco, pero el grueso del daño ocurre entre el cierre en que sube el VIX y el siguiente, y se debe a que la caída llega sin aviso previo.
