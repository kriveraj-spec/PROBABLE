# LAB-54 · resultados

Generado por `herramientas/lab54.py` con el protocolo `investigacion/LAB54.md`.

El aprendiz recorrió 282107 decisiones de 2016–2024 en orden de reloj (cada una antes de ver su resultado). Se juzgan 92394 decisiones de 2022–2024 (753 sesiones).

- AUC: 0.4837 (solo precios 0.4854; moneda 0,5).
- Brier: 0.29398 (solo tasa base 0.25514).
- Dijo sube 55 % de las veces; subió 52.1 %; acertó 49.3 %.
- **H1 (votar siempre rinde):** neto -5.77 pb por sesión (p 1.0000); sobre la deriva -2.64 pb (p 0.9972). **no pasa.**
- **H2 (aprende algo real frente a la tasa base):** mejora de pérdida log -0.105762 por sesión, p 1.0000. **no pasa.**
- **H3 (gráficos y volumen suman sobre los precios):** mejora -0.022550, p 1.0000. **no pasa.**

## Acierto por confianza (2022–2024)

| Confianza | Decisiones | Acierto |
|---|---|---|
| <52 % | 6870 | 49.8 % |
| 52–55 % | 10039 | 50.6 % |
| 55–60 % | 15836 | 50.2 % |
| ≥60 % | 59649 | 48.9 % |

## Por año

| Año | Acierto | Sobre la deriva (pb) | AUC |
|---|---|---|---|
| 2022 | 48.5 % | -2.05 | 0.4754 |
| 2023 | 50.4 % | -3.61 | 0.4858 |
| 2024 | 49.2 % | -2.17 | 0.4876 |

## Por activo

| Activo | Acierto | Sobre la deriva (pb) |
|---|---|---|
| AAPL | 47.7 % | -5.18 |
| CPER | 51.1 % | +1.16 |
| DIA | 49.2 % | -1.79 |
| FCX | 49.7 % | -2.77 |
| GLD | 51.3 % | +0.35 |
| IWM | 49.1 % | -1.06 |
| MSFT | 49.5 % | -3.77 |
| NVDA | 49.1 % | -8.39 |
| QQQ | 48.1 % | -4.03 |
| SCCO | 50.9 % | -3.14 |
| SPY | 48.7 % | -2.70 |
| TLT | 50.5 % | +0.67 |
| XLE | 49.7 % | -0.82 |
| XLF | 48.6 % | -2.02 |
| XLK | 48.6 % | -4.01 |
| XLV | 48.8 % | -2.26 |

## Lo que aprendió (pesos al cierre de 2024, ordenados por fuerza)

Positivo = cuando el rasgo sube, el modelo cree más en «sube». Los rasgos van normalizados.

- lo que va del día (`ap`): -0.3957
- día de la Fed antes del anuncio (`fed`): -0.3559
- mecha de arriba (rechazo arriba) (`mecha_sup`): +0.3405
- cuántos activos suben hoy (`amplitud`): -0.2985
- lo que va del día del mercado (SPY) (`spy_ap`): +0.2661
- dónde está dentro del rango del día (`pos`): +0.2650
- lo que se movió la última vela (`r1`): +0.2508
- lo que se movió la última hora (`r4`): +0.2069
- el salto de la apertura (`gap`): -0.1959
- hora de la vela 14 (`f14`): -0.1874
- hora de la vela 16 (`f16`): -0.1831
- hora de la vela 4 (`f4`): -0.1464
- fuerza frente al mercado (`rel_spy`): -0.1436
- tamaño de la vela frente a lo normal (`rango`): -0.1433
- presión compradora/vendedora pesada por volumen (`flujo`): +0.1384
- hora de la vela 10 (`f10`): +0.1288
- vela de la última hora (`cuerpo4`): -0.1221
- tamaño medio de cada operación (manos grandes) (`tamano`): +0.1164
- vela confirmada por volumen (`cuerpo_x_vol`): -0.0827
- hora de la vela 12 (`f12`): +0.0492
- cuerpo de la última vela (verde +, roja −) (`cuerpo`): -0.0484
- volumen de la vela frente a lo normal (`vrel`): +0.0451
- mecha de abajo (rechazo abajo) (`mecha_inf`): -0.0283
- distancia al precio medio del día (VWAP) (`dvwap`): -0.0232
- volumen acumulado del día frente a lo normal (`vrel_dia`): +0.0134
- hora de la vela 6 (`f6`): -0.0109
- hora de la vela 8 (`f8`): -0.0089
- puntaje de noticias leídas (`noticias`): +0.0000

Sesgo final: P(sube) base 0.446.
