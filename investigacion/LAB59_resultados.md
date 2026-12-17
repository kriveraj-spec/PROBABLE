# LAB-59 · resultados (cerebro-v1: decide según el gráfico y todo lo demás)

Generado por `herramientas/lab59.py` con el protocolo `investigacion/LAB59.md`.

276273 momentos de decisión de 16 activos (2016–2024), cada uno con 63 cosas observadas. Se juzga 2022–2024.

## Hipótesis

- **H1 (cuando entra, gana tras costos y a «siempre sube» en el mismo plazo):** neto -6.33 pb por apuesta (p 0.697); sobre la deriva -24.91 pb (p 0.947). **No pasa.**
- **H2 (el análisis de gráficos suma):** +1.385 pb por oportunidad y sesión (p 0.177). **No pasa.**

| Versión | Oportunidades | Espera | Apuestas | Exploración | Acierto | Dice sube | Neto (pb) | Sobre deriva (pb) |
|---|---|---|---|---|---|---|---|---|
| cerebro-v1 (todo) | 94010 | 2 % | 91956 | 0 % | 50.1 % | 68 % | -6.33 | -24.91 |
| mismo cerebro sin análisis de gráficos | 94000 | 2 % | 92183 | 0 % | 49.9 % | 69 % | -7.77 | -27.66 |

## A qué plazo decidió entrar (2022–2024)

| Plazo | Apuestas | Acierto | Neto (pb) |
|---|---|---|---|
| 2 h | 963 | 48.7 % | -2.81 |
| a 5 días | 73675 | 50.3 % | -6.61 |
| al cierre de hoy | 4382 | 48.9 % | -5.14 |
| al cierre de mañana | 12936 | 49.8 % | -5.38 |

## ¿Sabe cuándo tiene razón? (apuestas sin exploración, por ventaja esperada)

| Convicción | Apuestas | Esperaba (pb) | Obtuvo (pb) | Acierto |
|---|---|---|---|---|
| baja | 30595 | +14.8 | -7.3 | 49.6 % |
| media | 30595 | +44.8 | +6.8 | 52.0 % |
| alta | 30595 | +126.0 | -18.4 | 48.8 % |

## Diagnóstico automático (2022–2024)

**cerebro-v1:** 91758 apuestas, acierta 50.2 % (cuando dice sube 52 %, cuando dice baja 46 %), neto -6.3 pb.
Por qué pierde:
- ruido: Acierta 50.2 %: como una moneda.
- Donde más falla: activo TLT: 45 % en 5882.

## Lo que más pesa al cierre de 2024 (en desvíos del plazo por desvío del rasgo)

- **2 h:** inclinación de la tendencia (1 sesión) +0.025; distancia al precio medio del día (VWAP) +0.023; distancia a la media de 50 velas -0.023; oro (GLD) 5 días -0.023; lo que se movió la última vela +0.022; lo que va del día -0.022
- **al cierre de hoy:** día de la Fed antes del anuncio -0.115; cuántos activos subieron ayer +0.048; lo que va del día -0.038; lo que va del día del mercado (SPY) -0.036; oro (GLD) 5 días -0.027; inclinación de la tendencia (1 sesión) +0.024
- **al cierre de mañana:** oro (GLD) 5 días -0.108; cobre (CPER) 5 días +0.104; día de la Fed antes del anuncio -0.092; bonos (TLT) 5 días +0.064; fuerza frente a SPY (5 días) +0.049; distancia a la media de 50 velas -0.049
- **a 5 días:** oro (GLD) 5 días -0.092; bonos (TLT) 5 días +0.087; día de la Fed antes del anuncio -0.054; cuántos activos suben hoy +0.054; posición en las bandas de Bollinger +0.052; fuerza frente al mercado +0.041
