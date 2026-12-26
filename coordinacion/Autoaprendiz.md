# Autoaprendiz: el modelo propio que siempre da dirección y aprende de sus errores

Generado por `herramientas/autoaprendiz_vivo.py` (protocolos `investigacion/LAB54.md` y `LAB55.md`). En cada decisión (10:15, 10:45, …, 13:45 de Nueva York) dice si cree que el activo **sube o baja** en las 2 horas siguientes. Cuando la ventana vence, compara lo que dijo con lo que pasó y corrige sus pesos. Son apuestas de aprendizaje: **no operan la cuenta paper** (simulación).

## autoaprendiz-v1

- Ojo: en 2016–2024 (LAB-54) esta versión acertó menos que una moneda (AUC 0,48): perseguía el ruido. Sigue en vivo tal como se pre-registró; su espejo («contrario») se mide aparte en la liga.
- Arrancó con pesos aprendidos en 2016–2024 (lab54_autoaprendiz.json). Ventanas de las que ya aprendió en total: 271,721 (1,106 en vivo).
- Actualizado: 2026-12-25 22:02 NY (22:02 Lima).

### Lo último que dijo (decisión de las 13:45 NY del 2026-12-24)

| Activo | Dice | P(sube) |
|---|---|---|
| AAPL | sube | 62.7 % |
| DIA | baja | 45.3 % |
| FCX | sube | 72.0 % |
| GLD | baja | 27.7 % |
| IWM | sube | 76.7 % |
| MSFT | sube | 54.8 % |
| NVDA | sube | 55.1 % |
| QQQ | sube | 66.0 % |
| SPY | sube | 70.5 % |
| TLT | sube | 59.2 % |
| XLE | baja | 31.5 % |
| XLF | sube | 54.3 % |
| XLK | sube | 78.8 % |
| XLV | baja | 43.8 % |

### Cómo va (votos guardados a tiempo desde 2026-12-17)

- 735 votos en 6 sesiones: acertó 54.0 %; frente a «siempre sube» -9.1 pb por voto; neto de costos -0.2 pb.
- Brier 0.2735 (moneda 0,25).

### Dónde se equivoca (por tipo de situación)

Con pocas sesiones, estas diferencias pueden ser azar; sirven para ver patrones, no para cambiar reglas.

**Activo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| AAPL | 48 | 65 % | -3.5 |
| CPER | 38 | 50 % | -16.6 |
| DIA | 46 | 59 % | -5.0 |
| FCX | 45 | 62 % | -7.8 |
| GLD | 48 | 54 % | -11.5 |
| IWM | 48 | 50 % | -4.5 |
| MSFT | 48 | 54 % | +1.6 |
| NVDA | 48 | 40 % | -41.1 |
| QQQ | 48 | 50 % | -14.0 |
| SCCO | 43 | 74 % | +2.7 |
| SPY | 48 | 52 % | -8.7 |
| TLT | 46 | 61 % | +1.0 |
| XLE | 45 | 44 % | -7.1 |
| XLF | 47 | 51 % | -7.4 |
| XLK | 45 | 47 % | -21.8 |
| XLV | 44 | 52 % | -1.8 |

**Hora de la decisión (NY)**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 10:15 | 96 | 46 % | -15.6 |
| 10:45 | 95 | 47 % | -15.0 |
| 11:15 | 95 | 45 % | -14.9 |
| 11:45 | 93 | 58 % | -7.6 |
| 12:15 | 92 | 57 % | -10.8 |
| 12:45 | 89 | 56 % | -7.4 |
| 13:15 | 88 | 59 % | -6.1 |
| 13:45 | 87 | 66 % | +6.2 |

**Volumen de la vela**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| alto | 109 | 54 % | -10.8 |
| bajo | 347 | 54 % | -7.2 |
| normal | 279 | 54 % | -10.8 |

**La vela iba a favor del voto**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| no | 391 | 49 % | -12.9 |
| sí | 344 | 60 % | -4.8 |

**Día**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| movido | 265 | 51 % | -13.9 |
| tranquilo | 470 | 56 % | -6.4 |

**Noticias**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| con noticias | 101 | 40 % | -13.4 |
| sin noticias | 634 | 56 % | -8.4 |

**Confianza**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 52–55 % | 94 | 53 % | -18.6 |
| <52 % | 55 | 45 % | -7.5 |
| ≥55 % | 586 | 55 % | -7.7 |

**Dijo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| baja | 225 | 34 % | -29.7 |
| sube | 510 | 63 % | +0.0 |

### Lo que cree hoy (los 8 rasgos que más pesan)

Positivo: cuando ese rasgo sube, cree más en «sube». Negativo: cree más en «baja».

- lo que va del día: -0.433
- día de la Fed antes del anuncio: -0.423
- vela de la última hora: -0.351
- cuántos activos suben hoy: -0.297
- lo que se movió la última vela: +0.278
- puntaje de noticias leídas: +0.228
- hora de la vela 10: +0.223
- hora de la vela 6: -0.220

### Lo que más cambió por sus errores en vivo

- hora de la vela 14: +0.3773
- mecha de arriba (rechazo arriba): -0.3563
- vela de la última hora: -0.2285
- puntaje de noticias leídas: +0.2280
- hora de la vela 6: -0.2096
- lo que se movió la última hora: -0.1990


**Diagnóstico de autoaprendiz-v1:** 735 apuestas, acierta 54.0 % (cuando dice sube 63 %, cuando dice baja 34 %), neto -0.2 pb.
Por qué pierde:
- costos: Gana +4.0 pb antes de costos pero el costo es 4.1 pb.
- muestra_pequena: 735 apuestas en 6 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: activo NVDA: 40 % en 48; activo XLE: 44 % en 45.

## chartista-v1: figuras del manual (LAB-56)

Vota solo cuando aparece una figura: hombro-cabeza-hombro, doble techo o suelo, ruptura, bandera, triángulo, Fibonacci, soporte o resistencia, RSI, Bollinger, Gann o línea de tendencia. Cada una apuesta la dirección que dice el manual.

### Lo que ve ahora (decisión de las 13:45 NY)

| Activo | Dice | Figura |
|---|---|---|
| AAPL | sube | doble techo / doble suelo |
| DIA | sube | rebote en soporte fuerte |
| FCX | sube | rebote en soporte fuerte |
| GLD | sube | doble techo / doble suelo |
| IWM | baja | doble techo / doble suelo |
| MSFT | baja | rechazo en resistencia fuerte |
| NVDA | baja | doble techo / doble suelo |
| QQQ | baja | doble techo / doble suelo |
| SPY | sube | rebote en soporte fuerte |
| TLT | baja | doble techo / doble suelo |
| XLE | baja | rechazo en resistencia fuerte |
| XLK | sube | RSI extremo (revierte) |

- 579 votos: acertó 48.7 %; frente a «siempre sube» -10.9 pb.

| Figura | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| Bollinger fuera de banda (revierte) | 10 | 60 % | -63.4 |
| RSI extremo (revierte) | 123 | 46 % | -9.2 |
| bandera (sigue el impulso) | 25 | 72 % | +5.6 |
| cruce de nivel de Gann (sigue) | 7 | 43 % | -2.7 |
| doble techo / doble suelo | 135 | 45 % | -12.9 |
| hombro-cabeza-hombro | 27 | 59 % | +11.8 |
| rebote en línea de tendencia | 21 | 38 % | -34.6 |
| rebote en soporte fuerte | 80 | 72 % | +0.0 |
| rechazo en resistencia fuerte | 63 | 37 % | -25.3 |
| ruptura de 3 sesiones (sigue) | 35 | 37 % | +0.0 |
| zona dorada de Fibonacci (rebota) | 53 | 38 % | -17.1 |


**Diagnóstico de chartista-v1:** 579 apuestas, acierta 48.7 % (cuando dice sube 59 %, cuando dice baja 37 %), neto -6.3 pb.
Por qué pierde:
- ruido: Acierta 48.7 %: como una moneda.
- muestra_pequena: 579 apuestas en 6 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 2: 42 % en 74; franja 8: 43 % en 63; activo TLT: 31 % en 39; activo AAPL: 39 % en 38.


## explorador-v2 (LAB-58: aprende del diagnóstico y de la memoria de errores)

Punto de partida: lo aprendido en 2016–2024 (lab58_explorador.json). Lleva 130 ideas vivas (105 mezclas creadas en total) y aprendió de 271721 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| sigue mecha_sup | 53.1 % | 887 |
| sigue sop_fuerza | 53.1 % | 932 |
| sigue res_fuerza | 53.1 % | 889 |
| sigue amplitud | 53.0 % | 956 |
| sigue res | 52.9 % | 1000 |
| sigue sop | 52.9 % | 1000 |
| sigue ajuste | 52.9 % | 1000 |
| siempre sube | 52.9 % | 1000 |
| sigue mecha_inf | 52.9 % | 897 |
| sigue spy_ap | 52.0 % | 999 |


**Diagnóstico de sus votos en vivo:** 607 apuestas, acierta 52.9 % (cuando dice sube 59 %, cuando dice baja 38 %), neto -1.5 pb.
Por qué pierde:
- costos: Gana +2.6 pb antes de costos pero el costo es 4.1 pb.
- muestra_pequena: 607 apuestas en 5 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 2: 44 % en 80; activo CPER: 43 % en 30.

Votos en vivo: 607; acertó 52.9 %; frente a «siempre sube» -7.3 pb; neto -1.5 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue amplitud | 60 | 62 % |
| sigue dvwap | 42 | 57 % |
| sigue gap | 34 | 53 % |
| sigue res | 32 | 50 % |
| sigue sop_fuerza | 29 | 52 % |
| siempre sube | 25 | 52 % |
| sigue spy_ap | 21 | 52 % |
| sigue ajuste | 20 | 80 % |
| sigue doble | 20 | 45 % |
| contra gap | 18 | 44 % |
| sigue mecha_sup | 18 | 67 % |
| sigue pos | 16 | 44 % |
| sigue r1s1 | 16 | 38 % |
| sigue sop | 16 | 56 % |
| sigue res_fuerza | 15 | 60 % |


## explorador-v1 (LAB-57: arriesga con ideas nuevas y aprende de todas)

Punto de partida: lo aprendido en 2016–2024 (lab57_explorador.json). Lleva 130 ideas vivas (89 mezclas creadas en total) y aprendió de 271721 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| sigue bandera | 67.4 % | 37 |
| sigue cuerpo + sigue triangulo | 61.1 % | 87 |
| contra pendiente + sigue doble | 60.0 % | 37 |
| contra fib_dorada | 59.8 % | 82 |
| contra vrel + sigue bandera | 59.7 % | 22 |
| sigue triangulo | 59.4 % | 149 |
| sigue amplitud | 57.7 % | 956 |
| sigue spy_ap | 57.5 % | 999 |
| sigue sop + sigue gann_cruce | 57.4 % | 50 |
| sigue res_fuerza | 57.2 % | 889 |


**Diagnóstico de sus votos en vivo:** 543 apuestas, acierta 51.2 % (cuando dice sube 57 %, cuando dice baja 38 %), neto -2.7 pb.
Por qué pierde:
- costos: Gana +1.4 pb antes de costos pero el costo es 4.1 pb.
- confianza_invertida: Seguro acierta 48 %; dudando 55 %.
- muestra_pequena: 543 apuestas en 5 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 2: 38 % en 64; franja 6: 38 % en 63; activo TLT: 38 % en 34; activo MSFT: 42 % en 36.

Votos en vivo: 543; acertó 51.2 %; frente a «siempre sube» -4.2 pb; neto -2.7 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue amplitud | 93 | 58 % |
| sigue spy_ap | 56 | 46 % |
| sigue dvwap | 34 | 50 % |
| sigue pos | 26 | 46 % |
| contra fib_dorada | 25 | 64 % |
| sigue mecha_sup | 24 | 62 % |
| sigue sop_fuerza | 21 | 57 % |
| sigue res | 20 | 60 % |
| contra rel_spy | 17 | 59 % |
| sigue sop | 17 | 65 % |
| sigue ajuste | 16 | 75 % |
| sigue res_fuerza | 14 | 50 % |
| siempre sube | 13 | 62 % |
| sigue cuerpo + sigue triangulo | 10 | 60 % |
| sigue mecha_inf | 10 | 70 % |
