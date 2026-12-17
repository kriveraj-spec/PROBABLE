# LAB-58 · resultados (diagnóstico del explorador y explorador-v2)

Generado por `herramientas/lab58.py` con el protocolo `investigacion/LAB58.md`.

282107 decisiones de 16 activos, 2016–2024. Se juzga 2022–2024.

## 1. Por qué perdió explorador-v1 (2016–2021, años que no se juzgan)

**explorador-v1, 2016–2021:** 178221 apuestas, acierta 50.1 % (cuando dice sube 52 %, cuando dice baja 47 %), neto -4.6 pb.
Por qué pierde:
- ruido: Acierta 50.1 %: como una moneda.

| Condición | Votos | Acierto | Dice sube |
|---|---|---|---|
| SPY baja en el día, tarde | 40555 | 48.9 % | 57 % |
| SPY baja en el día, mañana | 42113 | 50.0 % | 62 % |
| SPY sube en el día, tarde | 47998 | 50.3 % | 68 % |
| SPY sube en el día, mañana | 47555 | 50.8 % | 64 % |

Acierta la dirección 50.1 % de las veces, pero gana más que el costo solo el 46.4 %. Costo medio 4.0 pb frente a un movimiento típico de 23.1 pb (mediana) en 2 h.

## 2. Hipótesis

- **H1 (v2 gana tras costos y a «siempre sube», 2022–2024):** sobre la deriva -2.00 pb por sesión (p 0.994); neto -5.13 pb (p 1.000). **No pasa.**
- **H2 (v2 pierde menos que v1):** -0.39 pb por sesión (p 0.805). **No pasa.**

| Versión | Votos | Acierto | Dice sube | Sobre deriva (pb) | Neto (pb) |
|---|---|---|---|---|---|
| explorador-v1 | 92394 | 50.3 % | 60 % | -1.61 | -4.74 |
| explorador-v2 (sin memoria de errores: H1) | 92394 | 49.9 % | 59 % | -2.00 | -5.13 |
| explorador-v2 con memoria de errores (descriptivo) | 92394 | 49.9 % | 58 % | -2.09 | -5.22 |

## 3. Diagnóstico de v2 en 2022–2024

**explorador-v2, 2022–2024:** 92394 apuestas, acierta 49.9 % (cuando dice sube 52 %, cuando dice baja 47 %), neto -5.2 pb.
Por qué pierde:
- ruido: Acierta 49.9 %: como una moneda.

| Condición | Votos | Acierto | Dice sube |
|---|---|---|---|
| SPY baja en el día, tarde | 22520 | 49.3 % | 56 % |
| SPY baja en el día, mañana | 22749 | 49.3 % | 52 % |
| SPY sube en el día, mañana | 23731 | 49.6 % | 60 % |
| SPY sube en el día, tarde | 23394 | 51.4 % | 66 % |

Acierta la dirección 49.9 % de las veces, pero gana más que el costo solo el 46.3 %. Costo medio 4.1 pb frente a un movimiento típico de 27.6 pb (mediana) en 2 h.

### ¿Sabe cuándo confiar? (v2, 2022–2024)

| Confianza | Votos | Acierto | Sobre deriva (pb) |
|---|---|---|---|
| <52 % | 26094 | 49.6 % | -1.84 |
| 52–55 % | 21798 | 50.0 % | +0.07 |
| 55–60 % | 28709 | 50.4 % | -3.37 |
| ≥60 % | 15793 | 49.4 % | -2.50 |

## 4. Lo que cree v2 con memoria de errores al cierre de 2024, por condición

**SPY sube en el día, mañana:** sigue sop_fuerza 58.9 %; sigue spy_ap 58.5 %; sigue ajuste 58.2 %; sigue res 58.2 %; siempre sube 58.2 %

**SPY baja en el día, mañana:** sigue dvwap + sigue gann_cruce 66.6 %; sigue gann_cruce 63.4 %; contra gap 55.7 %; sigue cuerpo + contra doble 54.2 %; contra r1s1 54.1 %

**SPY sube en el día, tarde:** contra cuerpo_x_vol + contra triangulo 57.3 %; contra triangulo + sigue bollinger 55.8 %; contra triangulo 54.9 %; contra res_fuerza 52.3 %; contra mecha_inf 51.9 %

**SPY baja en el día, tarde:** sigue compresion 56.5 %; contra gap 52.7 %; sigue compresion + sigue bandera 52.1 %; contra r1s1 52.0 %; sigue dvwap + contra triangulo 51.9 %

Promedio de acierto neto de todas las ideas: 45.8 % (ganar más que el costo).
Ideas vivas 130; mezclas creadas 105; cicatrices de la memoria 25.
