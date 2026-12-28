# Las cuentas de PROBABLE · 28-12 10:10 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


33 cuentas, 42 movimientos hoy. 8 de 22 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +4.45 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.19).

Ahora mismo: SPY plano, primera hora. Todas las cuentas activas juntas: US$ +21.76 antes de costos, US$ 16.58 de costos, **US$ +5.18** al final. Las que tiran una moneda van en promedio US$ -0.86.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| azar-3 | **+6.43** | +9.23 | 2.80 | +4.74 | 36 | 47 % de 17 | compra IWM, compra QQQ |
| mantener-spy | **+4.62** | +4.74 | 0.12 | +4.74 | 1 | – | compra SPY |
| tendencia | **+4.45** | +6.09 | 1.64 | +4.74 | 22 | 50 % de 10 | corto TSLA, corto AAPL |
| tendencia-7t | **+4.31** | +5.52 | 1.21 | +4.87 | 17 | 62 % de 8 | corto TLT |
| fuerza-7t | **+4.27** | +4.96 | 0.69 | +4.87 | 8 | 50 % de 4 | nada |
| giro | **+4.16** | +5.07 | 0.91 | +4.74 | 15 | 67 % de 6 | corto SPY, corto QQQ, compra NVDA |
| fuerza-2 | **+3.91** | +5.11 | 1.20 | +4.63 | 12 | 67 % de 6 | nada |
| fuerza-7s | **+3.72** | +4.61 | 0.89 | +4.59 | 13 | 50 % de 8 | nada |
| tendencia-7s | **+2.62** | +3.83 | 1.21 | +4.59 | 19 | 60 % de 10 | corto TLT |
| giro-7s | **+0.87** | +2.00 | 1.13 | +4.59 | 19 | 55 % de 11 | nada |
| rebote | **+0.00** | +0.00 | 0.00 | +4.74 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +4.74 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +4.87 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +4.87 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +4.59 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +4.59 | 0 | – | nada |
| fuerza-8-7s | **+0.00** | +0.00 | 0.00 | +0.39 | 0 | – | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | -3.46 | 4 | 0 % de 2 | nada |
| tendencia-6-7s | **-0.37** | -0.23 | 0.14 | -5.52 | 3 | 0 % de 1 | corto TLT |
| tendencia-1 | **-0.38** | -0.18 | 0.20 | +4.87 | 2 | – | corto TSLA, corto AAPL |
| ruptura | **-0.42** | -0.25 | 0.17 | +4.74 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +4.87 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +4.59 | 4 | 0 % de 2 | nada |
| cerebro-7s | **-0.87** | +0.15 | 1.02 | +4.59 | 16 | 33 % de 9 | corto TLT |
| fuerza | **-1.18** | +0.32 | 1.50 | +4.74 | 15 | 50 % de 6 | corto TSLA, corto AAPL, compra FCX |
| fuerza-5 | **-1.36** | -0.76 | 0.60 | -5.07 | 6 | 67 % de 3 | nada |
| giro-7t | **-1.77** | -0.84 | 0.93 | +4.87 | 14 | 57 % de 7 | nada |
| tendencia-4-7s | **-2.09** | -1.58 | 0.51 | -4.79 | 10 | 20 % de 5 | corto TLT |
| giro-7-7s | **-2.44** | -2.24 | 0.20 | -5.01 | 2 | 0 % de 1 | nada |
| azar-2 | **-3.40** | -1.26 | 2.14 | +4.74 | 26 | 38 % de 13 | nada |
| cerebro-7t | **-3.60** | -2.78 | 0.81 | +4.87 | 11 | 40 % de 5 | corto TLT |
| azar-1 | **-5.60** | -2.65 | 2.95 | +4.74 | 35 | 18 % de 17 | corto AAPL |
| cerebro | **-7.62** | -6.52 | 1.11 | +4.74 | 17 | 29 % de 7 | corto TSLA, corto SPY, corto QQQ |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +2.79 en 26 operaciones; las mismas cuentas sin obedecerla, US$ -0.61 en 31. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +5.92 en 40.

## Noticias de la última hora

Leyó 36 titulares; 2 tocan a los 14 activos.
- 09:31 · SPY
- 09:31 · SMH, NVDA, AMD

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| azar-3 | compra IWM a 267.49 | 09:45 | +5 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| azar-3 | compra QQQ a 674.87 | 10:05 | +8 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| tendencia | corto TSLA a 381.82 | 09:45 | +10 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| tendencia | corto AAPL a 343.73 | 09:55 | +5 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| tendencia-7t | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | corto SPY a 734.97 | 09:45 | -17 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| giro | corto QQQ a 672.73 | 09:45 | -40 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| giro | compra NVDA a 138.45 | 09:45 | +73 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| tendencia-7s | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-6-7s | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-1 | corto TSLA a 381.82 | 09:45 | +10 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| tendencia-1 | corto AAPL a 343.21 | 09:50 | -10 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| cerebro-7s | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 380.34 | 10:00 | -29 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza | corto AAPL a 343.93 | 10:00 | +11 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| fuerza | compra FCX a 50.76 | 10:00 | -4 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| tendencia-4-7s | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | corto TLT a 79.68 | 09:55 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | corto AAPL a 343.93 | 10:00 | +11 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| cerebro | corto TSLA a 381.82 | 09:45 | +10 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| cerebro | corto SPY a 736.13 | 09:55 | -2 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| cerebro | corto QQQ a 675.41 | 10:10 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 736.25 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 734.79 | 737.30 | la revisión lo aprueba | no |
| QQQ | 675.41 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 672.20 | 676.11 | no | no |
| IWM | 267.62 | → | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 267.15 | 267.97 | no | no |
| DIA | 502.85 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 502.38 | 503.78 | la revisión lo aprueba | no |
| XLK | 166.14 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 165.31 | 166.22 | no | no |
| SMH | 445.24 | → | ↓ | ↑ | ↓ | ↑ | ↓ | → | 440.62 | 446.22 | no | no |
| NVDA | 139.46 | ↓ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 137.76 | 139.78 | no | la revisión lo aprueba |
| AAPL | 343.56 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 342.71 | 347.99 | la revisión lo aprueba | no |
| MSFT | 463.69 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | → | 461.63 | 466.99 | la revisión lo aprueba | no |
| AMD | 472.57 | → | → | ↑ | ↓ | → | ↓ | ↓ | 468.04 | 475.11 | no | no |
| TSLA | 381.44 | → | ↑ | ↑ | ↑ | → | ↓ | ↓ | 379.85 | 390.97 | no | no |
| GLD | 328.80 | ↓ | ↓ | ↓ | → | ↑ | ↓ | ↓ | 328.07 | 329.17 | no | la revisión lo aprueba |
| TLT | 79.72 | ↓ | → | ↓ | ↓ | ↓ | ↓ | → | 79.64 | 79.86 | no | la revisión lo aprueba |
| FCX | 50.74 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 50.46 | 50.87 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 10:10 · **cerebro** vende en corto QQQ a 675.41. Razón: siempre dentro: va bajo su apertura. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra día, 4 h, 1 h; está al 82 % entre el mínimo 672.20 y el máximo 676.11 de hoy.
- 10:10 · **cerebro** sale de MSFT a 463.63: US$ -1.08 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 10:10 · **tendencia** sale de MSFT a 463.63: US$ -1.09 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 10:10 · **azar-3** seguimiento QQQ: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3).
- 10:10 · **fuerza** seguimiento FCX: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 10:05 · **cerebro-7s** sale de NVDA a 139.66: US$ -3.45 tras costos, falló. El gráfico me desmintió: se devolvió 1.2 veces lo que se mueve en una hora.
- 10:05 · **giro-7s** sale de NVDA a 139.66: US$ -3.46 tras costos, falló. El gráfico me desmintió: se devolvió 1.2 veces lo que se mueve en una hora.
- 10:05 · **cerebro-7t** sale de NVDA a 139.66: US$ -3.44 tras costos, falló. El gráfico me desmintió: se devolvió 1.2 veces lo que se mueve en una hora.
- 10:05 · **giro-7t** sale de NVDA a 139.66: US$ -3.45 tras costos, falló. El gráfico me desmintió: se devolvió 1.2 veces lo que se mueve en una hora.
- 10:05 · **azar-3** compra QQQ a 674.87. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (día, 4 h, 1 h), en contra 15 min, 5 min; está al 73 % entre el mínimo 672.20 y el máximo 676.11 de hoy.
- 10:05 · **azar-1** sale de GLD a 329.06: US$ -0.92 tras costos, falló. Moneda al aire.
- 10:05 · **azar-1** seguimiento AAPL: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 10:05 · **fuerza** seguimiento FCX: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2).
- 10:05 · **fuerza** seguimiento AAPL: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 10:05 · **fuerza** seguimiento TSLA: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2).

## ¿Sus razones eran ciertas? (hoy)

- Falló: 10

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|
| fuerza al alza | todas | 755 (2) | 2044 | 42 % | +12.9 | +11.7 |
| tendencia a la baja | SPY subiendo, primera hora | 201 (0) | 357 | 32 % | +15.6 | +11.4 |
| fuerza al alza | SPY subiendo, primera hora | 302 (1) | 505 | 41 % | +6.8 | +7.6 |
| fuerza al alza | SPY subiendo, última hora y media | 40 (2) | 45 | 51 % | +1.5 | +7.6 |
| giro a la baja | SPY subiendo, primera hora | 145 (0) | 218 | 41 % | +11.8 | +7.3 |
| giro a la baja | SPY plano, primera hora | 273 (0) | 516 | 37 % | +8.3 | +6.1 |
| ruptura a la baja | SPY subiendo, media sesión | 113 (0) | 162 | 21 % | +9.3 | +5.5 |
| fuerza a la baja | SPY subiendo, primera hora | 308 (1) | 468 | 44 % | +5.7 | +5.5 |
| tendencia a la baja | SPY bajando, primera hora | 351 (1) | 953 | 33 % | +6.3 | +5.1 |
| giro al alza | todas | 754 (2) | 4207 | 40 % | +5.5 | +4.8 |
| fuerza al alza | SPY bajando, primera hora | 261 (0) | 396 | 42 % | +3.0 | +4.6 |
| giro al alza | SPY bajando, primera hora | 147 (0) | 248 | 36 % | +4.4 | +4.6 |
| rebote a la baja | SPY plano, media sesión | 6 (0) | 7 | 29 % | -19.6 | -8.8 |
| tendencia a la baja | SPY plano, media sesión | 366 (0) | 723 | 32 % | -9.8 | -8.8 |
| rebote a la baja | SPY subiendo, última hora y media | 3 (0) | 4 | 25 % | -32.8 | -8.9 |
| fuerza a la baja | SPY bajando, primera hora | 262 (0) | 430 | 38 % | -12.8 | -9.7 |
| rebote a la baja | SPY subiendo, primera hora | 3 (0) | 4 | 0 % | -70.9 | -10.7 |
| rebote a la baja | SPY subiendo, media sesión | 18 (0) | 34 | 21 % | -20.8 | -10.7 |

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 3 sesiones.
