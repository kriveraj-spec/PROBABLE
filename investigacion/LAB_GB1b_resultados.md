# LAB-GB1b · Práctica a ciegas sin días repetidos (resultados)

Generado por `herramientas/labgb1.py` con el protocolo de `investigacion/LAB_GB1.md`, escrito antes de la corrida. R = ganancia neta entre lo arriesgado.

Vivió **40,000 vidas** a ciegas en 2016–2021: 320,000,000 decisiones y 3,479,071 operaciones simuladas, 47.5 % ganadoras.

**Forma elegida:** fechas, olvido 1.0, previa 20000, margen 0.15 R. **La mejor que sí opera:** fechas, olvido 1.0, previa 200, margen 0.05 R.

## ¿Mejoró practicando?

Nota: milésimas de R por oportunidad; el menor entre lo ganado y lo ganado sobre un día cualquiera.

| vidas | mejor forma hasta ahí | su nota |
|---:|---|---:|
| 300 | todo, olvido 0.99995, previa 2000, margen 0.00 R | +0.62 |
| 1,000 | fechas, olvido 0.99999, previa 2000, margen 0.05 R | +1.56 |
| 3,000 | fechas, olvido 0.99995, previa 200, margen 0.00 R | +0.16 |
| 10,000 | fechas, olvido 1.0, previa 20000, margen 0.15 R | +0.00 |
| 30,000 | fechas, olvido 1.0, previa 20000, margen 0.15 R | +0.00 |

| en vidas nuevas | nota | error | R neto | sobre un día cualquiera | operaciones por vida |
|---|---:|---:|---:|---:|---:|
| la elegida | +0.00 | 0.00 | +0.00 | +0.00 | 0 |
| la mejor que sí opera | -1.02 | 0.21 | +12.56 | -0.98 | 610 |
| la de defecto | -2.33 | 0.23 | +9.02 | -2.30 | 724 |

| qué mira | vidas | nota media |
|---|---:|---:|
| fechas | 25,968 | -0.08 |
| voces de trader | 8,471 | -0.27 |
| TradingView | 2,944 | -0.73 |
| gráficos clásicos | 970 | -1.95 |
| fuerza y volumen | 893 | -2.16 |
| todo | 754 | -2.48 |

**No hubo examen.** Lo elegido no gana nada en vidas nuevas (su nota no llega a dos errores sobre cero), así que 2022–2024 no se volvió a mirar. Veredicto: **NO PASA**.

Quedan fuera los titulares, el footprint, los ojos dentro del día y los niveles del PR 280. Fuente: velas diarias SIP de Alpaca; solo se publican agregados.
