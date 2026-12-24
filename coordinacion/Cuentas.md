# Las cuentas de PROBABLE · 24-12 10:15 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


28 cuentas, 40 movimientos hoy. 13 de 16 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +9.38 sobre 1.000). La que está más cerca de pasarlo es «ruptura» (le faltan US$ 0.32).

Ahora mismo: SPY subiendo, primera hora. Todas las cuentas activas juntas: US$ +86.64 antes de costos, US$ 8.38 de costos, **US$ +78.26** al final. Las que tiran una moneda van en promedio US$ -1.17.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.63** | +9.74 | 0.12 | +9.74 | 1 | – | compra SPY |
| tendencia | **+9.38** | +10.25 | 0.88 | +9.74 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| giro | **+9.32** | +9.87 | 0.55 | +9.74 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-7t | **+8.23** | +8.74 | 0.50 | +9.88 | 5 | 100 % de 2 | compra NVDA |
| tendencia-7t | **+7.47** | +8.36 | 0.89 | +9.88 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| giro-7t | **+7.27** | +7.82 | 0.55 | +9.88 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| giro-7s | **+6.51** | +7.06 | 0.55 | +9.60 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+5.96** | +6.30 | 0.34 | +9.88 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| tendencia-7s | **+5.64** | +6.53 | 0.89 | +9.60 | 12 | 60 % de 5 | compra IWM, compra SPY, compra NVDA |
| cerebro-7s | **+5.21** | +5.55 | 0.34 | +9.60 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| fuerza-2 | **+4.74** | +5.64 | 0.90 | +9.63 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| fuerza-7s | **+4.64** | +5.14 | 0.50 | +9.60 | 6 | 100 % de 3 | compra NVDA |
| fuerza | **+4.00** | +4.90 | 0.90 | +9.74 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| cerebro | **+0.85** | +1.17 | 0.32 | +9.74 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra AMD |
| azar-3 | **+0.59** | +1.90 | 1.32 | +9.74 | 16 | 57 % de 7 | compra AMD, corto IWM |
| rebote | **+0.00** | +0.00 | 0.00 | +9.74 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.74 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.88 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.88 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.88 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.60 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.60 | 0 | – | nada |
| ruptura-3 | **+0.00** | +0.00 | 0.00 | +1.51 | 0 | – | nada |
| ruptura | **-0.32** | -0.23 | 0.09 | +9.74 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +9.88 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +9.60 | 2 | 0 % de 1 | nada |
| azar-1 | **-1.19** | -0.11 | 1.08 | +9.74 | 13 | 0 % de 6 | compra AAPL |
| azar-2 | **-2.91** | -1.79 | 1.12 | +9.74 | 14 | 33 % de 6 | corto MSFT, corto SPY |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +28.61 en 11 operaciones; las mismas cuentas sin obedecerla, US$ +23.23 en 12. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +21.68 en 13.

## Noticias de la última hora

Leyó 25 titulares; 2 tocan a los 14 activos.
- 09:31 · NVDA
- 09:31 · SPY

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | compra IWM a 268.36 | 09:45 | +13 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra NVDA a 142.12 | 09:45 | +59 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +24 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +59 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +13 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra NVDA a 143.08 | 09:50 | -8 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +24 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -8 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +24 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -8 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +13 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra NVDA a 143.08 | 09:50 | -8 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +0 | – → – | recién abierta |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +0 | – → – | recién abierta |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | +0 | – → – | recién abierta |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | -14 | 0 → 0 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -15 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 738.63 | 09:45 | +16 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | +9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra AMD a 491.04 | 10:00 | -8 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | compra AMD a 488.72 | 09:50 | +39 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | corto IWM a 268.39 | 10:05 | -12 | 1 → 1 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| azar-1 | compra AAPL a 343.32 | 09:45 | +42 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-2 | corto MSFT a 463.90 | 09:55 | +1 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| azar-2 | corto SPY a 739.27 | 10:05 | -8 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.83 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 736.31 | 739.88 | la revisión lo aprueba | no |
| QQQ | 683.17 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 678.80 | 683.25 | la revisión lo aprueba | no |
| IWM | 268.70 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 266.73 | 268.70 | la revisión lo aprueba | no |
| DIA | 503.92 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 503.92 | la revisión lo aprueba | no |
| XLK | 168.24 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 166.86 | 168.25 | no | no |
| SMH | 454.15 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 449.62 | 454.33 | no | no |
| NVDA | 142.96 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 139.90 | 143.34 | no | no |
| AAPL | 344.75 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 342.67 | 344.84 | no | no |
| MSFT | 463.85 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 490.63 | → | → | ↑ | → | ↑ | ↑ | ↑ | 482.24 | 492.14 | la revisión lo aprueba | no |
| TSLA | 395.63 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↑ | 394.30 | 399.26 | la revisión lo aprueba | no |
| GLD | 333.90 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 332.51 | 334.01 | no | la revisión lo aprueba |
| TLT | 79.84 | ↓ | → | ↓ | ↓ | → | ↑ | → | 79.73 | 79.86 | no | no |
| FCX | 51.42 | ↓ | ↓ | → | ↑ | ↑ | ↑ | → | 51.34 | 51.75 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 10:15 · **fuerza-2** compra NVDA a 142.97. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 89 % entre el mínimo 139.90 y el máximo 143.34 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, 5 min sin romperlo.
- 10:15 · **fuerza-2** vende en corto FCX a 51.41. Razón: de los más débiles del día frente a SPY. Revisión: 2 de 7 temporalidades a favor (mes, semana), en contra 4 h, 1 h, 15 min; está al 19 % entre el mínimo 51.34 y el máximo 51.75 de hoy.
- 10:15 · **fuerza-2** vende en corto TSLA a 395.63. Razón: de los más débiles del día frente a SPY. Revisión: 0 de 7 temporalidades a favor (ninguna), en contra semana, día, 4 h, 1 h, 15 min, 5 min; está al 27 % entre el mínimo 394.30 y el máximo 399.26 de hoy.
- 10:15 · **azar-1** sale de IWM a 268.70: US$ -1.06 tras costos, falló. Moneda al aire.
- 10:10 · **azar-3** seguimiento IWM: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:10 · **azar-2** seguimiento SPY: voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:10 · **azar-1** seguimiento IWM: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:05 · **azar-3** vende en corto IWM a 268.39. Razón: moneda al aire. Revisión: 1 de 7 temporalidades a favor (semana), en contra 4 h, 1 h, 15 min, 5 min; está al 96 % entre el mínimo 266.73 y el máximo 268.36 de hoy.
- 10:05 · **azar-2** vende en corto SPY a 739.27. Razón: moneda al aire. Revisión: 1 de 7 temporalidades a favor (semana), en contra mes, día, 4 h, 1 h, 15 min, 5 min; está al 99 % entre el mínimo 736.31 y el máximo 739.34 de hoy.
- 10:05 · **fuerza** seguimiento MSFT: voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:05 · **fuerza** seguimiento TSLA: voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 10:00 · **ruptura-3** nace: hija de ruptura (stop 0.77, rvol 1.18).
- 10:00 · **cerebro-7s** compra NVDA a 142.83. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 84 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 10:00 · **fuerza-7s** compra NVDA a 142.83. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 84 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 10:00 · **cerebro-7t** compra NVDA a 142.83. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 84 % entre el mínimo 139.90 y el máximo 143.34 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 1

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|
| fuerza al alza | todas | 754 (1) | 2041 | 43 % | +13.1 | +11.8 |
| tendencia a la baja | SPY subiendo, primera hora | 201 (0) | 357 | 32 % | +15.6 | +11.4 |
| fuerza al alza | SPY subiendo, última hora y media | 39 (1) | 44 | 52 % | +3.3 | +8.5 |
| fuerza al alza | SPY subiendo, primera hora | 301 (0) | 503 | 41 % | +7.2 | +8.0 |
| giro a la baja | SPY subiendo, primera hora | 145 (0) | 218 | 41 % | +11.8 | +7.3 |
| giro a la baja | SPY plano, primera hora | 273 (0) | 516 | 37 % | +8.3 | +6.1 |
| ruptura a la baja | SPY subiendo, media sesión | 113 (0) | 162 | 21 % | +9.3 | +5.5 |
| fuerza a la baja | SPY subiendo, primera hora | 307 (0) | 464 | 44 % | +5.7 | +5.5 |
| tendencia a la baja | SPY bajando, primera hora | 350 (0) | 951 | 33 % | +6.4 | +5.1 |
| giro al alza | todas | 753 (1) | 4204 | 40 % | +5.6 | +4.9 |
| fuerza al alza | SPY bajando, primera hora | 261 (0) | 396 | 42 % | +3.0 | +4.7 |
| giro al alza | SPY bajando, primera hora | 147 (0) | 248 | 36 % | +4.4 | +4.6 |
| rebote a la baja | SPY plano, media sesión | 6 (0) | 7 | 29 % | -19.6 | -8.8 |
| tendencia a la baja | SPY plano, media sesión | 366 (0) | 723 | 32 % | -9.8 | -8.8 |
| rebote a la baja | SPY subiendo, última hora y media | 3 (0) | 4 | 25 % | -32.8 | -8.9 |
| fuerza a la baja | SPY bajando, primera hora | 262 (0) | 430 | 38 % | -12.8 | -9.7 |
| rebote a la baja | SPY subiendo, primera hora | 3 (0) | 4 | 0 % | -70.9 | -10.7 |
| rebote a la baja | SPY subiendo, media sesión | 18 (0) | 34 | 21 % | -20.8 | -10.7 |

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 2 sesiones.
