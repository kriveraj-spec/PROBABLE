# Las cuentas de PROBABLE · 24-12 10:25 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


28 cuentas, 43 movimientos hoy. 12 de 16 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +8.69 sobre 1.000). La que está más cerca de pasarlo es «cerebro» (le faltan US$ 0.16).

Ahora mismo: SPY subiendo, primera hora. Todas las cuentas activas juntas: US$ +79.27 antes de costos, US$ 8.38 de costos, **US$ +70.90** al final. Las que tiran una moneda van en promedio US$ -1.29.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.16** | +9.27 | 0.12 | +9.27 | 1 | – | compra SPY |
| tendencia | **+8.69** | +9.56 | 0.88 | +9.27 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| giro | **+8.46** | +9.01 | 0.55 | +9.27 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-7t | **+7.81** | +8.31 | 0.50 | +9.40 | 5 | 100 % de 2 | compra NVDA |
| tendencia-7t | **+6.78** | +7.67 | 0.89 | +9.40 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| giro-7t | **+6.41** | +6.96 | 0.55 | +9.40 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| giro-7s | **+5.65** | +6.20 | 0.55 | +9.13 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+5.38** | +5.72 | 0.34 | +9.40 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| tendencia-7s | **+4.95** | +5.84 | 0.89 | +9.13 | 12 | 60 % de 5 | compra IWM, compra SPY, compra NVDA |
| fuerza-2 | **+4.86** | +5.76 | 0.90 | +9.16 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| cerebro-7s | **+4.63** | +4.97 | 0.34 | +9.13 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| fuerza-7s | **+4.21** | +4.72 | 0.50 | +9.13 | 6 | 100 % de 3 | compra NVDA |
| fuerza | **+4.19** | +5.09 | 0.90 | +9.27 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| azar-3 | **+0.22** | +1.58 | 1.36 | +9.27 | 17 | 57 % de 7 | compra AMD, corto IWM, compra DIA |
| rebote | **+0.00** | +0.00 | 0.00 | +9.27 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.27 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.40 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.40 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.40 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.13 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.13 | 0 | – | nada |
| ruptura-3 | **+0.00** | +0.00 | 0.00 | +1.04 | 0 | – | nada |
| cerebro | **-0.16** | +0.15 | 0.32 | +9.27 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra AMD |
| ruptura | **-0.32** | -0.23 | 0.09 | +9.27 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +9.40 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +9.13 | 2 | 0 % de 1 | nada |
| azar-1 | **-1.67** | -0.55 | 1.12 | +9.27 | 14 | 0 % de 6 | compra AAPL, compra GLD |
| azar-2 | **-2.42** | -1.21 | 1.22 | +9.27 | 15 | 43 % de 7 | corto SPY |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +26.06 en 11 operaciones; las mismas cuentas sin obedecerla, US$ +20.86 en 12. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +19.12 en 13.

## Noticias de la última hora

Leyó 25 titulares; 2 tocan a los 14 activos.
- 09:31 · NVDA
- 09:31 · SPY

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | compra IWM a 268.36 | 09:45 | +10 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra NVDA a 142.12 | 09:45 | +46 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +14 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +46 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +10 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra NVDA a 143.08 | 09:50 | -21 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +14 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -21 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +14 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -21 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +10 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra NVDA a 143.08 | 09:50 | -21 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +5 | 0 → 0 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +11 | 2 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -13 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | -9 | 0 → 0 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -0 | 1 → 2 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra AMD a 488.72 | 09:50 | +21 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | corto IWM a 268.39 | 10:05 | -8 | 1 → 1 | salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| azar-3 | compra DIA a 503.78 | 10:25 | +0 | – → – | recién abierta |
| cerebro | compra SPY a 738.63 | 09:45 | +11 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra AMD a 491.04 | 10:00 | -26 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | compra AAPL a 343.32 | 09:45 | +32 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | compra GLD a 333.94 | 10:25 | +0 | – → – | recién abierta |
| azar-2 | corto SPY a 739.27 | 10:05 | -2 | 1 → 1 | salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.45 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 736.31 | 739.94 | no | no |
| QQQ | 682.47 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 678.80 | 683.25 | no | no |
| IWM | 268.61 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 266.73 | 268.74 | no | no |
| DIA | 503.78 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 504.00 | no | no |
| XLK | 168.01 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 166.86 | 168.25 | no | no |
| SMH | 452.95 | → | ↓ | ↑ | → | ↑ | ↑ | → | 449.62 | 454.33 | no | no |
| NVDA | 142.78 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 139.90 | 143.34 | la revisión lo aprueba | no |
| AAPL | 344.40 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 342.67 | 344.84 | la revisión lo aprueba | no |
| MSFT | 463.16 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 489.75 | → | → | ↑ | → | ↑ | ↑ | ↑ | 482.24 | 492.14 | la revisión lo aprueba | no |
| TSLA | 395.42 | → | ↑ | ↑ | ↑ | ↑ | ↑ | → | 394.30 | 399.26 | la revisión lo aprueba | no |
| GLD | 333.94 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 332.51 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.84 | ↓ | → | ↓ | ↓ | → | ↑ | ↑ | 79.73 | 79.86 | no | no |
| FCX | 51.35 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↓ | 51.34 | 51.75 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 10:25 · **azar-3** compra DIA a 503.78. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 88 % entre el mínimo 502.13 y el máximo 504.00 de hoy; ojo: compra pegado al máximo de 4 h, 1 h, 15 min, 5 min sin romperlo.
- 10:25 · **azar-2** sale de MSFT a 463.30: US$ +0.23 tras costos, acertó por su razón. Moneda al aire.
- 10:25 · **azar-1** compra GLD a 333.94. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (1 h, 15 min, 5 min), en contra mes, semana, día, 4 h; está al 90 % entre el mínimo 332.51 y el máximo 334.10 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, 5 min, hoy sin romperlo.
- 10:25 · **azar-3** seguimiento AMD: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:25 · **cerebro** seguimiento AMD: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:20 · **fuerza-2** seguimiento FCX: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 2).
- 10:20 · **fuerza-2** seguimiento TSLA: voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 10:20 · **azar-3** seguimiento IWM: salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:20 · **azar-3** seguimiento AMD: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:20 · **azar-2** seguimiento SPY: salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:20 · **cerebro** seguimiento AMD: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:15 · **fuerza-2** compra NVDA a 142.97. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 89 % entre el mínimo 139.90 y el máximo 143.34 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, 5 min sin romperlo.
- 10:15 · **fuerza-2** vende en corto FCX a 51.41. Razón: de los más débiles del día frente a SPY. Revisión: 2 de 7 temporalidades a favor (mes, semana), en contra 4 h, 1 h, 15 min; está al 19 % entre el mínimo 51.34 y el máximo 51.75 de hoy.
- 10:15 · **fuerza-2** vende en corto TSLA a 395.63. Razón: de los más débiles del día frente a SPY. Revisión: 0 de 7 temporalidades a favor (ninguna), en contra semana, día, 4 h, 1 h, 15 min, 5 min; está al 27 % entre el mínimo 394.30 y el máximo 399.26 de hoy.
- 10:15 · **azar-1** sale de IWM a 268.70: US$ -1.06 tras costos, falló. Moneda al aire.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 1
- Acertó por su razón: 1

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
