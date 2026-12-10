# LAB-34 · resultados

Generado por `herramientas/lab34.py` con el protocolo de la etiqueta `LAB-34`.

## Búsqueda

- Ronda 0: 8640 reglas evaluadas; mejor t en validación 4.10.
- Ronda 1: 9040 reglas evaluadas; mejor t en validación 4.10.
- Ronda 2: 9254 reglas evaluadas; mejor t en validación 4.10.

- **Reality Check sobre las 9254 reglas:** máximo t en validación 4.10, p_RC = 0.158.

## Las 10 elegidas, en la prueba 2022–2024 (una sola vez)

| regla | t entren. | t valid. | neto pb/día (prueba) | operaciones | p | p Holm |
|---|---:|---:|---:|---:|---:|---:|
| SPY: salto alto, media, 8 barras, compra, vix>=20 | 0.63 | 4.10 | -1.06 | 91 | 0.962 | 1.000 |
| SPY: salto alto, media, 8 barras, compra, todos | 0.50 | 3.93 | -0.85 | 174 | 0.906 | 1.000 |
| XLK: salto alto, media, 8 barras, compra, vix>=20 | 0.55 | 3.52 | +0.03 | 85 | 0.491 | 1.000 |
| XLK: salto alto, media, 8 barras, compra, todos | 0.21 | 3.17 | +0.92 | 205 | 0.160 | 1.000 |
| DIA: salto alto, media, 8 barras, compra, todos | 0.37 | 2.80 | -1.76 | 146 | 0.999 | 1.000 |
| QQQ: salto alto, media, 8 barras, compra, vix>=20 | 0.80 | 2.72 | +0.08 | 91 | 0.458 | 1.000 |
| QQQ: salto alto, media, 8 barras, compra, todos | 1.00 | 2.65 | +0.96 | 193 | 0.096 | 0.955 |
| SPY: rdia alto, media, 8 barras, compra, todos | 0.71 | 2.44 | -0.45 | 254 | 0.715 | 1.000 |
| FCX: r1 bajo y rdia bajo, tarde, 8 barras, compra, todos | 1.40 | 2.32 | +0.03 | 16 | 0.450 | 1.000 |
| SPY: salto alto, media, 4 barras, compra, vix>=20 | 0.82 | 2.26 | -0.53 | 91 | 0.878 | 1.000 |

- **H1:** 0 regla(s) pasan Holm → **no pasa**.
- **Adopción:** no.

## Análisis del patrón

- **¿Lo que gana sigue ganando?** Correlación de rangos entre tramos, sobre todas las reglas: entrenamiento–validación +0.397, validación–prueba +0.289, entrenamiento–prueba +0.395.
- Entre las 100 mejores de validación, rasgos: salto:alto 40, rdia:alto 19, rdia:bajo 8, pos:bajo 5, r1:bajo 4, r4:bajo+r1:bajo 3.
- Ventanas: media 36, apertura 34, tarde 30. Horizontes: 8 70, 4 20, 2 10. Direcciones: 1 94, -1 6. Filtros: vix>=20 55, todos 33, vix<20 12.
- Activos: FCX 14, XLV 12, SPY 11, XLE 11, DIA 9, MSFT 7.

## Lectura

- **Resultado:** no encontró ninguna regla ganadora real.
  - La búsqueda probó 9.254 reglas en 3 rondas y dejó de mejorar en la segunda.
  - Ya en validación, la mejor (t 4,10) no superaba lo que la suerte produce entre tantas: Reality Check p 0,158.
  - En la prueba única de 2022–2024, ninguna de las 10 elegidas pasa Holm. Seis de diez quedan cerca de cero o en negativo.
- **Lo que pareció un patrón:** comprar a media sesión después de una apertura con salto al alza, sobre todo con VIX ≥ 20, en SPY, QQQ, XLK y DIA. Funcionó en 2020–2021, años de rebotes fuertes con VIX alto, y no se repitió.
- **Análisis exploratorio hecho después de ver los datos, para entender el patrón:**
  - La correlación positiva entre periodos (+0,29 entre validación y prueba) parecía decir que lo que gana sigue ganando. En realidad es persistencia de **perdedoras**.
  - Las reglas que operan más pierden más, siempre por los costos: la correlación de las operaciones con la t de prueba es −0,38.
  - Por deciles de t en validación, la t media en prueba va de −2,43 en el peor decil a −0,84 en el mejor. Ningún decil gana.
  - Solo el 15 % de las reglas termina positiva en la prueba, y el 0,27 % con t > 1,96. Por azar se esperaría alrededor de 2,5 %.
- **Qué memoriza el agente** (en `salidas/lab34_memoria.parquet` están las 9.254 reglas con su t en cada tramo):
  - Las señales intradía de este tipo no tienen ventaja después de costos.
  - Lo que se repite es lo que **no** hay que hacer: operar seguido y vender en mercados alcistas.
  - Un patrón que solo gana en un régimen (2020–2021, VIX alto) no es un patrón.
