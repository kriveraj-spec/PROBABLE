# LAB-60 · resultados (cerebro-v2: se autocalibra y solo entra cuando demostró que acierta)

Generado por `herramientas/lab60.py` con el protocolo `investigacion/LAB60.md`.

276273 momentos de decisión de 16 activos (2016–2024), 63 cosas observadas. Se juzga 2022–2024.

## Hipótesis

- **H1 (cuando entra, gana tras costos y a «siempre sube»):** 0 apuestas; neto — pb (p —); sobre la deriva — pb (p —). **No pasa.**
- **H2 (aprendió de sus errores: rinde más por oportunidad que cerebro-v1):** +5.814 pb por oportunidad y sesión (p 0.305). **No pasa.**
- **H3 (su inclinación a 2 h calibrada predice mejor que la tasa fija 52.1 %):** Brier -3.10 ×10⁻⁴ mejor por sesión (p 0.921). **No pasa.**

| Versión | Oportunidades | Espera | Apuestas | Acierto | Dice sube | Neto (pb) | Sobre deriva (pb) |
|---|---|---|---|---|---|---|---|
| cerebro-v1 | 94010 | 2 % | 91956 | 50.1 % | 68 % | -6.33 | -24.91 |
| cerebro-v2 (autocalibrado) | 94762 | 100 % | 0 | — % | — % | — | — |

## Cuánto vale su propia predicción al cierre de 2024

β = 1 sería una predicción que se cumple entera; 0, que no vale nada. Solo entra si el límite bajo es > 0.

| Plazo | β | Límite bajo | Apuestas 2022–2024 |
|---|---|---|---|
| 2 h | -0.369 | -0.898 | 0 |
| al cierre de hoy | -0.535 | -0.953 | 0 |
| al cierre de mañana | -0.222 | -0.771 | 0 |
| a 5 días | -0.360 | -1.198 | 0 |

## Cuándo se animó a entrar (parte de oportunidades por trimestre)

2016Q1 8 % · 2016Q3 13 % · 2016Q4 14 % · 2018Q1 1 %

## Diagnóstico automático (2022–2024)

Menos de 30 apuestas: no hay nada que diagnosticar.
