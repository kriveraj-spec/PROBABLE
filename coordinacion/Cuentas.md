# Las cuentas de PROBABLE · 28-12 09:45 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


32 cuentas, 11 movimientos hoy. 12 de 21 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +6.27 sobre 1.000). La que está más cerca de pasarlo es «tendencia-1» (le faltan US$ 0.10).

Ahora mismo: SPY bajando, primera hora. Todas las cuentas activas juntas: US$ +41.56 antes de costos, US$ 14.41 de costos, **US$ +27.13** al final. Las que tiran una moneda van en promedio US$ -0.74.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| tendencia | **+6.27** | +7.66 | 1.39 | +3.04 | 19 | 62 % de 8 | corto TSLA, corto MSFT, corto QQQ |
| azar-3 | **+6.02** | +8.78 | 2.76 | +3.04 | 35 | 47 % de 17 | compra IWM |
| tendencia-7t | **+4.50** | +5.67 | 1.16 | +3.17 | 16 | 62 % de 8 | nada |
| giro-7s | **+4.33** | +5.26 | 0.93 | +2.90 | 17 | 60 % de 10 | nada |
| fuerza-7t | **+4.27** | +4.96 | 0.69 | +3.17 | 8 | 50 % de 4 | nada |
| fuerza-2 | **+3.91** | +5.11 | 1.20 | +2.93 | 12 | 67 % de 6 | nada |
| fuerza-7s | **+3.72** | +4.61 | 0.89 | +2.90 | 13 | 50 % de 8 | nada |
| giro | **+3.52** | +4.43 | 0.91 | +3.04 | 15 | 67 % de 6 | corto SPY, corto QQQ, compra NVDA |
| mantener-spy | **+2.93** | +3.04 | 0.12 | +3.04 | 1 | – | compra SPY |
| tendencia-7s | **+2.82** | +3.98 | 1.16 | +2.90 | 18 | 60 % de 10 | nada |
| cerebro-7s | **+2.78** | +3.55 | 0.77 | +2.90 | 13 | 38 % de 8 | nada |
| giro-7t | **+1.68** | +2.41 | 0.73 | +3.17 | 12 | 67 % de 6 | nada |
| cerebro-7t | **+0.04** | +0.61 | 0.57 | +3.17 | 8 | 50 % de 4 | nada |
| fuerza | **+0.03** | +1.23 | 1.20 | +3.04 | 12 | 50 % de 6 | nada |
| rebote | **+0.00** | +0.00 | 0.00 | +3.04 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +3.04 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +3.17 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +3.17 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +2.90 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +2.90 | 0 | – | nada |
| giro-7-7s | **+0.00** | +0.00 | 0.00 | -6.69 | 0 | – | nada |
| tendencia-1 | **-0.10** | +0.00 | 0.10 | +3.17 | 1 | – | corto TSLA |
| tendencia-6-7s | **-0.18** | -0.08 | 0.09 | -7.20 | 2 | 0 % de 1 | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | -5.14 | 4 | 0 % de 2 | nada |
| ruptura | **-0.42** | -0.25 | 0.17 | +3.04 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +3.17 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +2.90 | 4 | 0 % de 2 | nada |
| fuerza-5 | **-1.36** | -0.76 | 0.60 | -6.74 | 6 | 67 % de 3 | nada |
| tendencia-4-7s | **-1.90** | -1.44 | 0.46 | -6.47 | 9 | 20 % de 5 | nada |
| azar-2 | **-3.40** | -1.26 | 2.14 | +3.04 | 26 | 38 % de 13 | nada |
| azar-1 | **-4.84** | -2.08 | 2.76 | +3.04 | 32 | 19 % de 16 | nada |
| cerebro | **-5.75** | -4.87 | 0.88 | +3.04 | 13 | 40 % de 5 | corto TSLA, corto MSFT, corto QQQ |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +10.07 en 24 operaciones; las mismas cuentas sin obedecerla, US$ +3.65 en 27. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +13.23 en 38.

## Noticias de la última hora

Leyó 83 titulares; 2 tocan a los 14 activos.
- 09:31 · SPY
- 09:31 · SMH, NVDA, AMD

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | corto TSLA a 381.82 | 09:45 | +0 | – → – | recién abierta |
| tendencia | corto MSFT a 462.40 | 09:45 | +0 | – → – | recién abierta |
| tendencia | corto QQQ a 672.73 | 09:45 | +0 | – → – | recién abierta |
| azar-3 | compra IWM a 267.49 | 09:45 | +0 | – → – | recién abierta |
| giro | corto SPY a 734.97 | 09:45 | +0 | – → – | recién abierta |
| giro | corto QQQ a 672.73 | 09:45 | +0 | – → – | recién abierta |
| giro | compra NVDA a 138.45 | 09:45 | +0 | – → – | recién abierta |
| tendencia-1 | corto TSLA a 381.82 | 09:45 | +0 | – → – | recién abierta |
| cerebro | corto TSLA a 381.82 | 09:45 | +0 | – → – | recién abierta |
| cerebro | corto MSFT a 462.40 | 09:45 | +0 | – → – | recién abierta |
| cerebro | corto QQQ a 672.73 | 09:45 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 734.87 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 734.79 | 737.30 | la revisión lo aprueba | no |
| QQQ | 672.60 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 672.20 | 676.11 | no | no |
| IWM | 267.45 | → | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 267.24 | 267.97 | no | no |
| DIA | 502.57 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 502.57 | 503.78 | la revisión lo aprueba | no |
| XLK | 165.49 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 165.31 | 166.22 | no | no |
| SMH | 443.50 | → | ↓ | ↑ | ↓ | ↑ | ↓ | ↓ | 440.62 | 443.70 | no | la revisión lo aprueba |
| NVDA | 138.66 | ↓ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 137.76 | 139.41 | no | la revisión lo aprueba |
| AAPL | 343.30 | ↑ | → | ↑ | ↑ | ↑ | ↓ | ↓ | 343.30 | 347.99 | la revisión lo aprueba | no |
| MSFT | 462.04 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 461.84 | 466.99 | la revisión lo aprueba | no |
| AMD | 470.04 | → | → | ↑ | ↓ | → | ↓ | ↓ | 468.04 | 475.11 | no | no |
| TSLA | 380.95 | → | ↑ | ↑ | ↑ | → | ↓ | ↓ | 380.17 | 390.97 | no | no |
| GLD | 328.64 | ↓ | ↓ | ↓ | → | ↑ | ↓ | ↓ | 328.11 | 329.00 | no | no |
| TLT | 79.80 | ↓ | → | ↓ | ↓ | ↓ | → | ↑ | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 50.77 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 50.46 | 50.77 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 09:45 · **tendencia-1** vende en corto TSLA a 381.82. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra semana, día, 4 h; está al 7 % entre el mínimo 380.17 y el máximo 390.97 de hoy.
- 09:45 · **azar-3** compra IWM a 267.49. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (día, 4 h, 1 h), en contra semana, 15 min, 5 min; está al 30 % entre el mínimo 267.24 y el máximo 267.97 de hoy.
- 09:45 · **cerebro** vende en corto QQQ a 672.73. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra día, 4 h, 1 h; está al 10 % entre el mínimo 672.20 y el máximo 676.11 de hoy.
- 09:45 · **cerebro** vende en corto MSFT a 462.40. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 3 de 7 temporalidades a favor (semana, 15 min, 5 min), en contra mes, día, 4 h, 1 h; está al 4 % entre el mínimo 461.84 y el máximo 466.99 de hoy.
- 09:45 · **cerebro** vende en corto TSLA a 381.82. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra semana, día, 4 h; está al 7 % entre el mínimo 380.17 y el máximo 390.97 de hoy.
- 09:45 · **giro** compra NVDA a 138.45. Razón: siempre dentro: va sobre su apertura. Revisión: 3 de 7 temporalidades a favor (día, 4 h, 1 h), en contra mes, semana, 15 min, 5 min; está al 54 % entre el mínimo 137.76 y el máximo 139.41 de hoy.
- 09:45 · **giro** vende en corto QQQ a 672.73. Razón: siempre dentro: va bajo su apertura. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra día, 4 h, 1 h; está al 10 % entre el mínimo 672.20 y el máximo 676.11 de hoy.
- 09:45 · **giro** vende en corto SPY a 734.97. Razón: siempre dentro: va bajo su apertura. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra mes, día, 4 h, 1 h; está al 3 % entre el mínimo 734.79 y el máximo 737.30 de hoy.
- 09:45 · **tendencia** vende en corto QQQ a 672.73. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra día, 4 h, 1 h; está al 10 % entre el mínimo 672.20 y el máximo 676.11 de hoy.
- 09:45 · **tendencia** vende en corto MSFT a 462.40. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 3 de 7 temporalidades a favor (semana, 15 min, 5 min), en contra mes, día, 4 h, 1 h; está al 4 % entre el mínimo 461.84 y el máximo 466.99 de hoy.
- 09:45 · **tendencia** vende en corto TSLA a 381.82. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 2 de 7 temporalidades a favor (15 min, 5 min), en contra semana, día, 4 h; está al 7 % entre el mínimo 380.17 y el máximo 390.97 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Aún no se cierra ninguna operación.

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
| tendencia a la baja | SPY bajando, primera hora | 350 (0) | 951 | 33 % | +6.4 | +5.1 |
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
