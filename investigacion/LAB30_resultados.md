# LAB-30 · resultados

Generado por `herramientas/lab30.py` con el protocolo de la etiqueta `LAB-30`.

Ventanas de prueba a 1 sesión (2022–2024): 6016. Puntaje medio A (VIX) 0.05317, B (mezcla) 0.05226. Cobertura A 88.5 %, B 88.4 %.

| ETF | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |
|---|---:|---:|---:|---:|---|---|
| SPY | 0.04411 | 0.04387 | 84.7 % | 85.5 % | 0.01868 / 0.01873 | 85.3 / 86.0 % |
| QQQ | 0.06039 | 0.05955 | 83.1 % | 85.5 % | 0.02441 / 0.02424 | 84.8 / 86.3 % |
| IWM | 0.06201 | 0.06043 | 86.7 % | 88.4 % | 0.02428 / 0.02431 | 88.0 / 89.8 % |
| DIA | 0.03764 | 0.03775 | 91.1 % | 89.9 % | 0.01611 / 0.01641 | 88.3 / 87.0 % |
| XLE | 0.06741 | 0.06660 | 92.6 % | 91.5 % | 0.02543 / 0.02549 | 91.4 / 89.9 % |
| XLF | 0.04867 | 0.04789 | 94.0 % | 90.6 % | 0.01870 / 0.01887 | 92.6 / 89.8 % |
| XLK | 0.06773 | 0.06584 | 81.2 % | 84.2 % | 0.02619 / 0.02565 | 82.7 / 85.6 % |
| XLV | 0.03744 | 0.03614 | 94.8 % | 91.9 % | 0.01532 / 0.01531 | 92.0 / 90.2 % |

- **H1, B frente a A:** diferencia 0.000915 (positiva: B mejor), IC 95 % 0.000513 a 0.001404, p = 0.0000 con 96 conglomerados → **pasa**.
- **Adopción:** sí.

## Lectura

- **Resultado:** la mezcla gana con claridad. El puntaje mejora 1,7 %, unas cuatro veces más que la mejora de LAB-25. Mejoran 7 de 8 ETF y p < 0,001.
- **Cobertura:** la total queda igual, pero se reparte mejor entre ETF. Con solo el VIX iba de 81 % (XLK) a 95 % (XLV); con la mezcla, de 84 % a 92 %. El VIX es del S&P 500, así que exagera el riesgo de los sectores tranquilos y se queda corto en los movidos. La realizada corrige eso.
- **A 2 horas:** queda prácticamente igual.
- **Adopción, según el protocolo:**
  - El diario a 2 horas y la ficha de los 8 ETF usan la mezcla 50/50.
  - En vivo se usa solo el VIX hasta juntar 5 días de realizada.
  - Se valida en vivo.
