# LAB-29 · resultados

Generado por `herramientas/lab29.py` con el protocolo de la etiqueta `LAB-29`.

Ventanas de prueba a 1 sesión (2022–2024): 12032. Puntaje medio A 0.06761, B 0.06755. Cobertura A 89.1 %, B 89.0 %.

| activo | puntaje A | puntaje B | cobertura A | cobertura B | b_día | b_semana | b_mes |
|---|---:|---:|---:|---:|---:|---:|---:|
| SPY | 0.04396 | 0.04444 | 87.5 % | 86.4 % | 0.29 | 0.42 | 0.20 |
| QQQ | 0.05978 | 0.05958 | 87.8 % | 88.3 % | 0.24 | 0.46 | 0.21 |
| IWM | 0.06070 | 0.06147 | 91.1 % | 89.6 % | 0.26 | 0.38 | 0.26 |
| DIA | 0.03855 | 0.03864 | 89.2 % | 88.7 % | 0.27 | 0.38 | 0.26 |
| XLE | 0.06723 | 0.06789 | 90.8 % | 91.9 % | 0.19 | 0.26 | 0.44 |
| XLF | 0.04923 | 0.04813 | 88.4 % | 90.8 % | 0.29 | 0.29 | 0.22 |
| XLK | 0.06504 | 0.06464 | 86.4 % | 85.6 % | 0.25 | 0.44 | 0.21 |
| XLV | 0.03613 | 0.03650 | 89.5 % | 90.6 % | 0.27 | 0.39 | 0.21 |
| TLT | 0.04606 | 0.04648 | 87.5 % | 86.2 % | 0.08 | 0.33 | 0.38 |
| GLD | 0.04010 | 0.03964 | 86.8 % | 88.3 % | 0.01 | 0.31 | 0.31 |
| CPER | 0.06212 | 0.06164 | 88.7 % | 88.0 % | 0.03 | 0.15 | 0.25 |
| FCX | 0.11251 | 0.11286 | 89.5 % | 90.7 % | 0.13 | 0.06 | 0.64 |
| SCCO | 0.10399 | 0.10348 | 91.0 % | 89.9 % | 0.10 | 0.20 | 0.50 |
| NVDA | 0.14843 | 0.14853 | 89.6 % | 88.3 % | 0.29 | 0.24 | 0.20 |
| AAPL | 0.07324 | 0.07230 | 91.5 % | 90.6 % | 0.29 | 0.26 | 0.28 |
| MSFT | 0.07475 | 0.07452 | 91.0 % | 89.4 % | 0.33 | 0.27 | 0.24 |

- **H1, B frente a A:** diferencia 0.000068 (positiva: B mejor), IC 95 % -0.000267 a 0.000440, p = 0.3488 con 192 conglomerados → **no pasa**.
- **Adopción:** no.

## Lectura

- **Resultado:** el HAR empata con la media exponencial: −0,1 % de puntaje, 9 de 16 activos mejoran, p 0,35. No se adopta.
- **Por qué:** con barras de 15 minutos, la media exponencial ya captura casi toda la información útil. La memoria larga extra no aporta en 2022–2024.
- **Prueba de dirección descartada:** antes de este protocolo esbocé "mantener solo de noche". El revisor C7 la bloqueó por falta de potencia: con 3 años no se distingue un efecto de 3 pb diarios. No se corrió.
- **Qué hace el agente:** sigue con la volatilidad de LAB-25. Ese frente parece cerca de su límite.
