# Autoaprendiz: el modelo propio que siempre da dirección y aprende de sus errores

Generado por `herramientas/autoaprendiz_vivo.py` (protocolos `investigacion/LAB54.md` y `LAB55.md`). En cada decisión (10:15, 10:45, …, 13:45 de Nueva York) dice si cree que el activo **sube o baja** en las 2 horas siguientes. Cuando la ventana vence, compara lo que dijo con lo que pasó y corrige sus pesos. Son apuestas de aprendizaje: **no operan la cuenta paper** (simulación).

## autoaprendiz-v1

- Ojo: en 2016–2024 (LAB-54) esta versión acertó menos que una moneda (AUC 0,48): perseguía el ruido. Sigue en vivo tal como se pre-registró; su espejo («contrario») se mide aparte en la liga.
- Arrancó con pesos aprendidos en 2016–2024 (lab54_autoaprendiz.json). Ventanas de las que ya aprendió en total: 272,231 (1,616 en vivo).
- Actualizado: 2027-01-01 22:31 NY (22:31 Lima).

### Lo último que dijo (decisión de las 13:45 NY del 2026-12-31)

| Activo | Dice | P(sube) |
|---|---|---|
| AAPL | baja | 43.3 % |
| CPER | sube | 75.7 % |
| DIA | baja | 45.4 % |
| FCX | sube | 75.1 % |
| GLD | sube | 52.2 % |
| IWM | baja | 41.8 % |
| MSFT | baja | 43.7 % |
| NVDA | baja | 31.1 % |
| QQQ | sube | 51.3 % |
| SCCO | sube | 53.7 % |
| SPY | sube | 53.5 % |
| TLT | sube | 70.4 % |
| XLE | baja | 45.2 % |
| XLF | baja | 42.5 % |
| XLK | baja | 40.5 % |
| XLV | baja | 45.7 % |

### Cómo va (votos guardados a tiempo desde 2026-12-17)

- 1247 votos en 10 sesiones: acertó 52.4 %; frente a «siempre sube» +0.7 pb por voto; neto de costos +0.0 pb.
- Brier 0.2788 (moneda 0,25).

### Dónde se equivoca (por tipo de situación)

Con pocas sesiones, estas diferencias pueden ser azar; sirven para ver patrones, no para cambiar reglas.

**Activo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| AAPL | 80 | 56 % | -0.2 |
| CPER | 70 | 49 % | -2.9 |
| DIA | 78 | 56 % | +3.1 |
| FCX | 77 | 58 % | -0.9 |
| GLD | 80 | 50 % | -3.6 |
| IWM | 80 | 51 % | +3.7 |
| MSFT | 80 | 44 % | +1.5 |
| NVDA | 80 | 49 % | -7.8 |
| QQQ | 80 | 51 % | +1.2 |
| SCCO | 75 | 67 % | +10.5 |
| SPY | 80 | 54 % | +2.7 |
| TLT | 78 | 54 % | +2.2 |
| XLE | 77 | 45 % | -1.7 |
| XLF | 79 | 52 % | +1.2 |
| XLK | 77 | 48 % | +0.4 |
| XLV | 76 | 55 % | +2.7 |

**Hora de la decisión (NY)**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 10:15 | 160 | 51 % | +13.7 |
| 10:45 | 159 | 51 % | +8.2 |
| 11:15 | 159 | 52 % | +2.1 |
| 11:45 | 157 | 57 % | -1.7 |
| 12:15 | 156 | 51 % | -2.6 |
| 12:45 | 153 | 52 % | -4.7 |
| 13:15 | 152 | 56 % | -7.3 |
| 13:45 | 151 | 49 % | -2.6 |

**Volumen de la vela**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| alto | 167 | 51 % | -3.6 |
| bajo | 645 | 52 % | +3.6 |
| normal | 435 | 54 % | -1.8 |

**La vela iba a favor del voto**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| no | 607 | 48 % | -6.6 |
| sí | 640 | 57 % | +7.7 |

**Día**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| movido | 451 | 52 % | +0.8 |
| tranquilo | 796 | 53 % | +0.7 |

**Noticias**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| con noticias | 150 | 42 % | -0.3 |
| sin noticias | 1097 | 54 % | +0.9 |

**Confianza**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| 52–55 % | 136 | 50 % | -9.8 |
| <52 % | 87 | 48 % | -0.9 |
| ≥55 % | 1024 | 53 % | +2.3 |

**Dijo**

| Situación | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| baja | 484 | 47 % | +1.9 |
| sube | 763 | 56 % | +0.0 |

### Lo que cree hoy (los 8 rasgos que más pesan)

Positivo: cuando ese rasgo sube, cree más en «sube». Negativo: cree más en «baja».

- lo que va del día: -0.464
- día de la Fed antes del anuncio: -0.389
- hora de la vela 16: +0.335
- vela de la última hora: -0.301
- hora de la vela 12: +0.291
- hora de la vela 6: -0.276
- hora de la vela 14: +0.245
- cuerpo de la última vela (verde +, roja −): -0.225

### Lo que más cambió por sus errores en vivo

- hora de la vela 16: +0.5180
- hora de la vela 14: +0.4325
- mecha de arriba (rechazo arriba): -0.3526
- tamaño de la vela frente a lo normal: +0.2664
- hora de la vela 6: -0.2654
- hora de la vela 12: +0.2414


**Diagnóstico de autoaprendiz-v1:** 1247 apuestas, acierta 52.4 % (cuando dice sube 56 %, cuando dice baja 47 %), neto +0.0 pb.
Por qué pierde:
- muestra_pequena: 1247 apuestas en 10 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: activo MSFT: 44 % en 80.

## chartista-v1: figuras del manual (LAB-56)

Vota solo cuando aparece una figura: hombro-cabeza-hombro, doble techo o suelo, ruptura, bandera, triángulo, Fibonacci, soporte o resistencia, RSI, Bollinger, Gann o línea de tendencia. Cada una apuesta la dirección que dice el manual.

### Lo que ve ahora (decisión de las 13:45 NY)

| Activo | Dice | Figura |
|---|---|---|
| AAPL | baja | rechazo en resistencia fuerte |
| CPER | sube | bandera (sigue el impulso) |
| DIA | sube | RSI extremo (revierte) |
| FCX | sube | bandera (sigue el impulso) |
| GLD | sube | bandera (sigue el impulso) |
| NVDA | sube | RSI extremo (revierte) |
| QQQ | sube | RSI extremo (revierte) |
| SCCO | sube | bandera (sigue el impulso) |
| SPY | sube | RSI extremo (revierte) |
| TLT | baja | bandera (sigue el impulso) |
| XLE | sube | rebote en soporte fuerte |
| XLF | baja | doble techo / doble suelo |
| XLK | sube | RSI extremo (revierte) |
| XLV | baja | hombro-cabeza-hombro |

- 1040 votos: acertó 49.4 %; frente a «siempre sube» -0.8 pb.

| Figura | Votos | Acierto | Frente a «siempre sube» (pb) |
|---|---|---|---|
| Bollinger fuera de banda (revierte) | 16 | 44 % | -39.7 |
| RSI extremo (revierte) | 203 | 43 % | -4.0 |
| bandera (sigue el impulso) | 37 | 62 % | +2.6 |
| cruce de nivel de Gann (sigue) | 7 | 43 % | -2.7 |
| doble techo / doble suelo | 211 | 46 % | -2.3 |
| hombro-cabeza-hombro | 65 | 52 % | +10.0 |
| rebote en línea de tendencia | 33 | 39 % | -30.6 |
| rebote en soporte fuerte | 184 | 55 % | +0.0 |
| rechazo en resistencia fuerte | 111 | 50 % | -2.3 |
| ruptura de 3 sesiones (sigue) | 91 | 60 % | +26.2 |
| zona dorada de Fibonacci (rebota) | 82 | 43 % | -9.0 |


**Diagnóstico de chartista-v1:** 1040 apuestas, acierta 49.4 % (cuando dice sube 50 %, cuando dice baja 48 %), neto -4.9 pb.
Por qué pierde:
- ruido: Acierta 49.4 %: como una moneda.
- muestra_pequena: 1040 apuestas en 10 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: franja 12: 42 % en 130; activo TLT: 37 % en 68; activo XLK: 41 % en 64.


## explorador-v2 (LAB-58: aprende del diagnóstico y de la memoria de errores)

Punto de partida: lo aprendido en 2016–2024 (lab58_explorador.json). Lleva 130 ideas vivas (105 mezclas creadas en total) y aprendió de 272231 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| sigue amplitud | 56.0 % | 943 |
| contra cuerpo_x_vol + sigue noticias | 55.8 % | 47 |
| sigue spy_ap | 55.0 % | 1000 |
| sigue dvwap | 52.2 % | 1000 |
| sigue pos | 51.6 % | 1000 |
| contra pendiente + sigue doble | 51.0 % | 32 |
| sigue cuerpo4 + sigue noticias | 50.6 % | 53 |
| sigue flujo | 49.9 % | 1000 |
| sigue cuerpo4 | 49.8 % | 988 |
| contra fib_ret | 49.7 % | 988 |


**Diagnóstico de sus votos en vivo:** 1119 apuestas, acierta 54.3 % (cuando dice sube 55 %, cuando dice baja 54 %), neto +0.9 pb.
Por qué pierde:
- muestra_pequena: 1119 apuestas en 9 sesiones: aún puede ser suerte o mala racha.

Votos en vivo: 1119; acertó 54.3 %; frente a «siempre sube» +4.5 pb; neto +0.9 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue amplitud | 127 | 73 % |
| sigue dvwap | 53 | 57 % |
| sigue spy_ap | 44 | 59 % |
| sigue sop_fuerza | 42 | 62 % |
| sigue res | 38 | 55 % |
| sigue ajuste | 37 | 68 % |
| siempre sube | 35 | 54 % |
| sigue gap | 34 | 53 % |
| sigue sop | 33 | 52 % |
| sigue mecha_sup | 27 | 59 % |
| sigue r1s1 | 27 | 26 % |
| contra gap | 25 | 36 % |
| sigue res_fuerza | 24 | 67 % |
| sigue ruptura | 23 | 43 % |
| sigue pos | 22 | 50 % |


## explorador-v1 (LAB-57: arriesga con ideas nuevas y aprende de todas)

Punto de partida: lo aprendido en 2016–2024 (lab57_explorador.json). Lleva 130 ideas vivas (89 mezclas creadas en total) y aprendió de 272231 ventanas. Cada decisión sortea qué idea usar (muestreo de Thompson): las poco probadas salen a menudo y las que aciertan, más. No toca la cuenta paper.

Ideas que mejor van (acierto esperado con olvido):

| Idea | Acierto | Datos |
|---|---|---|
| contra mecha_sup + sigue ruptura | 72.3 % | 64 |
| contra cuerpo_x_vol + sigue noticias | 63.3 % | 47 |
| sigue ruptura | 62.0 % | 112 |
| sigue amplitud | 60.9 % | 943 |
| sigue spy_ap | 60.6 % | 1000 |
| contra pendiente + sigue doble | 60.1 % | 32 |
| sigue bandera | 59.0 % | 34 |
| contra fib_dorada | 56.9 % | 76 |
| sigue dvwap | 56.4 % | 1000 |
| sigue pos | 56.1 % | 1000 |


**Diagnóstico de sus votos en vivo:** 1055 apuestas, acierta 53.6 % (cuando dice sube 54 %, cuando dice baja 53 %), neto -0.5 pb.
Por qué pierde:
- costos: Gana +3.6 pb antes de costos pero el costo es 4.1 pb.
- confianza_invertida: Seguro acierta 52 %; dudando 55 %.
- muestra_pequena: 1055 apuestas en 9 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: activo MSFT: 44 % en 68.

Votos en vivo: 1055; acertó 53.6 %; frente a «siempre sube» +5.8 pb; neto -0.5 pb.

| Idea usada | Votos | Acierto |
|---|---|---|
| sigue amplitud | 207 | 61 % |
| sigue spy_ap | 162 | 56 % |
| sigue triangulo | 42 | 57 % |
| sigue mecha_sup | 39 | 56 % |
| contra fib_dorada | 38 | 61 % |
| sigue sop_fuerza | 38 | 58 % |
| sigue dvwap | 36 | 50 % |
| contra mecha_sup + sigue ruptura | 35 | 71 % |
| sigue res | 35 | 49 % |
| sigue sop | 34 | 53 % |
| sigue res_fuerza | 33 | 52 % |
| sigue ajuste | 31 | 61 % |
| sigue cuerpo + sigue triangulo | 29 | 48 % |
| sigue pos | 26 | 46 % |
| siempre sube | 20 | 65 % |
