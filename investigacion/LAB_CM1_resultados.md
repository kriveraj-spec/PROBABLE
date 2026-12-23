# LAB-CM1 · resultados con 2022–2024

Generado por `herramientas/cuentas.py historia`. Cuentas de US$ 1.000; costos incluidos.

| cuenta | sesiones | operaciones por sesión | acierto | antes de costos (pb/op) | costo (pb/op) | neto (pb/op) | neto por sesión (pb) | IC 90 % | p | US$ 1.000 terminan en |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| tendencia | 753 | 10.5 | 33 % | +1.84 | 4.55 | -2.71 | -9.39 | -15.64 a -3.37 | 0.994 | 467 |
| rebote | 753 | 0.2 | 28 % | -11.43 | 4.42 | -15.85 | -0.90 | -1.80 a -0.06 | 0.951 | 933 |
| ruptura | 753 | 7.4 | 21 % | +1.99 | 4.18 | -2.19 | -5.37 | -9.55 a -1.19 | 0.985 | 651 |
| giro | 753 | 10.9 | 39 % | +2.57 | 3.62 | -1.05 | -3.82 | -10.01 a +2.68 | 0.853 | 713 |
| fuerza | 753 | 5.5 | 42 % | +3.40 | 5.24 | -1.84 | -3.33 | -8.71 a +2.11 | 0.851 | 750 |
| noticias | 252 | 0.0 | – | +nan | nan | +nan | +0.00 | +0.00 a +0.00 | 1.000 | 1,000 |
| cerebro | 753 | 10.4 | 37 % | +2.72 | 3.83 | -1.11 | -3.79 | -9.72 a +2.38 | 0.849 | 714 |
| azar-1 | 753 | 18.4 | 41 % | -0.23 | 4.31 | -4.54 | -27.79 | -32.00 a -23.51 | 1.000 | 121 |
| azar-2 | 753 | 18.8 | 42 % | +0.04 | 4.36 | -4.32 | -26.99 | -31.08 a -22.97 | 1.000 | 128 |
| azar-3 | 753 | 18.8 | 42 % | -0.62 | 4.32 | -4.94 | -31.01 | -34.96 a -27.22 | 1.000 | 95 |
| mantener-spy | 753 | 0.0 | – | +nan | nan | +nan | +3.92 | -2.53 a +10.36 | 0.163 | 1,283 |

**Veredicto (Holm, 7 cuentas al 5 %):** ninguna gana dinero de forma demostrada después de costos.

## Por año, neto por sesión (pb)

| cuenta | 2022 | 2023 | 2024 |
|---|---:|---:|---:|
| tendencia | -0.7 | -4.7 | -22.7 |
| rebote | -1.0 | -0.4 | -1.3 |
| ruptura | -1.3 | -6.3 | -8.4 |
| giro | +2.6 | -7.4 | -6.8 |
| fuerza | +2.0 | -4.2 | -7.8 |
| noticias | +0.0 | +0.0 | +0.0 |
| cerebro | +7.0 | -9.8 | -8.6 |
| azar-1 | -18.9 | -32.4 | -32.1 |
| azar-2 | -20.5 | -33.3 | -27.2 |
| azar-3 | -35.1 | -27.1 | -30.8 |
| mantener-spy | -7.0 | +9.6 | +9.1 |

## Contraste de razones

| cuenta | acertó el mercado | acertó la dirección, pero el costo se la comió | acertó por su razón | falló | ganó porque se movió todo el mercado |
|---|---:|---:|---:|---:|---:|
| tendencia | 11 % | 3 % | 18 % | 64 % | 4 % |
| giro | 26 % | 2 % | 10 % | 59 % | 4 % |
| azar-3 | 18 % | 7 % | 19 % | 51 % | 4 % |
| ruptura | 9 % | 1 % | 10 % | 79 % | 2 % |
| fuerza | 13 % | 2 % | 21 % | 56 % | 9 % |
| azar-1 | 18 % | 7 % | 19 % | 51 % | 4 % |
| azar-2 | 18 % | 7 % | 19 % | 51 % | 4 % |
| cerebro | 23 % | 2 % | 11 % | 61 % | 4 % |
| rebote | 6 % | 0 % | 21 % | 72 % | 1 % |

## Razones y situaciones con mejor y peor resultado (descriptivo, sin corregir)

| razón | situación | sesiones | operaciones | neto por sesión (pb) | t | espera (pb) |
|---|---|---:|---:|---:|---:|---:|
| fuerza al alza | todas | 753 | 2038 | +13.0 | +3.3 | +11.7 |
| tendencia a la baja | SPY subiendo, primera hora | 201 | 357 | +15.6 | +2.3 | +11.4 |
| fuerza al alza | SPY subiendo, primera hora | 301 | 503 | +7.2 | +0.9 | +8.0 |
| fuerza al alza | SPY subiendo, última hora y media | 38 | 42 | +1.3 | +0.2 | +7.7 |
| giro a la baja | SPY subiendo, primera hora | 145 | 218 | +11.8 | +0.9 | +7.3 |
| giro a la baja | SPY plano, primera hora | 273 | 516 | +8.3 | +1.4 | +6.1 |
| ruptura a la baja | SPY subiendo, media sesión | 113 | 162 | +9.3 | +1.3 | +5.5 |
| fuerza a la baja | SPY subiendo, primera hora | 307 | 464 | +5.7 | +0.7 | +5.5 |
| tendencia a la baja | SPY bajando, primera hora | 350 | 951 | +6.4 | +1.2 | +5.1 |
| giro al alza | todas | 752 | 4201 | +5.5 | +2.6 | +4.8 |
| ruptura al alza | SPY bajando, primera hora | 76 | 108 | -9.3 | -1.7 | -6.2 |
| fuerza a la baja | SPY plano, media sesión | 172 | 217 | -10.3 | -1.4 | -6.5 |
| giro a la baja | SPY plano, última hora y media | 98 | 184 | -9.4 | -1.5 | -7.2 |
| rebote a la baja | todas | 32 | 57 | -14.7 | -1.1 | -7.7 |
| tendencia a la baja | SPY bajando, última hora y media | 113 | 167 | -10.4 | -2.9 | -7.7 |
| tendencia al alza | SPY plano, última hora y media | 103 | 148 | -11.1 | -2.0 | -7.9 |
| tendencia a la baja | SPY plano, media sesión | 366 | 723 | -9.8 | -3.0 | -8.8 |
| fuerza a la baja | SPY bajando, primera hora | 262 | 430 | -12.8 | -1.6 | -9.7 |

Costo medio de ida y vuelta supuesto en los 14 activos: 4.3 pb.
