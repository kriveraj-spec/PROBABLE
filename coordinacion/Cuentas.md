# Las cuentas de PROBABLE · 24-12 10:55 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


29 cuentas, 69 movimientos hoy. 12 de 18 cuentas que ya operaron van sobre su break even. La mejor es «giro» (US$ +8.34 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.04).

Ahora mismo: SPY subiendo, media sesión. Todas las cuentas activas juntas: US$ +73.30 antes de costos, US$ 9.30 de costos, **US$ +63.95** al final. Las que tiran una moneda van en promedio US$ -1.90.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.72** | +9.84 | 0.12 | +9.84 | 1 | – | compra SPY |
| giro | **+8.34** | +8.89 | 0.55 | +9.84 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-7t | **+7.43** | +7.94 | 0.50 | +9.97 | 5 | 100 % de 2 | compra NVDA |
| tendencia | **+7.18** | +8.20 | 1.02 | +9.84 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| giro-7t | **+6.29** | +6.84 | 0.55 | +9.97 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-2 | **+5.78** | +6.68 | 0.90 | +9.73 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| giro-7s | **+5.54** | +6.09 | 0.55 | +9.70 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+5.20** | +5.54 | 0.34 | +9.97 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| tendencia-7t | **+5.17** | +6.21 | 1.03 | +9.97 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| fuerza | **+4.44** | +5.35 | 0.90 | +9.84 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| cerebro-7s | **+4.44** | +4.78 | 0.34 | +9.70 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| fuerza-7s | **+3.84** | +4.34 | 0.50 | +9.70 | 6 | 100 % de 3 | compra NVDA |
| tendencia-7s | **+3.31** | +4.37 | 1.05 | +9.70 | 15 | 57 % de 7 | compra IWM, compra SPY, compra DIA |
| azar-3 | **+0.07** | +1.96 | 1.89 | +9.84 | 24 | 55 % de 11 | compra TSLA, corto SPY |
| rebote | **+0.00** | +0.00 | 0.00 | +9.84 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.84 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.97 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.97 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.97 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.70 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.70 | 0 | – | nada |
| ruptura-3 | **-0.04** | +0.00 | 0.04 | +1.60 | 1 | – | compra DIA |
| ruptura | **-0.36** | -0.23 | 0.13 | +9.84 | 3 | 0 % de 1 | compra DIA |
| ruptura-7t | **-0.36** | -0.23 | 0.13 | +9.97 | 3 | 0 % de 1 | compra DIA |
| ruptura-7s | **-0.36** | -0.23 | 0.13 | +9.70 | 3 | 0 % de 1 | compra DIA |
| cerebro | **-0.93** | -0.47 | 0.46 | +9.84 | 7 | 50 % de 2 | compra SPY, compra NVDA, compra QQQ |
| tendencia-4-7s | **-0.96** | -0.77 | 0.18 | +0.26 | 3 | – | compra DIA, compra SPY, corto FCX |
| azar-2 | **-2.85** | -1.53 | 1.32 | +9.84 | 16 | 43 % de 7 | corto SPY, compra MSFT |
| azar-1 | **-2.92** | -1.60 | 1.32 | +9.84 | 16 | 14 % de 7 | compra GLD, corto SMH |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +23.73 en 12 operaciones; las mismas cuentas sin obedecerla, US$ +18.67 en 14. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +16.77 en 15.

## Noticias de la última hora

Leyó 1 titulares; 0 tocan a los 14 activos.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| giro | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +17 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +33 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia | compra IWM a 268.36 | 09:45 | +4 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra DIA a 504.09 | 10:40 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +17 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -34 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +37 | 0 → 1 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +18 | 2 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -26 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +17 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -34 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +4 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +23 | 0 → 1 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -15 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +4 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra TSLA a 394.51 | 10:40 | -9 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto SPY a 739.87 | 10:50 | -2 | 1 → 1 | salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| ruptura-3 | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura-7t | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura-7s | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 738.63 | 09:45 | +18 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra QQQ a 682.90 | 10:35 | -3 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra SPY a 740.02 | 10:35 | -0 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-4-7s | corto FCX a 51.19 | 10:45 | -23 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-2 | corto SPY a 739.27 | 10:05 | -10 | 1 → 1 | salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| azar-2 | compra MSFT a 464.04 | 10:50 | -4 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| azar-1 | compra GLD a 333.94 | 10:25 | -31 | 3 → 2 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| azar-1 | corto SMH a 451.96 | 10:45 | -16 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.98 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 736.31 | 740.14 | no | no |
| QQQ | 682.68 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 678.80 | 683.25 | no | no |
| IWM | 268.45 | → | ↓ | → | ↑ | ↑ | ↑ | → | 266.73 | 268.74 | no | no |
| DIA | 504.30 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 504.33 | la revisión lo aprueba | no |
| XLK | 168.11 | → | → | ↑ | ↑ | ↑ | ↑ | → | 166.86 | 168.25 | no | no |
| SMH | 452.70 | → | ↓ | ↑ | → | ↑ | ↑ | ↓ | 449.62 | 454.33 | no | no |
| NVDA | 142.59 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 139.90 | 143.34 | la revisión lo aprueba | no |
| AAPL | 344.95 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 342.67 | 345.07 | la revisión lo aprueba | no |
| MSFT | 463.85 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 489.74 | → | → | ↑ | → | ↑ | ↑ | → | 482.24 | 492.14 | no | no |
| TSLA | 394.17 | → | ↑ | ↑ | ↑ | ↑ | → | ↓ | 393.91 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.91 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↓ | 332.51 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.78 | ↓ | → | ↓ | ↓ | ↓ | ↑ | ↓ | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.31 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 51.19 | 51.75 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 10:55 · **azar-3** sale de AAPL a 344.96: US$ -0.46 tras costos, falló. Moneda al aire.
- 10:55 · **azar-1** no pudo GLD: sin precio fresco.
- 10:55 · **azar-3** seguimiento SPY: salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:55 · **azar-3** seguimiento AAPL: voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 10:50 · **azar-3** vende en corto SPY a 739.87. Razón: moneda al aire. Revisión: 1 de 7 temporalidades a favor (semana), en contra mes, día, 4 h, 1 h, 15 min, 5 min; está al 95 % entre el mínimo 736.31 y el máximo 740.14 de hoy.
- 10:50 · **azar-2** compra MSFT a 464.04. Razón: moneda al aire. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 54 % entre el mínimo 462.63 y el máximo 465.69 de hoy.
- 10:50 · **azar-1** sale de AAPL a 344.70: US$ +1.14 tras costos, acertó por su razón. Moneda al aire.
- 10:50 · **azar-3** seguimiento AAPL: salir: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 10:50 · **azar-1** seguimiento SMH: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2).
- 10:45 · **tendencia-4-7s** vende en corto FCX a 51.19. Razón: tendencia bajista: media rápida bajo la lenta y precio bajo el VWAP. Revisión: 4 de 7 temporalidades a favor (mes, semana, 15 min, 5 min), en contra 4 h, 1 h; está al 0 % entre el mínimo 51.19 y el máximo 51.75 de hoy.
- 10:45 · **ruptura-3** compra DIA a 504.26. Razón: rompió el máximo del día 504.24 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.26 de hoy.
- 10:45 · **ruptura-7s** compra DIA a 504.26. Razón: rompió el máximo del día 504.24 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.26 de hoy.
- 10:45 · **tendencia-7s** compra DIA a 504.26. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.26 de hoy.
- 10:45 · **tendencia-7s** reduce a la mitad IWM a 268.45: US$ +0.01 tras costos, acertó el mercado. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:45 · **ruptura-7t** compra DIA a 504.26. Razón: rompió el máximo del día 504.24 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.26 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 6
- Acertó por su razón: 2
- Acertó el mercado: 2
- Ganó porque se movió todo el mercado: 1
- Acertó la dirección, pero el costo se la comió: 1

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
