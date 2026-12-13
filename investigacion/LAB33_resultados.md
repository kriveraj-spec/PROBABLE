# LAB-33 · resultados

Generado por `herramientas/lab33.py` con el protocolo de la etiqueta `LAB-33`.

Ventanas de prueba a 5 sesiones (2022–2024): 7480. Puntaje medio A (fija) 0.11458, B (móvil) 0.11421. Cobertura A 87.6 %, B 87.8 %.

| activo | puntaje A | puntaje B | cobertura A | cobertura B |
|---|---:|---:|---:|---:|
| SPY | 0.09642 | 0.09703 | 83.7 % | 85.3 % |
| QQQ | 0.12476 | 0.12869 | 87.6 % | 85.2 % |
| IWM | 0.14531 | 0.14426 | 85.0 % | 86.2 % |
| DIA | 0.08487 | 0.08569 | 88.8 % | 86.9 % |
| XLE | 0.15157 | 0.15400 | 89.3 % | 92.4 % |
| XLF | 0.11440 | 0.11418 | 92.9 % | 89.6 % |
| XLK | 0.15719 | 0.14343 | 75.5 % | 82.4 % |
| XLV | 0.08458 | 0.08500 | 91.3 % | 89.0 % |
| TLT | 0.09373 | 0.09474 | 91.4 % | 90.1 % |
| GLD | 0.09298 | 0.09508 | 90.5 % | 90.8 % |

- A 1 sesión(es): puntaje A 0.05115, B 0.05071; cobertura A 89.5 %, B 88.8 %.
- A 2 sesión(es): puntaje A 0.07242, B 0.07203; cobertura A 88.8 %, B 88.5 %.

- **H1, B frente a A:** diferencia 0.000372 (positiva: B mejor), IC 95 % -0.001327 a 0.002211, p = 0.3658 con 120 conglomerados → **no pasa**.
- **Adopción:** no.

## Lectura

- **Resultado:** la calibración móvil prácticamente empata con la fija (−0,3 %, p 0,37). La cobertura total casi no cambia: 87,6 % frente a 87,8 %. No se adopta.
- **Por qué empata:** arregla XLK (de 75,5 % a 82,4 %), pero pierde cobertura en QQQ, DIA, XLF y XLV. Con 750 sesiones se adapta tarde a los cambios rápidos y añade ruido donde no hacía falta.
- **Lectura:** la falta de cobertura a 5 sesiones en 2022–2024 no se corrige recalibrando la forma de z. Más bien hubo semanas que el VIX no anticipó. En vivo lo vigilan la escala aprendida y la confianza.
