# Las cuentas de PROBABLE · 24-12 11:10 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


30 cuentas, 78 movimientos hoy. 12 de 18 cuentas que ya operaron van sobre su break even. La mejor es «giro» (US$ +8.52 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.04).

Ahora mismo: SPY subiendo, media sesión. Todas las cuentas activas juntas: US$ +75.04 antes de costos, US$ 9.35 de costos, **US$ +65.67** al final. Las que tiran una moneda van en promedio US$ -2.26.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.32** | +9.44 | 0.12 | +9.44 | 1 | – | compra SPY |
| giro | **+8.52** | +9.07 | 0.55 | +9.44 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-7t | **+7.79** | +8.29 | 0.50 | +9.57 | 5 | 100 % de 2 | compra NVDA |
| tendencia | **+6.96** | +7.98 | 1.02 | +9.44 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| giro-7t | **+6.47** | +7.02 | 0.55 | +9.57 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-2 | **+6.09** | +6.99 | 0.90 | +9.33 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| giro-7s | **+5.71** | +6.26 | 0.55 | +9.29 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+5.41** | +5.75 | 0.34 | +9.57 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| tendencia-7t | **+4.95** | +5.99 | 1.03 | +9.57 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| fuerza | **+4.89** | +5.79 | 0.90 | +9.44 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| cerebro-7s | **+4.66** | +5.00 | 0.34 | +9.29 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| fuerza-7s | **+4.19** | +4.69 | 0.50 | +9.29 | 6 | 100 % de 3 | compra NVDA |
| tendencia-7s | **+3.14** | +4.19 | 1.05 | +9.29 | 15 | 57 % de 7 | compra IWM, compra SPY, compra DIA |
| azar-3 | **+0.19** | +2.22 | 2.03 | +9.44 | 26 | 46 % de 13 | nada |
| rebote | **+0.00** | +0.00 | 0.00 | +9.44 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.44 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.57 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.57 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.57 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.29 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.29 | 0 | – | nada |
| fuerza-5 | **+0.00** | +0.00 | 0.00 | -0.41 | 0 | – | nada |
| ruptura-3 | **-0.04** | +0.00 | 0.04 | +1.20 | 1 | – | compra DIA |
| ruptura | **-0.36** | -0.23 | 0.13 | +9.44 | 3 | 0 % de 1 | compra DIA |
| ruptura-7t | **-0.36** | -0.23 | 0.13 | +9.57 | 3 | 0 % de 1 | compra DIA |
| ruptura-7s | **-0.36** | -0.23 | 0.13 | +9.29 | 3 | 0 % de 1 | compra DIA |
| cerebro | **-0.75** | -0.29 | 0.46 | +9.44 | 7 | 50 % de 2 | compra SPY, compra NVDA, compra QQQ |
| tendencia-4-7s | **-1.24** | -1.00 | 0.23 | -0.14 | 4 | 0 % de 1 | compra DIA, compra SPY, corto FCX |
| azar-2 | **-3.15** | -1.69 | 1.46 | +9.44 | 18 | 38 % de 8 | compra MSFT, compra AMD |
| azar-1 | **-3.81** | -2.15 | 1.66 | +9.44 | 20 | 11 % de 9 | corto SMH, compra AAPL |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +24.26 en 12 operaciones; las mismas cuentas sin obedecerla, US$ +19.26 en 14. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +17.34 en 15.

## Noticias de la última hora

Leyó 9 titulares; 1 tocan a los 14 activos.
- 11:01 · NVDA

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| giro | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +43 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia | compra IWM a 268.36 | 09:45 | +1 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra DIA a 504.09 | 10:40 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -24 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +37 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +16 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -17 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -24 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +1 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +23 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -14 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +1 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura-3 | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura-7t | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| ruptura-7s | compra DIA a 504.26 | 10:45 | +1 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 738.63 | 09:45 | +13 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -7 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra QQQ a 682.90 | 10:35 | -4 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra SPY a 740.02 | 10:35 | -6 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-4-7s | corto FCX a 51.19 | 10:45 | -25 | 4 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-2 | compra MSFT a 464.04 | 10:50 | -6 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| azar-2 | compra AMD a 490.19 | 11:05 | -7 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| azar-1 | corto SMH a 451.96 | 10:45 | -18 | 2 → 1 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| azar-1 | compra AAPL a 344.46 | 11:10 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.58 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 736.31 | 740.14 | no | no |
| QQQ | 682.63 | → | → | ↑ | ↑ | ↑ | ↑ | → | 678.80 | 683.25 | no | no |
| IWM | 268.39 | → | ↓ | → | ↑ | ↑ | ↑ | ↓ | 266.73 | 268.74 | no | no |
| DIA | 504.30 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 504.33 | no | no |
| XLK | 168.02 | → | → | ↑ | ↑ | ↑ | ↑ | ↓ | 166.86 | 168.25 | no | no |
| SMH | 452.75 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 449.62 | 454.33 | la revisión lo aprueba | no |
| NVDA | 142.73 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 139.90 | 143.34 | la revisión lo aprueba | no |
| AAPL | 344.29 | ↑ | → | → | ↑ | ↑ | ↑ | ↓ | 342.67 | 345.07 | la revisión lo aprueba | no |
| MSFT | 463.76 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 489.85 | → | → | ↑ | → | ↑ | ↑ | ↑ | 482.24 | 492.14 | la revisión lo aprueba | no |
| TSLA | 394.16 | → | ↑ | ↑ | ↑ | ↑ | ↓ | ↓ | 393.08 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.84 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↓ | 332.51 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.82 | ↓ | → | ↓ | ↓ | ↓ | → | → | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.32 | ↓ | ↓ | → | ↑ | ↑ | → | → | 51.19 | 51.75 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 11:10 · **azar-1** compra AAPL a 344.46. Razón: moneda al aire. Revisión: 4 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min), en contra 5 min; está al 68 % entre el mínimo 342.67 y el máximo 345.07 de hoy.
- 11:10 · **azar-1** sale de AMD a 489.88: US$ -0.41 tras costos, falló. Moneda al aire.
- 11:10 · **azar-1** seguimiento SMH: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 11:05 · **azar-3** sale de SPY a 739.72: US$ -0.01 tras costos, acertó la dirección, pero el costo se la comió. Moneda al aire.
- 11:05 · **azar-3** sale de TSLA a 394.38: US$ -0.31 tras costos, falló. Moneda al aire.
- 11:05 · **azar-2** compra AMD a 490.19. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (día, 1 h, 15 min); está al 77 % entre el mínimo 482.24 y el máximo 492.14 de hoy.
- 11:05 · **azar-2** sale de SPY a 739.72: US$ -0.28 tras costos, falló. Moneda al aire.
- 11:05 · **azar-1** compra AMD a 490.19. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (día, 1 h, 15 min); está al 77 % entre el mínimo 482.24 y el máximo 492.14 de hoy.
- 11:00 · **fuerza-5** nace: hija de fuerza (stop 0.69, cada 9).
- 11:00 · **tendencia-4-7s** reduce a la mitad FCX a 51.33: US$ -0.56 tras costos, falló. Seguimiento: solo 2 de 7 temporalidades siguen a favor (al entrar eran 4).
- 11:00 · **azar-1** sale de GLD a 332.82: US$ -1.21 tras costos, falló. Moneda al aire.
- 11:00 · **tendencia-4-7s** seguimiento FCX: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 4).
- 11:00 · **fuerza-2** seguimiento FCX: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2).
- 10:55 · **azar-3** sale de AAPL a 344.96: US$ -0.46 tras costos, falló. Moneda al aire.
- 10:55 · **azar-1** no pudo GLD: sin precio fresco.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 11
- Acertó por su razón: 2
- Acertó la dirección, pero el costo se la comió: 2
- Acertó el mercado: 2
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
