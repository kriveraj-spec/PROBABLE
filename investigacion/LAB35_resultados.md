# LAB-35 · resultados

Generado por `herramientas/lab35.py` con el protocolo de la etiqueta `LAB-35`.

Ventanas a 5 sesiones (2022–2024): 7480. Puntaje medio A (escala aprendida) 0.11289, B (ACI) 0.11321. Cobertura A 89.2 %, B 89.1 %. α final medio de B 0.070.

| activo | puntaje A | puntaje B | cobertura A | cobertura B |
|---|---:|---:|---:|---:|
| SPY | 0.09396 | 0.09626 | 91.4 % | 88.9 % |
| QQQ | 0.12549 | 0.12561 | 90.8 % | 89.7 % |
| IWM | 0.14436 | 0.14310 | 86.8 % | 87.8 % |
| DIA | 0.08595 | 0.08512 | 89.3 % | 88.5 % |
| XLE | 0.15287 | 0.15358 | 90.1 % | 89.7 % |
| XLF | 0.11457 | 0.11440 | 90.9 % | 90.8 % |
| XLK | 0.13947 | 0.14145 | 86.9 % | 86.6 % |
| XLV | 0.08444 | 0.08441 | 88.9 % | 89.4 % |
| TLT | 0.09413 | 0.09351 | 87.3 % | 89.6 % |
| GLD | 0.09370 | 0.09468 | 89.4 % | 89.8 % |

Cobertura por año: 2022: A 90.4 %, B 90.0 %; 2023: A 88.9 %, B 88.2 %; 2024: A 88.2 %, B 89.1 %.

- A 1 sesión(es): puntaje A 0.05040, B 0.05031; cobertura A 89.8 %, B 90.2 %.
- A 2 sesión(es): puntaje A 0.07154, B 0.07160; cobertura A 89.4 %, B 89.7 %.

- **H1, B frente a A:** diferencia -0.000318 (positiva: B mejor), IC 95 % -0.001036 a 0.000426, p = 0.8055 con 120 conglomerados → **no pasa**.
- **Adopción:** no.

## Lectura

- **ACI no mejora:** empata con la escala aprendida vigente (p 0,81). No se adopta.
- **Hallazgo útil:** la escala aprendida que ya usa el sistema lleva la cobertura a 5 sesiones de 87,6 % (sin corrección, LAB-33) a 89,2 %, casi el 90 % prometido. El problema que motivó LAB-32 a LAB-35 ya estaba resuelto en vivo, aunque esos estudios no lo incluían.
- **Consecuencia:** la mezcla VIX + volatilidad propia de LAB-32, que mejoraba el puntaje 1,9 % pero se quedó a una milésima de la cobertura mínima, se debe volver a probar **junto con** la escala aprendida, como funcionaría en vivo. Es el siguiente protocolo (LAB-36).
