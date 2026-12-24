# Las cuentas de PROBABLE · 24-12 11:50 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


31 cuentas, 106 movimientos hoy. 12 de 19 cuentas que ya operaron van sobre su break even. La mejor es «giro» (US$ +6.89 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.19).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +56.56 antes de costos, US$ 10.33 de costos, **US$ +46.22** al final. Las que tiran una moneda van en promedio US$ -2.69.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+8.96** | +9.08 | 0.12 | +9.08 | 1 | – | compra SPY |
| giro | **+6.89** | +7.44 | 0.55 | +9.08 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| tendencia | **+6.63** | +7.65 | 1.02 | +9.08 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| fuerza-7t | **+6.28** | +6.83 | 0.55 | +9.21 | 6 | 100 % de 2 | compra NVDA, compra DIA |
| giro-7t | **+4.86** | +5.40 | 0.55 | +9.21 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-2 | **+4.66** | +5.56 | 0.90 | +8.97 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| tendencia-7t | **+4.62** | +5.66 | 1.03 | +9.21 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| giro-7s | **+3.99** | +4.61 | 0.62 | +8.93 | 11 | 80 % de 5 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+3.41** | +3.79 | 0.38 | +9.21 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra QQQ |
| fuerza | **+3.05** | +3.95 | 0.90 | +9.08 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| tendencia-7s | **+2.85** | +3.91 | 1.05 | +8.93 | 15 | 57 % de 7 | compra IWM, compra SPY, compra DIA |
| fuerza-7s | **+2.63** | +3.23 | 0.60 | +8.93 | 8 | 75 % de 4 | compra NVDA, compra DIA |
| cerebro-7s | **+2.54** | +3.00 | 0.46 | +8.93 | 7 | 33 % de 3 | compra SPY, compra NVDA, compra QQQ |
| azar-3 | **+0.16** | +2.43 | 2.27 | +9.08 | 29 | 46 % de 13 | compra TSLA, corto SMH, compra DIA |
| rebote | **+0.00** | +0.00 | 0.00 | +9.08 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.08 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.21 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.21 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.21 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +8.93 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +8.93 | 0 | – | nada |
| tendencia-6-7s | **+0.00** | +0.00 | 0.00 | -1.23 | 0 | – | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | +0.85 | 4 | 0 % de 2 | nada |
| ruptura | **-0.42** | -0.25 | 0.17 | +9.08 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +9.21 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +8.93 | 4 | 0 % de 2 | nada |
| fuerza-5 | **-0.61** | -0.31 | 0.30 | -0.77 | 3 | – | corto TSLA, corto FCX, compra NVDA |
| tendencia-4-7s | **-1.77** | -1.49 | 0.28 | -0.49 | 5 | 0 % de 2 | compra DIA, compra SPY |
| cerebro | **-2.36** | -1.90 | 0.46 | +9.08 | 7 | 50 % de 2 | compra SPY, compra NVDA, compra QQQ |
| azar-1 | **-3.10** | -1.14 | 1.96 | +9.08 | 23 | 18 % de 11 | corto SMH |
| azar-2 | **-5.12** | -3.36 | 1.75 | +9.08 | 21 | 30 % de 10 | compra NVDA |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +18.75 en 13 operaciones; las mismas cuentas sin obedecerla, US$ +13.79 en 15. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +11.59 en 21.

## Noticias de la última hora

Leyó 18 titulares; 1 tocan a los 14 activos.
- 11:01 · NVDA

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| giro | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +5 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +13 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia | compra IWM a 268.36 | 09:45 | -0 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra DIA a 504.09 | 10:40 | -7 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra DIA a 504.52 | 11:30 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +5 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -54 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +32 | 0 → 0 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +18 | 2 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -46 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | -0 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | -10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +5 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -54 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra QQQ a 683.31 | 11:15 | -20 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +18 | 0 → 0 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -27 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | -0 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | -10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra DIA a 504.52 | 11:30 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra QQQ a 683.31 | 11:15 | -20 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra TSLA a 394.63 | 11:15 | -7 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto SMH a 452.99 | 11:25 | +21 | 1 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 1) |
| azar-3 | compra DIA a 504.52 | 11:30 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-5 | corto TSLA a 394.29 | 11:45 | -2 | 0 → 0 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-5 | corto FCX a 51.30 | 11:45 | -3 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| fuerza-5 | compra NVDA a 142.28 | 11:45 | +3 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | -9 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra SPY a 740.02 | 10:35 | -8 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra SPY a 738.63 | 09:45 | +10 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -36 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra QQQ a 682.90 | 10:35 | -14 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | corto SMH a 451.96 | 10:45 | -2 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| azar-2 | compra NVDA a 142.28 | 11:50 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.39 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 736.31 | 740.42 | no | no |
| QQQ | 681.92 | → | → | ↑ | ↑ | ↑ | → | ↓ | 678.80 | 683.45 | no | no |
| IWM | 268.35 | → | ↓ | → | ↑ | ↑ | ↑ | ↓ | 266.73 | 268.86 | no | no |
| DIA | 503.73 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↓ | 502.13 | 504.52 | la revisión lo aprueba | no |
| XLK | 167.88 | → | → | ↑ | ↑ | ↑ | → | ↓ | 166.86 | 168.25 | no | no |
| SMH | 452.04 | → | ↓ | ↑ | → | ↑ | → | ↓ | 449.62 | 454.33 | no | no |
| NVDA | 142.31 | ↓ | ↓ | ↑ | ↑ | ↑ | → | ↓ | 139.90 | 143.56 | no | no |
| AAPL | 344.70 | ↑ | → | → | ↑ | ↑ | ↑ | → | 342.67 | 345.15 | la revisión lo aprueba | no |
| MSFT | 464.38 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 486.71 | → | → | ↑ | → | ↑ | → | ↓ | 482.24 | 492.14 | no | no |
| TSLA | 394.36 | → | ↑ | ↑ | ↑ | ↑ | → | → | 393.08 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.45 | ↓ | ↓ | ↓ | ↓ | ↑ | → | ↓ | 332.35 | 334.10 | no | no |
| TLT | 79.75 | ↓ | → | ↓ | ↓ | ↓ | ↓ | ↓ | 79.72 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.31 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 51.19 | 51.75 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 11:50 · **azar-2** compra NVDA a 142.28. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (día, 4 h, 1 h), en contra mes, semana, 5 min; está al 66 % entre el mínimo 139.90 y el máximo 143.56 de hoy.
- 11:50 · **fuerza-5** seguimiento NVDA: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3).
- 11:50 · **fuerza-5** seguimiento TSLA: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 11:50 · **fuerza-2** seguimiento FCX: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2).
- 11:45 · **fuerza-5** compra NVDA a 142.28. Razón: de los más fuertes del día frente a SPY. Revisión: 3 de 7 temporalidades a favor (día, 4 h, 1 h), en contra mes, semana, 5 min; está al 64 % entre el mínimo 139.90 y el máximo 143.56 de hoy.
- 11:45 · **fuerza-5** vende en corto FCX a 51.30. Razón: de los más débiles del día frente a SPY. Revisión: 3 de 7 temporalidades a favor (mes, semana, 15 min), en contra 4 h, 1 h; está al 22 % entre el mínimo 51.19 y el máximo 51.75 de hoy.
- 11:45 · **fuerza-5** vende en corto TSLA a 394.29. Razón: de los más débiles del día frente a SPY. Revisión: 0 de 7 temporalidades a favor (ninguna), en contra semana, día, 4 h, 1 h, 5 min; está al 23 % entre el mínimo 393.08 y el máximo 399.26 de hoy.
- 11:45 · **cerebro-7s** reduce a la mitad QQQ a 681.82: US$ -0.41 tras costos, falló. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).
- 11:45 · **cerebro-7s** reduce a la mitad NVDA a 142.28: US$ -0.75 tras costos, falló. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).
- 11:45 · **fuerza-7s** reduce a la mitad NVDA a 142.28: US$ -0.75 tras costos, falló. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).
- 11:45 · **giro-7s** reduce a la mitad NVDA a 142.28: US$ -1.04 tras costos, falló. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).
- 11:45 · **giro-7s** reduce a la mitad QQQ a 681.82: US$ +0.02 tras costos, acertó el mercado. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).
- 11:45 · **azar-1** sale de FCX a 51.30: US$ -0.07 tras costos, acertó la dirección, pero el costo se la comió. Moneda al aire.
- 11:45 · **azar-1** sale de AAPL a 344.80: US$ +0.13 tras costos, acertó por su razón. Moneda al aire.
- 11:45 · **fuerza-2** seguimiento NVDA: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5).

## ¿Sus razones eran ciertas? (hoy)

- Falló: 23
- Acertó por su razón: 3
- Acertó la dirección, pero el costo se la comió: 3
- Acertó el mercado: 3
- Ganó porque se movió todo el mercado: 1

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
