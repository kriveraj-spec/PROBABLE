# LAB-55 · resultados (autoaprendiz v2)

Generado por `herramientas/lab55.py` con el protocolo `investigacion/LAB55.md`.

El aprendiz recorrió 282107 decisiones de 2016–2024 en orden de reloj (cada una antes de ver su resultado). Se juzgan 92394 decisiones de 2022–2024 (753 sesiones).

- AUC: 0.5102 (solo precios 0.5116; moneda 0,5).
- Brier: 0.25005 (solo tasa base 0.24959).
- Dijo sube 78 % de las veces; subió 52.1 %; acertó 51.9 %.
- **H1 (votar siempre rinde):** neto -3.84 pb por sesión (p 1.0000); sobre la deriva -0.71 pb (p 0.8413). **no pasa.**
- **H2 (aprende algo real frente a la tasa base):** mejora de pérdida log -0.000945 por sesión, p 0.9585. **no pasa.**
- **H3 (gráficos y volumen suman sobre los precios):** mejora -0.000432, p 1.0000. **no pasa.**

## Acierto por confianza (2022–2024)

| Confianza | Decisiones | Acierto |
|---|---|---|
| <52 % | 34431 | 51.0 % |
| 52–55 % | 40373 | 52.1 % |
| 55–60 % | 16816 | 53.3 % |
| ≥60 % | 774 | 46.6 % |

## Por año

| Año | Acierto | Sobre la deriva (pb) | AUC |
|---|---|---|---|
| 2022 | 51.4 % | +0.37 | 0.5162 |
| 2023 | 52.6 % | -1.38 | 0.5110 |
| 2024 | 51.5 % | -1.13 | 0.4978 |

## Por activo

| Activo | Acierto | Sobre la deriva (pb) |
|---|---|---|
| AAPL | 52.8 % | -0.23 |
| CPER | 52.2 % | +0.86 |
| DIA | 51.4 % | -0.67 |
| FCX | 50.8 % | -2.32 |
| GLD | 52.0 % | +0.20 |
| IWM | 51.2 % | -0.83 |
| MSFT | 51.9 % | +0.10 |
| NVDA | 52.2 % | -2.11 |
| QQQ | 53.6 % | -0.57 |
| SCCO | 51.5 % | -1.95 |
| SPY | 53.0 % | -0.64 |
| TLT | 50.2 % | -0.12 |
| XLE | 51.4 % | -0.52 |
| XLF | 50.6 % | -0.82 |
| XLK | 54.1 % | -0.53 |
| XLV | 50.9 % | -0.45 |

## Lo que aprendió (pesos al cierre de 2024, ordenados por fuerza)

Positivo = cuando el rasgo sube, el modelo cree más en «sube». Los rasgos van normalizados.

- el salto de la apertura (`gap`): +0.0557
- hora de la vela 12 (`f12`): +0.0221
- hora de la vela 8 (`f8`): +0.0197
- distancia al precio medio del día (VWAP) (`dvwap`): -0.0194
- hora de la vela 4 (`f4`): -0.0181
- lo que se movió la última vela (`r1`): +0.0168
- tamaño medio de cada operación (manos grandes) (`tamano`): +0.0157
- lo que se movió la última hora (`r4`): -0.0150
- vela de la última hora (`cuerpo4`): -0.0137
- dónde está dentro del rango del día (`pos`): +0.0131
- hora de la vela 6 (`f6`): +0.0120
- tamaño de la vela frente a lo normal (`rango`): -0.0113
- vela confirmada por volumen (`cuerpo_x_vol`): +0.0093
- volumen acumulado del día frente a lo normal (`vrel_dia`): +0.0085
- hora de la vela 14 (`f14`): +0.0081
- hora de la vela 10 (`f10`): +0.0081
- presión compradora/vendedora pesada por volumen (`flujo`): +0.0080
- día de la Fed antes del anuncio (`fed`): -0.0073
- lo que va del día del mercado (SPY) (`spy_ap`): +0.0070
- mecha de abajo (rechazo abajo) (`mecha_inf`): -0.0062
- hora de la vela 16 (`f16`): -0.0049
- mecha de arriba (rechazo arriba) (`mecha_sup`): -0.0049
- cuerpo de la última vela (verde +, roja −) (`cuerpo`): -0.0035
- fuerza frente al mercado (`rel_spy`): -0.0030
- volumen de la vela frente a lo normal (`vrel`): +0.0027
- lo que va del día (`ap`): -0.0022
- cuántos activos suben hoy (`amplitud`): +0.0011
- puntaje de noticias leídas (`noticias`): +0.0000

Sesgo final: P(sube) base 0.523.
