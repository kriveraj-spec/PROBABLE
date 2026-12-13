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

## Lectura (Claude, 13-dic)

- **A 2 horas el integral pierde ~1 pb por apuesta tras costos**, aun usando solo la señal de la Fed, que sí pasó en LAB-44. En sus ventanas el bruto fue de ≈ +1,6 pb frente a un costo de ≈ 2,5 pb. La ventaja de la víspera de la Fed (+24,5 pb) está en **mantener la posición** de 14:00 de la víspera a 13:45 del día, noche incluida; cortarla en ventanas de 2 h paga hasta 8 costos y deja fuera la noche.
- Es la lección de Medallion y de las Tortugas al revés: una ventaja pequeña solo sirve si se paga el costo una vez. Lección L45 en la memoria del cerebro.
- Kelly no cambia casi nada (la volatilidad a 2 h es tan baja que el tamaño queda en el tope) y el freno no se activó en 2016–2024.
- **Adenda antes de la primera sesión de la liga (14-dic):** `senales_validadas.json` pasa a usar la ventaja medida dentro de las ventanas de 2 h (deriva 0,6 pb, Fed 1,6 pb). Con eso integral-v1 se queda quieto en la liga salvo que una señal nueva sí cubra el costo a 2 h, que es lo correcto. La forma rentable (posición de varios días, un solo costo) queda guardada en cada señal (`pb_posicion`) para un **libro integral** en la cuenta paper tras la congelación, junto al libro `fomc_previa` que ya arranca el 15-ene-2027.
