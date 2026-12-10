# LAB-31 · resultados

Generado por `herramientas/lab31.py` con el protocolo de la etiqueta `LAB-31`.

Ventanas de prueba a 1 día (2023–2024): 1462. Puntaje medio A 0.13212, B 0.13510. Cobertura A 89.0 %, B 89.0 %.

| activo | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |
|---|---:|---:|---:|---:|---|---|
| BTC/USD | 0.12497 | 0.12980 | 88.5 % | 89.5 % | 0.03384 / 0.03573 | 91.1 / 91.2 % |
| ETH/USD | 0.13927 | 0.14039 | 89.5 % | 88.5 % | 0.03847 / 0.03909 | 90.9 / 90.8 % |

- **H1, B frente a A:** diferencia -0.002977 (positiva: B mejor), IC 95 % -0.008130 a 0.001161, p = 0.9000 con 48 conglomerados → **no pasa**.
- **Adopción:** no.

## Lectura

- **Resultado:** en cripto la realizada de 15 minutos es **peor** que la media de cierres diarios: +2,3 % de puntaje, en BTC y en ETH, y también a 2 horas. No se adopta.
- **Explicación probable, no comprobada:** las barras cripto de Alpaca vienen de una sola plaza con poca liquidez. Los rebotes entre compra y venta y los precios que no cambian inflan la suma de rendimientos al cuadrado. Con 96 barras al día ese ruido pesa más que la información extra.
- **Lección:** que algo funcione en acciones no garantiza que funcione en cripto. Hay que probarlo en cada mercado.
- **Qué hace el agente:** la cripto sigue con la volatilidad de cierres diarios, así que la espera de unos 20 días en vivo para BTC y ETH se mantiene.
