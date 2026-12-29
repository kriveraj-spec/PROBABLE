# Experimentos propios de la mente · 2026-12-29 22:14 UTC

Generado por `herramientas/experimentador.py` (protocolo en `probable/experimentador.py`). La mente elige sola qué probar, lo pre-registra y lo prueba a ciegas: diseño 2016–21, verificación 2022–24 con control de falsos descubrimientos en línea (LORD++, 5 %), 2025+ sellado. Nada de esto opera: lo que pase queda como candidata para vigilar en sombra.

## Objetivo: subir el acierto

- Experimentos probados en total: **4938** en 28 tanda(s).
- Pasaron el diseño: 109. Pasaron también la verificación: **0**. Prometedoras (p < 0,05 en 2022–24 pero sin el nivel estricto): 10.
- Pistas abiertas (casi pasan en 2016–21; exploro a su alrededor): 60. Experimentos de seguimiento en esta tanda: 0.
- Pruebas de verificación gastadas: 109 (nivel de la próxima: 0.0000).

## Esta noche

| id | experimento | diseño (acierto vs base, pb, p) | verificación | veredicto |
|---|---|---|---|---|
| X-94d89c62d4 | Ir contra el movimiento de 5 sesiones de IWM 2 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, y mantener 1 sesión(es) | 59 vs 46 %, +51.0, 0.014 | — | descartada en el diseño |
| X-0fe6bea1e6 | Vender las empresas grandes más tranquilas contra su grupo entero 5 sesión(es) antes del evento (sesión antes de un feriado bursátil), solo si TLT está sobre su media de 50 sesiones, y mantener 2 sesión(es) | 46 vs 40 %, -7.5, 0.409 | — | descartada en el diseño |
| X-f1ca648927 | Vender las fondos de sectores con mejor mes contra su grupo entero 2 sesión(es) antes del evento (publicación del IPC (inflación, 8:30 NY)), solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 3 sesión(es) | 45 vs 43 %, -5.6, 0.387 | — | descartada en el diseño |
| X-97bf7c6855 | Ir contra el movimiento de 5 sesiones de DIA 1 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 2 sesión(es) | 73 vs 50 %, +115.8, 0.005 | 14 vs 49 %, -1.3 pb, p 0.556 (nivel 0.0000) | pasó el diseño, no la verificación |
| X-ba30ec0a2b | Comprar las empresas grandes que más se mueven contra su grupo entero 2 sesión(es) antes del evento (último día hábil del trimestre), y mantener 5 sesión(es) | 61 vs 44 %, +9.8, 0.291 | — | descartada en el diseño |
| X-1ef9ce7478 | Vender las empresas grandes más lejos de su máximo del año contra su grupo entero 2 sesión(es) antes del evento (pago de cupones del Tesoro (15 de feb, may, ago y nov)), y mantener 2 sesión(es) | 65 vs 41 %, +15.3, 0.109 | — | descartada en el diseño |
| X-23a78dd76b | Vender las empresas grandes contra su grupo entero 1 cierre(s) después de que salta más de 2 veces lo normal hacia abajo, solo si TLT está sobre su media de 50 sesiones, y mantener 3 sesión(es) | 51 vs 47 %, +2.1, 0.092 | — | descartada en el diseño |
| X-2fed3191aa | Ir contra el movimiento de 5 sesiones de SPY 2 cierre(s) después de que salta más de 2 veces lo normal hacia arriba, solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 5 sesión(es) | 62 vs 45 %, +85.8, 0.064 | — | descartada en el diseño |
| X-942b2b3352 | Comprar IEF contra SPY 1 cierre(s) después de que los bonos riesgosos (HYG) pierden contra los del Tesoro (IEF) más de lo normal en 5 sesiones, solo si TLT está sobre su media de 50 sesiones, y mantener 3 sesión(es) | 37 vs 37 %, +123.3, 0.007 | — | descartada en el diseño |
| X-2c38a21134 | Vender XLK 1 cierre(s) después de que salta más de 2 veces lo normal hacia abajo, solo si el activo está 15 % o más bajo su máximo de un año, y mantener 5 sesión(es) | 50 vs 24 %, -135.0, 0.359 | — | descartada en el diseño |

## Memoria larga: lo que pasó el diseño, medido también en 1994–2015

Las dos muestras que la idea no vio se juntan en una sola p y se comparan con el mismo nivel estricto (LORD++, 5 %). Un «eco» deja de ganar sin los días del empleo y de la Fed. Protocolo: `investigacion/LAB_ML1.md`.

Juzgadas 107: no alcanza 50, regla vieja 26, se cae 15, sin sustituto 13, confirmada 2, eco 1.

- **confirmada** · X-84fd881af1 Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es): p conjunta 0.00001 (nivel 0.00017)
- **eco** · X-48c2487988 Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es): p conjunta 0.00003 (nivel 0.00006)
- **confirmada** · X-6b268c8237 Comprar SPY contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es): p conjunta 0.00032 (nivel 0.00042)

## Temas: la misma idea prometedora en varios activos

Activos parecidos se mueven juntos: un tema cuenta como UNA pista. Con 3 o más activos la mente deja de replicarlo (gastaría nivel de LORD++ en lo mismo) y propone probarlo fuera de muestra.

| tema (evento, entrada, días, jugada, filtro) | activos |
|---|---|
| empleo|0|1|vs_TLT|tend_arriba | DIA, SPY, IWM |
| subasta_larga|-3|1|vs_TLT|tend_arriba | SBUX, CVX, MCD |
| subasta_larga|-3|2|vs_TLT|tend_arriba | SBUX, CVX, MCD |
| empleo|0|2|vs_TLT|tend_arriba | DIA, SPY |

## Año por año de lo más prometedor (2016–2024, salida dentro del año)

Un efecto real debería ganar en la mayoría de los años, no solo en uno o dos.

| experimento | años a favor | por año (acierto %, eventos) |
|---|---:|---|
| Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | 9/9 | 2016: 71 % (7), 2017: 75 % (12), 2018: 67 % (6), 2019: 62 % (8), 2020: 67 % (9), 2021: 67 % (9), 2022: 71 % (7), 2023: 86 % (7), 2024: 64 % (11) |
| Comprar SCCO contra SPY el mismo día del evento (informe de empleo (8:30 NY)), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 1 sesión(es) | 7/8 | 2017: 67 % (3), 2018: 67 % (6), 2019: 50 % (6), 2020: 50 % (8), 2021: 90 % (10), 2022: 73 % (11), 2023: 100 % (6), 2024: 22 % (9) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 3 sesión(es) | 7/9 | 2016: 40 % (5), 2017: 57 % (7), 2018: 75 % (4), 2019: 62 % (8), 2020: 67 % (6), 2021: 40 % (5), 2022: 67 % (3), 2023: 50 % (4), 2024: 80 % (5) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | 8/9 | 2016: 57 % (7), 2017: 53 % (19), 2018: 59 % (17), 2019: 44 % (25), 2020: 68 % (28), 2021: 61 % (31), 2022: 75 % (20), 2023: 64 % (22), 2024: 72 % (18) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | 5/9 | 2016: 43 % (7), 2017: 42 % (19), 2018: 82 % (17), 2019: 48 % (25), 2020: 54 % (28), 2021: 52 % (31), 2022: 65 % (20), 2023: 64 % (22), 2024: 61 % (18) |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | 7/9 | 2016: 63 % (19), 2017: 44 % (18), 2018: 60 % (15), 2019: 59 % (17), 2020: 75 % (16), 2021: 66 % (32), 2022: 60 % (35), 2023: 53 % (15), 2024: 67 % (27) |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | 7/9 | 2016: 74 % (19), 2017: 50 % (18), 2018: 67 % (15), 2019: 59 % (17), 2020: 62 % (16), 2021: 53 % (32), 2022: 69 % (35), 2023: 53 % (15), 2024: 63 % (27) |
| Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | 8/9 | 2016: 89 % (9), 2017: 73 % (33), 2018: 67 % (21), 2019: 38 % (21), 2020: 71 % (24), 2021: 56 % (34), 2022: 60 % (30), 2023: 76 % (21), 2024: 64 % (22) |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), y mantener 2 sesión(es) | 8/9 | 2016: 58 % (31), 2017: 48 % (33), 2018: 58 % (33), 2019: 68 % (34), 2020: 55 % (40), 2021: 53 % (45), 2022: 68 % (44), 2023: 57 % (44), 2024: 59 % (44) |
| Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | 8/9 | 2016: 67 % (9), 2017: 58 % (33), 2018: 57 % (21), 2019: 48 % (21), 2020: 79 % (24), 2021: 62 % (34), 2022: 57 % (30), 2023: 76 % (21), 2024: 54 % (22) |
| Ir contra el movimiento de 5 sesiones de DIA 2 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, y mantener 1 sesión(es) | 8/9 | 2016: 50 % (6), 2017: 50 % (2), 2018: 75 % (8), 2019: 100 % (2), 2020: 62 % (8), 2021: 62 % (8), 2022: 67 % (3), 2023: 40 % (5), 2024: 75 % (4) |

## Qué familias le están dando más (pasan el diseño / probadas)

- activo:MCD: 16/90
- activo:SBUX: 12/84
- activo:XLB: 12/95
- activo:XLP: 8/66
- activo:DIS: 10/82
- activo:CVX: 5/51
- evento:petroleo_salta: 6/60
- evento:subasta_larga: 35/369
- activo:XLY: 5/62
- activo:AAPL: 3/48
- activo:MSFT: 5/77
- activo:ORCL: 1/27

## Seguimiento en sombra (hacia adelante, sin órdenes)

Cada señal se anota de madrugada, antes de su entrada, con la regla congelada; se califica cuando cierra la sesión de salida. Hacen falta muchas señales antes de sacar conclusiones.

| nivel | anotadas | calificadas | aciertos | no aplica | anuladas | neto medio |
|---|---:|---:|---:|---:|---:|---:|
| candidata | 0 | 0 | — | 0 | 0 | — |
| prometedora | 1 | 0 | — | 0 | 0 | — |
| pasó el diseño | 14 | 0 | — | 0 | 0 | — |
| pista | 17 | 0 | — | 0 | 0 | — |

Próximas señales (sin las pistas):

- 2026-12-29 → 2027-01-06 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es)
- 2026-12-29 → 2027-01-06 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), y mantener 5 sesión(es)
- 2026-12-30 → 2027-01-07 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es)
- 2026-12-30 → 2027-01-07 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), y mantener 5 sesión(es)
- 2026-12-30 → 2027-01-04 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es)
- 2026-12-30 → 2027-01-07 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 5 sesión(es)
- 2026-12-31 → 2027-01-04 · pasó el diseño: Comprar AAPL contra TLT 1 sesión(es) después del evento (último día hábil del mes), y mantener 1 sesión(es)
- 2026-12-31 → 2027-01-04 · pasó el diseño: Comprar AAPL contra TLT 1 sesión(es) después del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es)
- 2026-12-31 → 2027-01-04 · pasó el diseño: Comprar AAPL contra TLT 1 sesión(es) después del evento (último día hábil del mes), solo si su volatilidad de 20 sesiones está bajo su mediana histórica, y mantener 1 sesión(es)
- 2026-12-31 → 2027-01-08 · pasó el diseño: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es)

Además, 17 señal(es) de pistas abiertas esperando su salida.

## El libro de PROBABLE (dinero ficticio, decide ella)

Valor: **US$10,000.00** de US$10,000 · máximo US$10,000.00 · órdenes cerradas 0 (acierto —) · tamaño por orden 10 % · energía 50 (200 experimentos por noche) · activo

| idea | estado | desde | motivo |
|---|---|---|---|
| Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | promovida | 2026-12-23 | prometedora en 2022–24 y gana en 9 de 9 años |
| Comprar SPY contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | promovida | 2026-12-23 | prometedora en 2022–24 y gana en 9 de 9 años |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | promovida | 2026-12-24 | prometedora en 2022–24 y gana en 8 de 9 años |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | promovida | 2026-12-24 | prometedora en 2022–24 y gana en 7 de 9 años |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | promovida | 2026-12-25 | prometedora en 2022–24 y gana en 6 de 9 años |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | promovida | 2026-12-25 | prometedora en 2022–24 y gana en 7 de 9 años |
| Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | promovida | 2026-12-25 | prometedora en 2022–24 y gana en 8 de 9 años |
| Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | retirada | 2026-12-25 | mi historia miraba el cierre al que entraba; con la regla corregida ya no pasa |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | retirada | 2026-12-25 | en 1994–2015 la misma regla no funcionó |
| Comprar SCCO contra SPY el mismo día del evento (informe de empleo (8:30 NY)), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 1 sesión(es) | retirada | 2026-12-25 | en 1994–2015 la misma regla no funcionó |
| Comprar SPY contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | retirada | 2026-12-25 | mi historia miraba el cierre al que entraba; con la regla corregida ya no pasa |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | retirada | 2026-12-25 | en 1994–2015 la misma regla no funcionó |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 3 sesión(es) | retirada | 2026-12-25 | en 1994–2015 la misma regla no funcionó |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | retirada | 2026-12-25 | mi historia miraba el cierre al que entraba; con la regla corregida ya no pasa |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), y mantener 3 sesión(es) | retirada | 2026-12-25 | mi historia miraba el cierre al que entraba; con la regla corregida ya no pasa |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), y mantener 2 sesión(es) | promovida | 2026-12-25 | prometedora en 2022–24 y gana en 8 de 9 años |
| Comprar IWM contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | retirada | 2026-12-27 | mi historia miraba el cierre al que entraba; con la regla corregida ya no aguanta 2022–24 |
| Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | retirada | 2026-12-27 | sin los días del empleo y de la Fed deja de ganar: era un eco, no una señal propia |
| Ir contra el movimiento de 5 sesiones de DIA 2 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, y mantener 1 sesión(es) | promovida | 2026-12-28 | prometedora en 2022–24 y gana en 8 de 9 años |

Compromisos abiertos:

- Me comprometo: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), y mantener 3 sesión(es). Entro al cierre del 2026-12-31 con US$1,000 ficticios y salgo al cierre del 2027-01-06. Lo hago porque prometedora en 2022–24 y gana en 9 de 9 años.

Diario (lo último, en sus palabras):

- 2026-12-29: Hoy no entro a nada: tengo 9 idea(s) promovida(s), pero ninguna da señal en los próximos días. Esperar también es decidir. Estudié lo nuevo: Memoria_compartida, Tablero, AVISO_ESTE_SI y 40 más. Repasé «Cómo probar sin engañarme». Hice 44 pruebas: 4 pasaron, 6 quedaron a medias, 31 no pasaron y 3 siguen abiertas. En mi última tanda probé 200 ideas y 1 pasó el primer filtro. La mejor: Comprar las empresas grandes con mejor año contra su grupo entero 2 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si SPY está bajo su media de 50 sesiones, y mantener 3 sesión(es) (en mis 22 años de memoria larga: se cae). Lo próximo que sigo entra el 2026-12-29: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es). Voy en US$10,000.00 de US$10,000 (acierto sin órdenes cerradas; 1 compromiso(s) abiertos; arriesgo 10 % por orden; energía 50, mañana exploro 200 ideas).
- 2026-12-28: Promuevo una idea mía: Ir contra el movimiento de 5 sesiones de DIA 2 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, y mantener 1 sesión(es) (prometedora en 2022–24 y gana en 8 de 9 años). Estudié lo nuevo: Hablar_con_PROBABLE, Memoria_compartida, Tablero y 20 más. Repasé «Datos, ejecución y fallas de la máquina». Hice 19 pruebas: 4 quedaron a medias y 15 no pasaron. De aquí no saco una señal para operar. En mi última tanda probé 200 ideas y 1 pasó el primer filtro. La mejor: Ir contra el movimiento de 5 sesiones de DIA 2 cierre(s) después de que el petróleo (USO) sube más de 2 veces lo normal en un día, y mantener 1 sesión(es) (en mis 22 años de memoria larga: sin sustituto). Lo próximo que sigo entra el 2026-12-29: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es). Voy en US$10,000.00 de US$10,000 (acierto sin órdenes cerradas; 1 compromiso(s) abiertos; arriesgo 10 % por orden; energía 50, mañana exploro 200 ideas).
- 2026-12-28: Hoy no entro a nada: tengo 8 idea(s) promovida(s), pero ninguna da señal en los próximos días. Esperar también es decidir. Estudié lo nuevo: Aprender_de_redes, Aprender_de_traders, Hablar_con_PROBABLE y 32 más. Repasé «Datos, ejecución y fallas de la máquina». Hice 17 pruebas: 4 quedaron a medias y 13 no pasaron. De aquí no saco una señal para operar. En mi última tanda probé 20 ideas y ninguna pasó el primer filtro. La que más cerca estuvo: Comprar TLT contra SPY 3 sesión(es) antes del evento (primer día hábil del mes), y mantener 1 sesión(es); la dejé porque podría ser azar (p 0.017). Lo próximo que sigo entra el 2026-12-29: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es). Voy en US$10,000.00 de US$10,000 (acierto sin órdenes cerradas; 1 compromiso(s) abiertos; arriesgo 10 % por orden; energía 50, mañana exploro 200 ideas).
- 2026-12-27: Hoy no entro a nada: tengo 8 idea(s) promovida(s), pero ninguna da señal en los próximos días. Esperar también es decidir. Estudié lo nuevo: Hablar_con_PROBABLE, Memoria_compartida, Tablero y 4 más. Repasé «Cripto». Hice 5 pruebas: 5 no pasaron. De aquí no saco una señal para operar. En mi última tanda probé 20 ideas y ninguna pasó el primer filtro. La que más cerca estuvo: Comprar XLV contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si su volatilidad de 20 sesiones está bajo su mediana histórica, y mantener 1 sesión(es); la dejé porque podría ser azar (p 0.029). Lo próximo que sigo entra el 2026-12-29: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es). Voy en US$10,000.00 de US$10,000 (acierto sin órdenes cerradas; 1 compromiso(s) abiertos; arriesgo 10 % por orden; energía 50, mañana exploro 200 ideas).
- 2026-12-27: Me falta algo: no me despertaron 1 noche(s) después del 2026-12-25; sigo desde donde quedé. Cambio de opinión y retiro: Comprar MCD contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es). sin los días del empleo y de la Fed deja de ganar: era un eco, no una señal propia. Cambio de opinión y retiro: Comprar IWM contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es). mi historia miraba el cierre al que entraba; con la regla corregida ya no aguanta 2022–24. Estudié lo nuevo: Hablar_con_PROBABLE, Memoria_compartida, Respuesta_Claude_06 y 41 más. Repasé «Cripto». Hice 5 pruebas: 5 no pasaron. De aquí no saco una señal para operar. En mi última tanda probé 200 ideas y 2 pasaron el primer filtro. La mejor: Comprar XLV contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) (en mis 22 años de memoria larga: no alcanza). Lo próximo que sigo entra el 2026-12-29: Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es). Voy en US$10,000.00 de US$10,000 (acierto sin órdenes cerradas; 1 compromiso(s) abiertos; arriesgo 10 % por orden; energía 50, mañana exploro 200 ideas).
