# LAB-38 · resultados

Generado por `herramientas/lab38.py` con el protocolo de la etiqueta `LAB-38`.

Ventanas de 2 horas (2022–2024): 202884 en 15 activos. Puntaje medio A (σ del día previo) 257.12 pb, B (con la sesión en curso) 253.43 pb. Cobertura A 89.3 %, B 88.9 %.

| activo | puntaje A pb | puntaje B pb | mejora | cobertura A | cobertura B |
|---|---:|---:|---:|---:|---:|
| AAPL | 279.09 | 276.48 | +0.9 % | 87.7 % | 87.2 % |
| DIA | 170.43 | 167.60 | +1.7 % | 86.6 % | 86.2 % |
| FCX | 393.04 | 392.77 | +0.1 % | 90.9 % | 90.1 % |
| GLD | 137.23 | 134.92 | +1.7 % | 89.6 % | 90.1 % |
| IWM | 253.28 | 249.98 | +1.3 % | 91.6 % | 90.6 % |
| MSFT | 280.85 | 275.82 | +1.8 % | 90.5 % | 90.1 % |
| NVDA | 526.17 | 513.27 | +2.5 % | 88.1 % | 87.9 % |
| QQQ | 247.08 | 244.12 | +1.2 % | 88.7 % | 88.1 % |
| SCCO | 336.54 | 334.20 | +0.7 % | 92.8 % | 91.9 % |
| SPY | 190.95 | 188.03 | +1.5 % | 88.0 % | 87.3 % |
| TLT | 157.09 | 153.86 | +2.1 % | 90.6 % | 90.8 % |
| XLE | 265.03 | 260.04 | +1.9 % | 89.5 % | 89.6 % |
| XLF | 199.44 | 195.50 | +2.0 % | 86.9 % | 86.9 % |
| XLK | 261.21 | 257.88 | +1.3 % | 88.5 % | 87.9 % |
| XLV | 158.98 | 156.75 | +1.4 % | 88.9 % | 88.6 % |

Cobertura por año: 2022: A 88.0 %, B 87.6 %; 2023: A 89.4 %, B 88.9 %; 2024: A 90.4 %, B 90.2 %.

Por tramo: mañana: A 272.30, B 268.32 pb; tarde: A 241.88, B 238.49 pb.

- **H1, B frente a A:** diferencia 3.683 pb (positiva: B mejor), IC 95 % 2.662 a 4.785 pb, p = 0.0000 con 180 conglomerados → **pasa**.
- **Adopción:** sí.
## Lectura

- **Pasa con claridad:** mejora en los 15 activos (entre +0,1 % en FCX y +2,5 % en NVDA), y la cobertura queda en 88,9 %. Mejora tanto en la mañana como en la tarde.
- **Comprobación aparte (no pre-registrada):** en vivo, los ETF usan como σ previa la mezcla VIX + realizada de LAB-30, no la realizada sola. Con esa σ la mejora sigue en los 8 ETF, aunque menor (+0,2 % a +1,2 %), sin perder cobertura.
- **Adopción (11-dic):** `intradia_vivo` usa la escala con la sesión en curso en acciones y ETF; cripto sigue igual, porque LAB-31 mostró que la volatilidad de 15 minutos de cripto empeora el rango.
  - La calibración nueva va en `calibraciones/intradia_2h.npz`: 2.001 cuantiles de z por activo, sin fechas ni precios.
  - La memoria y la mezcla del PR 106 solo aprenden de pronósticos hechos con la misma escala, así que reinician en acciones y ETF.
- **Pre-registro:** el protocolo y el código se publicaron en la rama (commit 2f0698a) antes de correr. La etiqueta `LAB-38` es local, porque desde la nube no se pueden subir etiquetas.
