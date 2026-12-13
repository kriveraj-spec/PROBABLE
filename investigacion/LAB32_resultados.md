# LAB-32 · resultados

Generado por `herramientas/lab32.py` con el protocolo de la etiqueta `LAB-32`.

Ventanas de prueba a 5 sesiones (2022–2024): 5984. Puntaje medio A (VIX) 0.12011, B (mezcla) 0.11780. Cobertura A 86.7 %, B 87.0 %.

| ETF | puntaje A | puntaje B | cobertura A | cobertura B |
|---|---:|---:|---:|---:|
| SPY | 0.09842 | 0.09664 | 82.1 % | 82.9 % |
| QQQ | 0.12872 | 0.12621 | 81.8 % | 83.3 % |
| IWM | 0.14554 | 0.14287 | 84.5 % | 87.0 % |
| DIA | 0.08459 | 0.08508 | 88.9 % | 88.9 % |
| XLE | 0.15160 | 0.15082 | 90.8 % | 89.0 % |
| XLF | 0.11589 | 0.11467 | 93.2 % | 91.3 % |
| XLK | 0.14963 | 0.14254 | 78.9 % | 81.8 % |
| XLV | 0.08645 | 0.08355 | 93.2 % | 91.7 % |

- **H1, B frente a A:** diferencia 0.002309 (positiva: B mejor), IC 95 % 0.000947 a 0.003893, p = 0.0003 con 96 conglomerados → **pasa**.
- **Adopción:** no.

## Lectura

- **H1 pasa:** la mezcla mejora el rango a 5 sesiones 1,9 % (p 0,0003) en 7 de 8 ETF.
- **No se adopta:** la cobertura de B quedó en 86,999 %, una milésima por debajo del 87 % pre-registrado, y la regla se respeta tal cual. Moverla después de ver el dato sería sobreajuste.
- **El rango a 5 sesiones se queda corto también con solo el VIX:** A cubre 86,7 % (XLK 79 %, SPY y QQQ 82 %), así que la falta de cobertura no viene de la mezcla. En vivo la corrige en parte la escala aprendida (`ajuste_aprendido`).
- **Siguiente paso:** cualquier cambio, como recalibrar el horizonte de 5 sesiones o volver a intentar la mezcla, va en un protocolo nuevo y pre-registrado.
