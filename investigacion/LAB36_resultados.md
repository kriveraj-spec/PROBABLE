# LAB-36 · resultados

Generado por `herramientas/lab36.py` con el protocolo de la etiqueta `LAB-36`.

Ventanas a 5 sesiones (2022–2024): 5984. Puntaje medio A (VIX) 0.11750, B (mezcla) 0.11707, ambos con la escala aprendida. Cobertura A 89.7 %, B 89.7 %.

| activo | puntaje A | puntaje B | cobertura A | cobertura B |
|---|---:|---:|---:|---:|
| SPY | 0.09352 | 0.09379 | 91.2 % | 91.3 % |
| QQQ | 0.12532 | 0.12483 | 91.3 % | 90.8 % |
| IWM | 0.14468 | 0.14366 | 86.4 % | 88.1 % |
| DIA | 0.08576 | 0.08627 | 89.6 % | 89.6 % |
| XLE | 0.15302 | 0.15208 | 90.9 % | 90.1 % |
| XLF | 0.11464 | 0.11575 | 91.7 % | 90.5 % |
| XLK | 0.13831 | 0.13669 | 87.2 % | 88.0 % |
| XLV | 0.08478 | 0.08351 | 89.2 % | 89.3 % |

- A 1 sesión(es): puntaje A 0.05223, B 0.05194; cobertura A 90.2 %, B 89.9 %.
- A 2 sesión(es): puntaje A 0.07449, B 0.07425; cobertura A 89.5 %, B 89.8 %.

- **H1, B frente a A:** diferencia 0.000432 (positiva: B mejor), IC 95 % -0.000548 a 0.001399, p = 0.1830 con 96 conglomerados → **no pasa**.
- **Adopción:** no.

## Lectura

- **No pasa (p 0,18).** Con la escala aprendida en los dos sistemas, la ventaja de la mezcla baja de 1,9 % (LAB-32) a 0,4 %, y ambos cubren 89,7 %.
- **Por qué:** la escala aprendida ya corrige el nivel del rango con los errores recientes. Eso era casi todo lo que la mezcla aportaba a 5 sesiones. A 1 día la mezcla sí sigue sirviendo, como se adoptó en LAB-30 para el pronóstico intradía.
- **Conclusión para el pronóstico diario:** el rango a 1, 2 y 5 sesiones ya está cerca de lo que se puede lograr con esta información. Cubre 89–90 % de lo prometido, y las mejoras restantes son de décimas de punto.
