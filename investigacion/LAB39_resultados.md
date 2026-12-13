# LAB-39 · resultados

Generado por `herramientas/lab39.py` con el protocolo de la etiqueta `LAB-39`.

Cartera igual peso de 8 ETF, prueba 2022–2024: 753 sesiones.

- **H1 (comprar al cierre y vender a la apertura, neto):** -1.07 pb por día, IC 90 % -4.35 a +2.16, p 0.7077 → **no pasa**. σ diaria de la regla 0.64 %.
- **H2 (noche bruta menos día):** -0.03 pb por día, IC 90 % -5.49 a +5.40, p 0.5132 → **no pasa**.

## Cartera por periodo (pb por día; acumulado en %)

| Periodo | Noche | Día | Noche neta | Acum. noche | Acum. día | Sube de noche | Sube de día |
|---|---|---|---|---|---|---|---|
| 2016–2021 (descriptivo) | +5.70 | +1.14 | +2.60 | +123.4 | +12.6 | 57.7 % | 53.6 % |
| 2022–2024 (prueba) | +2.03 | +2.07 | -1.07 | +14.8 | +13.4 | 55.1 % | 54.1 % |
| 2016 | -0.64 | +6.34 | -3.74 | -2.1 | +16.6 | 51.4 % | 53.8 % |
| 2017 | +6.29 | +1.62 | +3.19 | +17.0 | +4.0 | 59.0 % | 54.6 % |
| 2018 | +5.39 | -7.06 | +2.29 | +14.0 | -17.3 | 55.8 % | 51.8 % |
| 2019 | +5.42 | +5.09 | +2.32 | +14.2 | +13.2 | 58.7 % | 54.0 % |
| 2020 | +8.83 | -1.26 | +5.73 | +20.2 | -5.2 | 59.7 % | 53.8 % |
| 2021 | +8.86 | +2.12 | +5.76 | +24.6 | +4.9 | 61.5 % | 53.6 % |
| 2022 | -4.19 | +1.48 | -7.30 | -10.8 | +1.8 | 48.6 % | 53.4 % |
| 2023 | +1.89 | +6.44 | -1.21 | +4.5 | +16.7 | 52.8 % | 56.8 % |
| 2024 | +8.39 | -1.69 | +5.28 | +23.1 | -4.6 | 63.9 % | 52.0 % |

## Cada activo, prueba 2022–2024 (pb por día)

| Activo | Noche | Día | Costo ida/vuelta | Noche neta | p noche neta > 0 | Noche 2016–21 | Día 2016–21 |
|---|---|---|---|---|---|---|---|
| AAPL | -5.58 | +11.92 | 6.00 | -11.58 | 1.000 | +5.48 | +9.37 |
| DIA | +0.69 | +2.61 | 2.60 | -1.91 | 0.842 | +5.37 | +1.10 |
| FCX | +2.17 | +0.75 | 6.00 | -3.83 | 0.745 | +14.00 | +4.69 |
| GLD | +4.02 | +0.99 | 2.66 | +1.36 | 0.253 | +4.61 | -0.86 |
| IWM | +3.66 | -2.12 | 2.64 | +1.02 | 0.374 | +7.52 | -1.32 |
| MSFT | +3.74 | +1.20 | 6.00 | -2.26 | 0.759 | +9.11 | +4.90 |
| NVDA | +14.24 | +12.10 | 6.00 | +8.24 | 0.164 | +21.28 | +6.91 |
| QQQ | +2.22 | +2.55 | 2.56 | -0.34 | 0.568 | +6.20 | +3.53 |
| SCCO | +1.32 | +8.72 | 6.00 | -4.68 | 0.822 | +6.73 | +2.75 |
| SPY | +1.97 | +2.02 | 2.36 | -0.39 | 0.587 | +4.78 | +2.19 |
| TLT | -6.46 | +1.36 | 2.82 | -9.28 | 1.000 | +1.14 | +1.41 |
| XLE | +5.76 | +2.95 | 3.46 | +2.30 | 0.234 | +7.59 | -4.56 |
| XLF | +1.86 | +2.43 | 5.14 | -3.28 | 0.902 | +4.47 | +1.16 |
| XLK | +0.98 | +4.51 | 3.10 | -2.12 | 0.779 | +5.96 | +4.93 |
| XLV | -0.87 | +1.60 | 2.96 | -3.83 | 0.984 | +3.71 | +2.11 |

Los p por activo son descriptivos (15 comparaciones sin corregir); solo H1 y H2 deciden.

## Lectura

- **Veredicto: no pasa (ni H1 ni H2).** En 2022–2024 la noche y el día subieron lo mismo en la cartera de ETF (+2,0 pb cada uno). Comprar al cierre y vender a la apertura pierde 1 pb por día después de costos.
- **El efecto existía y se apagó.** En 2016–2021 casi toda la subida fue de noche (+123 % acumulado de noche frente a +13 % de día, la noche subió el 58 % de las veces). En 2022 se invirtió (−11 % de noche), en 2023 ganó el día y en 2024 volvió la noche (+23 %). Ese vaivén es justo lo que hace inútil la regla para decidir: no se sabe de antemano qué año toca.
- **Potencia:** el σ real de la regla fue 0,64 % (menor que el 0,8 % supuesto), pero el efecto observado fue negativo, así que no es un caso de «casi pasa».
- **Qué se adopta:** nada para operar. Para la ficha queda un dato de contexto, no una señal: «en 2016–2021 la subida vino sobre todo de noche; desde 2022 no hay patrón estable». No se toca 2025+.
- **Lo que enseña para dirección:** otro efecto documentado en la literatura que desaparece después de publicarse y de que los costos entran en la cuenta, como el cambio de mes (LAB-5). Las ideas siguientes deben condicionar (por régimen o por evento), no aplicar una regla fija todos los días.
