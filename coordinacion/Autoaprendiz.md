# Autoaprendiz: el modelo propio que siempre da dirección y aprende de sus errores

Generado por `herramientas/autoaprendiz_vivo.py` (protocolos `investigacion/LAB54.md` y `LAB55.md`). En cada decisión (10:15, 10:45, …, 13:45 de Nueva York) dice si cree que el activo **sube o baja** en las 2 horas siguientes. Cuando la ventana vence, compara lo que dijo con lo que pasó y corrige sus pesos. Son apuestas de aprendizaje: **no operan la cuenta paper** (simulación).

## autoaprendiz-v1

- Ojo: en 2016–2024 (LAB-54) esta versión acertó menos que una moneda (AUC 0,48): perseguía el ruido. Sigue en vivo tal como se pre-registró; su espejo («contrario») se mide aparte en la liga.
- Arrancó con pesos aprendidos en 2016–2024 (lab54_autoaprendiz.json). Ventanas de las que ya aprendió en total: 271,250 (635 en vivo).
- Actualizado: 2026-12-18 21:14 NY (21:14 Lima).

### Lo último que dijo (decisión de las 13:45 NY del 2026-12-18)

| Activo | Dice | P(sube) |
|---|---|---|
| AAPL | baja | 43.1 % |
| CPER | sube | 54.5 % |
| DIA | sube | 61.3 % |
| FCX | baja | 45.8 % |
| GLD | sube | 59.2 % |
| IWM | sube | 57.1 % |
| MSFT | sube | 56.5 % |
| NVDA | sube | 71.5 % |
| QQQ | sube | 56.5 % |
| SCCO | baja | 34.3 % |
| SPY | sube | 63.7 % |
| TLT | sube | 54.4 % |
| XLE | sube | 54.6 % |
| XLF | sube | 63.0 % |
| XLK | sube | 56.1 % |
| XLV | sube | 60.5 % |

### Cómo va (votos guardados a tiempo desde 2026-12-17)

- 256 votos en 2 sesiones: acertó 56.6 %; frente a «siempre sube» -19.3 pb por voto; neto de costos +4.1 pb.
- Brier 0.2751 (moneda 0,25).

### Dónde se equivoca (por tipo de situación)

Con pocas sesiones, estas diferencias pueden ser azar; sirven para ver patrones, no para cambiar reglas.

**Activo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| AAPL | 16 | 50 % | -1.3 |
| CPER | 16 | 69 % | -12.9 |
| DIA | 16 | 50 % | -16.7 |
| FCX | 16 | 69 % | -8.5 |
| GLD | 16 | 56 % | -33.0 |
| IWM | 16 | 44 % | -13.0 |
| MSFT | 16 | 56 % | -12.6 |
| NVDA | 16 | 62 % | -107.8 |
| QQQ | 16 | 69 % | -24.1 |
| SCCO | 16 | 88 % | -1.4 |
| SPY | 16 | 50 % | -19.0 |
| TLT | 16 | 56 % | +3.4 |
| XLE | 16 | 50 % | -7.4 |
| XLF | 16 | 38 % | -16.4 |
| XLK | 16 | 69 % | -31.5 |
| XLV | 16 | 31 % | -6.9 |

**Hora de la decisión (NY)**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 10:15 | 32 | 62 % | -51.5 |
| 10:45 | 32 | 53 % | -52.1 |
| 11:15 | 32 | 31 % | -42.5 |
| 11:45 | 32 | 38 % | -10.9 |
| 12:15 | 32 | 53 % | +0.7 |
| 12:45 | 32 | 62 % | +0.0 |
| 13:15 | 32 | 72 % | -1.8 |
| 13:45 | 32 | 81 % | +3.6 |

**Volumen de la vela**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| alto | 71 | 59 % | -11.1 |
| bajo | 49 | 61 % | -15.6 |
| normal | 136 | 54 % | -24.9 |

**La vela iba a favor del voto**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| no | 131 | 50 % | -28.8 |
| sí | 125 | 63 % | -9.4 |

**Día**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| movido | 161 | 50 % | -25.6 |
| tranquilo | 95 | 67 % | -8.7 |

**Noticias**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| con noticias | 37 | 57 % | -37.9 |
| sin noticias | 219 | 57 % | -16.2 |

**Confianza**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 52–55 % | 25 | 60 % | -38.3 |
| <52 % | 5 | 40 % | -23.9 |
| ≥55 % | 226 | 57 % | -17.1 |

**Dijo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| baja | 58 | 12 % | -85.3 |
| sube | 198 | 70 % | +0.0 |

### Lo que cree hoy (los 8 rasgos que más pesan)

Positivo: cuando ese rasgo sube, cree más en «sube». Negativo: cree más en «baja».

- lo que va del día: -0.452
- día de la Fed antes del anuncio: -0.421
- vela de la última hora: -0.320
- lo que va del día del mercado (SPY): +0.278
- lo que se movió la última vela: +0.272
- dónde está dentro del rango del día: +0.264
- hora de la vela 6: -0.222
- fuerza frente al mercado: -0.217

### Lo que más cambió por sus errores en vivo

- mecha de arriba (rechazo arriba): -0.3232
- hora de la vela 14: +0.2420
- el salto de la apertura: +0.2369
- hora de la vela 6: -0.2114
- vela de la última hora: -0.1981
- hora de la vela 16: +0.1818


**Diagnóstico de autoaprendiz-v1:** 256 apuestas, acierta 56.6 % (cuando dice sube 70 %, cuando dice baja 12 %), neto +4.1 pb.
Por qué pierde:
- muestra_pequena: 256 apuestas en 2 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 6: 31 % en 32; franja 8: 38 % en 32; activo XLV: 31 % en 16; activo XLF: 38 % en 16.

## chartista-v1: figuras del manual (LAB-56)

Vota solo cuando aparece una figura: hombro-cabeza-hombro, doble techo o suelo, ruptura, bandera, triángulo, Fibonacci, soporte o resistencia, RSI, Bollinger, Gann o línea de tendencia. Cada una apuesta la dirección que dice el manual.

### Lo que ve ahora (decisión de las 13:45 NY)

| Activo | Dice | Figura |
|---|---|---|
| AAPL | sube | bandera (sigue el impulso) |
| CPER | baja | rechazo en resistencia fuerte |
| FCX | sube | ruptura de 3 sesiones (sigue) |
| GLD | baja | RSI extremo (revierte) |
| MSFT | baja | zona dorada de Fibonacci (rebota) |
| NVDA | baja | RSI extremo (revierte) |
| QQQ | baja | RSI extremo (revierte) |
| SCCO | sube | ruptura de 3 sesiones (sigue) |
| SPY | baja | RSI extremo (revierte) |
| XLE | sube | bandera (sigue el impulso) |
| XLF | sube | doble techo / doble suelo |
| XLK | baja | zona dorada de Fibonacci (rebota) |

- 171 votos: acertó 46.2 %; frente a «siempre sube» -30.6 pb.

| Figura | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| Bollinger fuera de banda (revierte) | 3 | 0 % | -222.8 |
| RSI extremo (revierte) | 42 | 33 % | -43.0 |
| bandera (sigue el impulso) | 20 | 75 % | +1.6 |
| cruce de nivel de Gann (sigue) | 1 | 100 % | +0.0 |
| doble techo / doble suelo | 52 | 52 % | -32.7 |
| hombro-cabeza-hombro | 9 | 56 % | +0.0 |
| rebote en línea de tendencia | 1 | 0 % | +0.0 |
| rebote en soporte fuerte | 5 | 40 % | +0.0 |
| rechazo en resistencia fuerte | 10 | 30 % | -70.3 |
| ruptura de 3 sesiones (sigue) | 21 | 48 % | +0.0 |
| zona dorada de Fibonacci (rebota) | 7 | 29 % | -54.5 |


**Diagnóstico de chartista-v1:** 171 apuestas, acierta 46.2 % (cuando dice sube 61 %, cuando dice baja 24 %), neto -13.2 pb.
Por qué pierde:
- muestra_pequena: 171 apuestas en 2 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 6: 23 % en 13; franja 2: 36 % en 14; activo AAPL: 8 % en 12; activo MSFT: 30 % en 10.


## explorador-v2 (LAB-58: aprende del diagnóstico y de la memoria de errores)

Punto de partida: lo aprendido en 2016–2024 (lab58_explorador.json). Lleva 130 ideas vivas (105 mezclas creadas en total) y aprendió de 271250 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| sigue dvwap | 54.6 % | 1000 |
| sigue amplitud | 53.8 % | 966 |
| sigue pos | 53.6 % | 999 |
| sigue spy_ap | 53.2 % | 999 |
| contra rel_spy | 52.6 % | 933 |
| sigue mecha_sup | 52.3 % | 897 |
| sigue r1s1 | 52.1 % | 513 |
| sigue bandera | 52.0 % | 55 |
| sigue sop_fuerza | 52.0 % | 900 |
| sigue mecha_inf | 51.8 % | 896 |


**Diagnóstico de sus votos en vivo:** 128 apuestas, acierta 57.8 % (cuando dice sube 66 %, cuando dice baja 27 %), neto +7.4 pb.
Por qué pierde:
- muestra_pequena: 128 apuestas en 1 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 10: 31 % en 16; franja 8: 38 % en 16.

Votos en vivo: 128; acertó 57.8 %; frente a «siempre sube» -15.8 pb; neto +7.4 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue gap | 28 | 54 % |
| sigue amplitud | 15 | 80 % |
| sigue dvwap | 14 | 71 % |
| sigue doble | 12 | 33 % |
| sigue r1s1 | 12 | 33 % |
| sigue pos | 7 | 43 % |
| sigue r4 | 5 | 80 % |
| sigue bandera | 4 | 50 % |
| contra noticias | 3 | 33 % |
| siempre sube | 3 | 67 % |
| sigue mecha_inf | 3 | 100 % |
| sigue res | 3 | 33 % |
| sigue ajuste | 2 | 100 % |
| sigue bollinger | 2 | 100 % |
| sigue cuerpo4 | 2 | 50 % |


## explorador-v1 (LAB-57: arriesga con ideas nuevas y aprende de todas)

Punto de partida: lo aprendido en 2016–2024 (lab57_explorador.json). Lleva 130 ideas vivas (89 mezclas creadas en total) y aprendió de 271250 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| sigue bandera | 67.0 % | 55 |
| sigue sop + sigue gann_cruce | 62.3 % | 57 |
| sigue sop_fuerza + sigue gann_cruce | 61.1 % | 53 |
| contra vrel + sigue bandera | 61.0 % | 31 |
| sigue mecha_sup + sigue ruptura | 60.7 % | 61 |
| sigue ruptura | 59.2 % | 100 |
| sigue cuerpo4 + sigue noticias | 58.4 % | 43 |
| contra fib_dorada | 58.2 % | 71 |
| sigue dvwap | 58.1 % | 1000 |
| sigue spy_ap | 57.8 % | 999 |


**Diagnóstico de sus votos en vivo:** 64 apuestas, acierta 51.6 % (cuando dice sube 57 %, cuando dice baja 12 %), neto -3.1 pb.
Por qué pierde:
- costos: Gana +1.0 pb antes de costos pero el costo es 4.1 pb.
- confianza_invertida: Seguro acierta 38 %; dudando 67 %.
- muestra_pequena: 64 apuestas en 1 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 10: 31 % en 16; franja 12: 31 % en 16.

Votos en vivo: 64; acertó 51.6 %; frente a «siempre sube» -7.1 pb; neto -3.1 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue dvwap | 9 | 56 % |
| sigue pos | 8 | 62 % |
| sigue spy_ap | 6 | 67 % |
| sigue bandera | 4 | 50 % |
| sigue doble | 4 | 25 % |
| sigue r1s1 | 4 | 75 % |
| sigue mecha_inf | 3 | 67 % |
| sigue mecha_sup + sigue ruptura | 3 | 0 % |
| sigue ruptura | 3 | 33 % |
| contra rel_spy | 2 | 100 % |
| siempre sube | 2 | 50 % |
| sigue amplitud | 2 | 50 % |
| sigue gann_cruce | 2 | 0 % |
| sigue sop_fuerza + sigue gann_cruce | 2 | 0 % |
| contra fib_dorada | 1 | 0 % |
