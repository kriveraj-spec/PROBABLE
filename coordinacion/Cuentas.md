# Las cuentas de PROBABLE · 28-12 09:55 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


32 cuentas, 29 movimientos hoy. 10 de 22 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +4.96 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.19).

Ahora mismo: SPY plano, primera hora. Todas las cuentas activas juntas: US$ +27.92 antes de costos, US$ 15.62 de costos, **US$ +12.29** al final. Las que tiran una moneda van en promedio US$ -0.81.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| azar-3 | **+5.87** | +8.63 | 2.76 | +4.63 | 35 | 47 % de 17 | compra IWM |
| tendencia | **+4.96** | +6.50 | 1.54 | +4.63 | 21 | 56 % de 9 | corto TSLA, corto MSFT, corto AAPL |
| mantener-spy | **+4.52** | +4.63 | 0.12 | +4.63 | 1 | – | compra SPY |
| tendencia-7t | **+4.46** | +5.67 | 1.21 | +4.76 | 17 | 62 % de 8 | corto TLT |
| fuerza-7t | **+4.27** | +4.96 | 0.69 | +4.76 | 8 | 50 % de 4 | nada |
| fuerza-2 | **+3.91** | +5.11 | 1.20 | +4.52 | 12 | 67 % de 6 | nada |
| giro | **+3.90** | +4.81 | 0.91 | +4.63 | 15 | 67 % de 6 | corto SPY, corto QQQ, compra NVDA |
| fuerza-7s | **+3.72** | +4.61 | 0.89 | +4.49 | 13 | 50 % de 8 | nada |
| tendencia-7s | **+2.77** | +3.98 | 1.21 | +4.49 | 19 | 60 % de 10 | corto TLT |
| giro-7s | **+1.98** | +3.01 | 1.03 | +4.49 | 18 | 60 % de 10 | corto NVDA |
| cerebro-7s | **+0.39** | +1.30 | 0.91 | +4.49 | 15 | 38 % de 8 | corto NVDA, corto TLT |
| fuerza | **+0.03** | +1.23 | 1.20 | +4.63 | 12 | 50 % de 6 | nada |
| rebote | **+0.00** | +0.00 | 0.00 | +4.63 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +4.63 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +4.76 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +4.76 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +4.49 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +4.49 | 0 | – | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | -3.56 | 4 | 0 % de 2 | nada |
| tendencia-6-7s | **-0.22** | -0.08 | 0.14 | -5.63 | 3 | 0 % de 1 | corto TLT |
| ruptura | **-0.42** | -0.25 | 0.17 | +4.63 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +4.76 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +4.49 | 4 | 0 % de 2 | nada |
| giro-7t | **-0.67** | +0.16 | 0.83 | +4.76 | 13 | 67 % de 6 | corto NVDA |
| tendencia-1 | **-0.69** | -0.49 | 0.20 | +4.76 | 2 | – | corto TSLA, corto AAPL |
| fuerza-5 | **-1.36** | -0.76 | 0.60 | -5.17 | 6 | 67 % de 3 | nada |
| tendencia-4-7s | **-1.94** | -1.44 | 0.51 | -4.89 | 10 | 20 % de 5 | corto TLT |
| cerebro-7t | **-2.35** | -1.63 | 0.71 | +4.76 | 10 | 50 % de 4 | corto NVDA, corto TLT |
| giro-7-7s | **-2.44** | -2.24 | 0.20 | -5.12 | 2 | 0 % de 1 | nada |
| azar-2 | **-3.40** | -1.26 | 2.14 | +4.63 | 26 | 38 % de 13 | nada |
| azar-1 | **-4.89** | -2.08 | 2.81 | +4.63 | 33 | 19 % de 16 | corto GLD |
| cerebro | **-6.98** | -6.01 | 0.96 | +4.63 | 15 | 33 % de 6 | corto TSLA, corto MSFT, corto SPY |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +5.29 en 24 operaciones; las mismas cuentas sin obedecerla, US$ +1.49 en 29. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +8.44 en 38.

## Noticias de la última hora

Leyó 83 titulares; 2 tocan a los 14 activos.
- 09:31 · SPY
- 09:31 · SMH, NVDA, AMD

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| azar-3 | compra IWM a 267.49 | 09:45 | -4 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| tendencia | corto TSLA a 381.82 | 09:45 | +0 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| tendencia | corto MSFT a 462.40 | 09:45 | -9 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| tendencia | corto AAPL a 343.73 | 09:55 | +0 | – → – | recién abierta |
| tendencia-7t | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| giro | corto SPY a 734.97 | 09:45 | -16 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| giro | corto QQQ a 672.73 | 09:45 | -32 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| giro | compra NVDA a 138.45 | 09:45 | +61 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| tendencia-7s | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| giro-7s | corto NVDA a 138.31 | 09:50 | -72 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7s | corto NVDA a 138.31 | 09:50 | -72 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7s | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| tendencia-6-7s | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| giro-7t | corto NVDA a 138.31 | 09:50 | -72 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-1 | corto TSLA a 381.82 | 09:45 | +0 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| tendencia-1 | corto AAPL a 343.21 | 09:50 | -17 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| tendencia-4-7s | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| cerebro-7t | corto NVDA a 138.31 | 09:50 | -72 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7t | corto TLT a 79.68 | 09:55 | +0 | – → – | recién abierta |
| azar-1 | corto GLD a 328.24 | 09:55 | +0 | – → – | recién abierta |
| cerebro | corto TSLA a 381.82 | 09:45 | +0 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| cerebro | corto MSFT a 462.40 | 09:45 | -9 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| cerebro | corto SPY a 736.13 | 09:55 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 736.13 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 734.79 | 737.30 | la revisión lo aprueba | no |
| QQQ | 674.86 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 672.20 | 676.11 | no | no |
| IWM | 267.37 | → | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 267.24 | 267.97 | no | no |
| DIA | 503.02 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 502.57 | 503.78 | la revisión lo aprueba | no |
| XLK | 166.00 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 165.31 | 166.22 | no | no |
| SMH | 445.04 | → | ↓ | ↑ | ↓ | ↑ | ↓ | ↓ | 440.62 | 445.16 | no | la revisión lo aprueba |
| NVDA | 139.30 | ↓ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 137.76 | 139.46 | no | la revisión lo aprueba |
| AAPL | 343.78 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 342.71 | 347.99 | la revisión lo aprueba | no |
| MSFT | 462.80 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 461.63 | 466.99 | la revisión lo aprueba | no |
| AMD | 473.68 | → | → | ↑ | ↓ | → | ↓ | ↓ | 468.04 | 475.11 | no | no |
| TSLA | 381.81 | → | ↑ | ↑ | ↑ | → | ↓ | ↓ | 380.17 | 390.97 | no | no |
| GLD | 328.24 | ↓ | ↓ | ↓ | → | ↑ | ↓ | ↓ | 328.07 | 329.00 | no | no |
| TLT | 79.65 | ↓ | → | ↓ | ↓ | ↓ | → | ↓ | 79.65 | 79.86 | no | la revisión lo aprueba |
| FCX | 50.72 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 50.46 | 50.80 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 09:55 · **giro-7-7s** sale de NVDA a 139.24: US$ -2.44 tras costos, falló. El gráfico me desmintió: se devolvió 0.8 veces lo que se mueve en una hora.
- 09:55 · **tendencia-6-7s** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **tendencia-4-7s** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **cerebro-7s** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **tendencia-7s** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **cerebro-7t** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **tendencia-7t** vende en corto TLT a 79.68. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 5 min); está al 0 % entre el mínimo 79.65 y el máximo 79.86 de hoy.
- 09:55 · **azar-1** vende en corto GLD a 328.24. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (mes, semana, día, 15 min, 5 min), en contra 1 h; está al 18 % entre el mínimo 328.07 y el máximo 329.00 de hoy; ojo: vende pegado al mínimo de mes, día, 1 h, 15 min, 5 min sin romperlo.
- 09:55 · **cerebro** vende en corto SPY a 736.13. Razón: siempre dentro: va bajo su apertura. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra mes, día, 4 h, 1 h; está al 54 % entre el mínimo 734.79 y el máximo 737.30 de hoy.
- 09:55 · **cerebro** sale de QQQ a 674.74: US$ -1.07 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 09:55 · **tendencia** vende en corto AAPL a 343.73. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra mes, día, 4 h, 1 h; está al 20 % entre el mínimo 342.71 y el máximo 347.99 de hoy.
- 09:55 · **tendencia** sale de QQQ a 674.74: US$ -1.09 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 09:55 · **tendencia-1** seguimiento AAPL: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 09:50 · **giro-7-7s** vende en corto NVDA a 138.31. Razón: siempre dentro: va bajo su apertura. Revisión: 4 de 7 temporalidades a favor (mes, semana, 15 min, 5 min), en contra día, 4 h, 1 h; está al 42 % entre el mínimo 137.76 y el máximo 139.41 de hoy.
- 09:50 · **cerebro-7s** vende en corto NVDA a 138.31. Razón: siempre dentro: va bajo su apertura. Revisión: 4 de 7 temporalidades a favor (mes, semana, 15 min, 5 min), en contra día, 4 h, 1 h; está al 42 % entre el mínimo 137.76 y el máximo 139.41 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 3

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
| tendencia a la baja | SPY bajando, primera hora | 351 (1) | 952 | 33 % | +6.3 | +5.1 |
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
