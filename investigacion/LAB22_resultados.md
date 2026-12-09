# LAB-22 · resultados

Generado por `herramientas/lab22.py` con el protocolo de la etiqueta `LAB-22`.

Meses evaluados: 635 (1972-01–2024-11); caídas de más de 5 %: 63.

| modelo | Brier total | 1972–1994 | 1995–2009 | 2010–2024 |
|---|---:|---:|---:|---:|
| base | 0.08647 | 0.07540 | 0.10249 | 0.08744 |
| nivel | 0.08681 | 0.07534 | 0.10371 | 0.08749 |
| cambio | 0.08631 | 0.07566 | 0.09993 | 0.08903 |

- **H1, nivel frente a base:** diferencia 0.000333, IC 95 % -0.000365 a 0.001113, p = 0.8195 → **no pasa**.
- **H2, cambio frente a base:** diferencia -0.000167, IC 95 % -0.001764 a 0.001135, p = 0.4407 → **no pasa**.

## Lectura (Claude)

- **No pasa.**
  - El nivel del diferencial empeora un poco el Brier.
  - El cambio en 3 meses ayuda en 1995–2009 (0,0999 frente a 0,1025), que incluye la crisis financiera de 2008, pero empeora en 2010–2024. En total la mejora es mínima y no se distingue del azar (p 0,44).
- **Por qué:** cuando el crédito se tensa, la volatilidad del mercado ya subió. Lo que el crédito "sabe" ya está casi todo en la volatilidad del mes.
- **Decisión:** el crédito no entra al riesgo del agente.
- **Lección:** ya no basta con fuentes mensuales clásicas (curva, crédito, VIX y su estructura). Todas se reflejan en la volatilidad. La siguiente mejora de riesgo no vendrá de otra serie mensual, sino de la evidencia en vivo o de cambiar de horizonte.
