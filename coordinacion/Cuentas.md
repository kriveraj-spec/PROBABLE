# Las cuentas de PROBABLE · 24-12 11:40 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


31 cuentas, 95 movimientos hoy. 12 de 18 cuentas que ya operaron van sobre su break even. La mejor es «giro» (US$ +7.43 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.19).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +62.78 antes de costos, US$ 9.83 de costos, **US$ +52.94** al final. Las que tiran una moneda van en promedio US$ -2.38.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.09** | +9.21 | 0.12 | +9.21 | 1 | – | compra SPY |
| giro | **+7.43** | +7.98 | 0.55 | +9.21 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| tendencia | **+6.93** | +7.95 | 1.02 | +9.21 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| fuerza-7t | **+6.73** | +7.28 | 0.55 | +9.34 | 6 | 100 % de 2 | compra NVDA, compra DIA |
| giro-7t | **+5.39** | +5.93 | 0.55 | +9.34 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-2 | **+5.06** | +5.96 | 0.90 | +9.10 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| tendencia-7t | **+4.92** | +5.95 | 1.03 | +9.34 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| giro-7s | **+4.63** | +5.18 | 0.55 | +9.07 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+3.94** | +4.32 | 0.38 | +9.34 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra QQQ |
| fuerza | **+3.57** | +4.47 | 0.90 | +9.21 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| cerebro-7s | **+3.18** | +3.57 | 0.38 | +9.07 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra QQQ |
| fuerza-7s | **+3.14** | +3.69 | 0.55 | +9.07 | 7 | 100 % de 3 | compra NVDA, compra DIA |
| tendencia-7s | **+3.02** | +4.08 | 1.05 | +9.07 | 15 | 57 % de 7 | compra IWM, compra SPY, compra DIA |
| azar-3 | **+0.57** | +2.84 | 2.27 | +9.21 | 29 | 46 % de 13 | compra TSLA, corto SMH, compra DIA |
| rebote | **+0.00** | +0.00 | 0.00 | +9.21 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.21 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.34 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.34 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.34 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.07 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.07 | 0 | – | nada |
| fuerza-5 | **+0.00** | +0.00 | 0.00 | -0.64 | 0 | – | nada |
| tendencia-6-7s | **+0.00** | +0.00 | 0.00 | -1.09 | 0 | – | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | +0.98 | 4 | 0 % de 2 | nada |
| ruptura | **-0.42** | -0.25 | 0.17 | +9.21 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +9.34 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +9.07 | 4 | 0 % de 2 | nada |
| tendencia-4-7s | **-1.72** | -1.44 | 0.28 | -0.36 | 5 | 0 % de 2 | compra DIA, compra SPY |
| cerebro | **-1.83** | -1.37 | 0.46 | +9.21 | 7 | 50 % de 2 | compra SPY, compra NVDA, compra QQQ |
| azar-1 | **-2.70** | -0.93 | 1.76 | +9.21 | 21 | 11 % de 9 | corto SMH, compra AAPL, corto FCX |
| azar-2 | **-5.02** | -3.36 | 1.66 | +9.21 | 20 | 30 % de 10 | nada |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +20.56 en 13 operaciones; las mismas cuentas sin obedecerla, US$ +15.68 en 15. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +13.55 en 16.

## Noticias de la última hora

Leyó 18 titulares; 1 tocan a los 14 activos.
- 11:01 · NVDA

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| giro | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +22 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia | compra IWM a 268.36 | 09:45 | +6 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra DIA a 504.09 | 10:40 | -0 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra DIA a 504.52 | 11:30 | -9 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -45 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +29 | 0 → 0 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +13 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -37 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +6 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | -4 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -45 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra QQQ a 683.31 | 11:15 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +15 | 0 → 0 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -24 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | compra QQQ a 683.31 | 11:15 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra DIA a 504.52 | 11:30 | -9 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +6 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | -4 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra TSLA a 394.63 | 11:15 | -4 | 5 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto SMH a 452.99 | 11:25 | +23 | 1 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 1) |
| azar-3 | compra DIA a 504.52 | 11:30 | -9 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | -2 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra SPY a 740.02 | 10:35 | -7 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra SPY a 738.63 | 09:45 | +12 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra QQQ a 682.90 | 10:35 | -10 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | corto SMH a 451.96 | 10:45 | +0 | 2 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2) |
| azar-1 | compra AAPL a 344.46 | 11:10 | +12 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | corto FCX a 51.31 | 11:25 | -5 | 2 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.53 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 736.31 | 740.42 | no | no |
| QQQ | 682.22 | → | → | ↑ | ↑ | ↑ | ↑ | ↓ | 678.80 | 683.45 | la revisión lo aprueba | no |
| IWM | 268.51 | → | ↓ | → | ↑ | ↑ | ↑ | → | 266.73 | 268.86 | no | no |
| DIA | 504.08 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↓ | 502.13 | 504.52 | no | no |
| XLK | 167.83 | → | → | ↑ | ↑ | ↑ | ↑ | ↓ | 166.86 | 168.25 | la revisión lo aprueba | no |
| SMH | 451.94 | → | ↓ | ↑ | → | ↑ | ↑ | ↓ | 449.62 | 454.33 | no | no |
| NVDA | 142.44 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 139.90 | 143.56 | la revisión lo aprueba | no |
| AAPL | 344.87 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 342.67 | 345.15 | no | no |
| MSFT | 464.27 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 486.25 | → | → | ↑ | → | ↑ | → | ↓ | 482.24 | 492.14 | no | no |
| TSLA | 394.49 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↑ | 393.08 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.60 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↓ | 332.51 | 334.10 | no | no |
| TLT | 79.74 | ↓ | → | ↓ | ↓ | ↓ | ↓ | ↓ | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.34 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 51.19 | 51.75 | la revisión lo aprueba | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 11:40 · **tendencia-7s** seguimiento IWM: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 11:40 · **tendencia-7t** seguimiento IWM: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 11:40 · **azar-3** seguimiento SMH: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 1).
- 11:40 · **azar-1** seguimiento SMH: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 2).
- 11:40 · **tendencia** seguimiento IWM: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 11:35 · **ruptura-3** sale de SPY a 740.22: US$ -0.08 tras costos, falló. Volvió a meterse dentro: ruptura falsa.
- 11:30 · **tendencia-6-7s** nace: hija de tendencia-7s (z 0.47, stop 0.76).
- 11:30 · **tendencia-4-7s** sale de FCX a 51.40: US$ -0.77 tras costos, falló. El gráfico me desmintió: 0.6 veces lo que se mueve en una hora, en contra.
- 11:30 · **fuerza-7s** compra DIA a 504.52. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.52 de hoy.
- 11:30 · **fuerza-7t** compra DIA a 504.52. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.52 de hoy.
- 11:30 · **azar-3** compra DIA a 504.52. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.52 de hoy.
- 11:30 · **tendencia-4-7s** seguimiento FCX: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 4).
- 11:30 · **fuerza-2** seguimiento FCX: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).
- 11:30 · **azar-3** seguimiento SMH: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 11:30 · **azar-1** seguimiento FCX: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 2).

## ¿Sus razones eran ciertas? (hoy)

- Falló: 19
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
