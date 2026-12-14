# LAB-T3 · resultados

Generado por `herramientas/labt3.py` con el protocolo de `investigacion/LAB_T3.md` (fusionado antes de la corrida).
Informes COT de la CFTC 2012–2024 (índice de 156 semanas), semanas de 5 sesiones 2016–2024. Holm sobre 3.

| activo | especuladores | semanas | extremo corto | extremo largo | media tras extremo corto (pb) | tras extremo largo (pb) | diferencia (pb) | p | ¿pasa? |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| SPY | fondos apalancados en el E-mini S&P 500 | 469 | 26 | 12 | +41.6 | +43.6 | -2.0 | 0.5104 | no |
| TLT | fondos apalancados en el bono del Tesoro a 30 años | 469 | 67 | 14 | +14.4 | -7.3 | +21.7 | 0.3097 | no |
| GLD | gestores de dinero en el oro de COMEX | 469 | 36 | 64 | +1.1 | +24.8 | -23.7 | 0.7119 | no |

Diferencia positiva = la semana tras especuladores muy cortos rinde más que tras muy largos (lectura contraria).
Descriptivo, todas las semanas: correlación entre el índice COT y la semana siguiente:
- SPY: +0.006 (626 informes)
- TLT: +0.014 (626 informes)
- GLD: -0.036 (626 informes)

## Lectura (Claude, 14-dic)

- **No pasa ninguno** (p 0,31 a 0,71 antes de Holm). En SPY la semana tras especuladores muy cortos rinde casi igual que tras muy largos (−2 pb). En el oro va **al revés** de la lectura contraria (tras gestores muy largos, +24,8 pb): seguir a la multitud habría ido mejor, pero tampoco es significativo.
- TLT es el único con el signo esperado (+21,7 pb), pero con solo 14 semanas de extremo largo y p 0,31 es ruido.
- La correlación entre el índice COT y la semana siguiente es casi cero en los tres (+0,006; +0,014; −0,036).
- La nube de GitHub **sí** puede descargar la CFTC (este contenedor no). Queda anotado por si otra prueba lo necesita.
- Lección L47 para el cerebro: los extremos del COT no anticipan la semana siguiente en índices, bonos ni oro (2016–2024). Sirven como contexto de posicionamiento, no como señal. No se suma a `senales_validadas.json`.
