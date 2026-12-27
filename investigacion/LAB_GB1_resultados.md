# LAB-GB1 · Práctica a ciegas de operaciones completas (resultados)

Generado por `herramientas/labgb1.py` con el protocolo de `investigacion/LAB_GB1.md`, escrito antes de la corrida. R = ganancia neta entre lo arriesgado.

Vivió **40,112 vidas** a ciegas en 2016–2021: 320,896,000 decisiones y 27,595,134 operaciones simuladas, 48.0 % ganadoras.

**Forma elegida:** todo, olvido 1.0, previa 200, margen 0.15 R. **La mejor que sí opera:** todo, olvido 1.0, previa 200, margen 0.15 R.

## Examen en 2022–2024, una sola vez

| quién decide | operaciones | gana | compras | R por operación | sobre un día cualquiera | p gana | p sobre un día cualquiera |
|---|---:|---:|---:|---:|---:|---:|---:|
| **lo que aprendió** | 3,766 | 42.2 % | 99 % | +0.046 | -0.029 | 0.1160 | 0.4686 |
| la mejor que sí opera | 3,766 | 42.2 % | 99 % | +0.046 | -0.029 | 0.1160 | 0.4686 |
| forma por defecto | 5,630 | 40.9 % | 69 % | -0.057 | -0.070 | 0.9314 | 0.9552 |
| seguir la inclinación · fecha | 29,036 | 49.6 % | 55 % | -0.010 | +0.003 | 0.9316 | 0.2782 |
| comprar siempre · fecha | 29,781 | 50.1 % | 100 % | -0.007 | -0.002 | 0.6856 | 0.4996 |
| seguir la inclinación · corto | 17,211 | 44.6 % | 55 % | -0.029 | +0.010 | 0.9824 | 0.4204 |
| comprar siempre · corto | 17,622 | 45.2 % | 100 % | -0.020 | -0.015 | 0.6008 | 0.5350 |
| seguir la inclinación · medio | 7,166 | 46.6 % | 55 % | -0.003 | -0.006 | 0.3330 | 0.4012 |
| comprar siempre · medio | 7,223 | 48.7 % | 100 % | +0.031 | -0.003 | 0.3382 | 0.5762 |
| seguir la inclinación · tendencia | 4,331 | 41.3 % | 54 % | +0.014 | +0.004 | 0.5394 | 0.6874 |
| comprar siempre · tendencia | 4,351 | 42.5 % | 100 % | +0.074 | -0.004 | 0.1360 | 0.4856 |

**H1 (gana después de costos): no pasa. H2 (mejor que un día cualquiera): no pasa. Veredicto: NO PASA.**

Cuenta ficticia de US$ 10.000: termina en 11,461 con 579 operaciones y una caída de -23.0 % (medida solo al cerrar cada operación). SPY: 12,819, caída -24.5 %.

## ¿Mejoró practicando?

Nota: milésimas de R por oportunidad; el menor entre lo ganado y lo ganado sobre un día cualquiera.

| vidas | mejor forma hasta ahí | su nota |
|---:|---|---:|
| 300 | todo, olvido 0.99995, previa 2000, margen 0.00 R | -5.26 |
| 1,000 | todo, olvido 0.99999, previa 200, margen 0.15 R | +3.23 |
| 3,000 | todo, olvido 0.99999, previa 200, margen 0.05 R | +1.95 |
| 10,000 | todo, olvido 1.0, previa 200, margen 0.05 R | +1.66 |
| 30,000 | todo, olvido 1.0, previa 200, margen 0.15 R | +1.78 |

| en vidas nuevas | nota | error | R neto | sobre un día cualquiera | operaciones por vida |
|---|---:|---:|---:|---:|---:|
| la elegida | +2.07 | 0.25 | +11.41 | +2.22 | 704 |
| la mejor que sí opera | +2.07 | 0.25 | +11.41 | +2.22 | 704 |
| la de defecto | -0.02 | 0.24 | +10.97 | +0.11 | 734 |

| qué mira | vidas | nota media |
|---|---:|---:|
| todo | 31,825 | +1.55 |
| fuerza y volumen | 2,198 | -0.29 |
| gráficos clásicos | 1,611 | -0.70 |
| fechas | 1,543 | -0.78 |
| TradingView | 1,474 | -0.89 |
| voces de trader | 1,461 | -0.92 |

## Cortes del examen (describen, no deciden)

| plan y lado | operaciones | gana | R | sobre un día cualquiera |
|---|---:|---:|---:|---:|
| compra · corto | 146 | 63.0 % | +0.277 | +0.294 |
| compra · medio | 107 | 54.2 % | +0.182 | +0.124 |
| compra · tendencia | 3,474 | 40.8 % | +0.031 | -0.049 |
| venta · corto | 8 | 62.5 % | +0.378 | +0.470 |
| venta · fecha | 1 | 100.0 % | +0.094 | +0.131 |
| venta · medio | 20 | 50.0 % | +0.005 | +0.018 |
| venta · tendencia | 10 | 70.0 % | +0.328 | +0.213 |

| año | operaciones | gana | R | sobre un día cualquiera |
|---|---:|---:|---:|---:|
| 2022 | 1,484 | 34.9 % | -0.138 | -0.216 |
| 2023 | 1,223 | 45.5 % | +0.104 | +0.037 |
| 2024 | 1,059 | 48.7 % | +0.238 | +0.157 |

Quedan fuera los titulares, el footprint, los ojos dentro del día y los niveles del PR 280. Fuente: velas diarias SIP de Alpaca; solo se publican agregados.
