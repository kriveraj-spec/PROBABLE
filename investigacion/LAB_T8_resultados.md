# LAB-T8 · resultados (ensayo de integración)

Generado por `herramientas/labt8.py` con el protocolo de `investigacion/LAB_T8.md`. Decisiones de las 10:00 a las 14:00 (NY), SPY, QQQ, IWM, DIA, TLT, 2016–2024, SIP. **Dentro de muestra:** las ventajas de la Fed y de las subastas se midieron en estos mismos años, así que esto prueba que las piezas encajan y cuánto aporta cada regla, no que haya ventaja nueva. La prueba real es la liga en vivo.

| variante | apuestas | sesiones | acierto_% | neto_pb_por_unidad | sharpe_anual | peor_caida_pb | 2016–19 | 2020–21 | 2022–24 |
|---|---|---|---|---|---|---|---|---|---|
| integral-v1 completo (Kelly + freno) | 1136 | 142 | 49.9 | -1.14 | -0.24 | -2525.3 | -2.64 | -0.15 | 0.29 |
| mismas apuestas, tamaño fijo | 1136 | 142 | 49.9 | -0.96 | -0.2 | -2399.7 | -2.56 | 0.35 | 0.36 |
| sin freno (Kelly) | 1136 | 142 | 49.9 | -1.14 | -0.24 | -2525.3 | -2.64 | -0.15 | 0.29 |
| siempre sube, sin filtro de costo (índices) | 45042 | 2254 | 53.6 | -1.92 | -1.13 | -94330.6 | -2.04 | -1.43 | -2.08 |
| todas las señales sin filtro de costo | 50661 | 2254 | 53.0 | -1.95 | -1.26 | -106687.4 | -2.05 | -1.29 | -2.25 |

Neto por unidad = neto medio tras costos por apuesta (ponderado por el tamaño cuando corresponde), en pb.

Qué decidió el integral en cada ventana:

- ventaja no cubre el costo: paso: 55142
- ventaja supera el costo: 1136
