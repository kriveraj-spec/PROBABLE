# Las cuentas de PROBABLE · 24-12 10:40 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


29 cuentas, 55 movimientos hoy. 12 de 17 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +7.03 sobre 1.000). La que está más cerca de pasarlo es «tendencia-4-7s» (le faltan US$ 0.27).

Ahora mismo: SPY subiendo, media sesión. Todas las cuentas activas juntas: US$ +61.37 antes de costos, US$ 8.94 de costos, **US$ +52.43** al final. Las que tiran una moneda van en promedio US$ -1.35.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+9.47** | +9.59 | 0.12 | +9.59 | 1 | – | compra SPY |
| tendencia | **+7.03** | +8.05 | 1.02 | +9.59 | 13 | 60 % de 5 | compra IWM, compra SPY, compra DIA |
| giro | **+7.02** | +7.57 | 0.55 | +9.59 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-7t | **+6.34** | +6.84 | 0.50 | +9.72 | 5 | 100 % de 2 | compra NVDA |
| tendencia-7t | **+5.18** | +6.17 | 0.99 | +9.72 | 12 | 60 % de 5 | compra IWM, compra SPY |
| giro-7t | **+4.99** | +5.53 | 0.55 | +9.72 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| fuerza-2 | **+4.78** | +5.68 | 0.90 | +9.48 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| giro-7s | **+4.23** | +4.78 | 0.55 | +9.44 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+4.02** | +4.36 | 0.34 | +9.72 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| tendencia-7s | **+3.35** | +4.34 | 0.99 | +9.44 | 13 | 50 % de 6 | compra IWM, compra SPY |
| cerebro-7s | **+3.27** | +3.61 | 0.34 | +9.44 | 4 | 100 % de 1 | compra SPY, compra NVDA |
| fuerza | **+2.93** | +3.84 | 0.90 | +9.59 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| fuerza-7s | **+2.75** | +3.25 | 0.50 | +9.44 | 6 | 100 % de 3 | compra NVDA |
| azar-3 | **+0.87** | +2.51 | 1.65 | +9.59 | 21 | 60 % de 10 | compra TSLA |
| rebote | **+0.00** | +0.00 | 0.00 | +9.59 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +9.59 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +9.72 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +9.72 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +9.72 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +9.44 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +9.44 | 0 | – | nada |
| ruptura-3 | **+0.00** | +0.00 | 0.00 | +1.35 | 0 | – | nada |
| tendencia-4-7s | **-0.27** | -0.19 | 0.08 | +0.01 | 2 | – | compra DIA, compra SPY |
| ruptura | **-0.32** | -0.23 | 0.09 | +9.59 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +9.72 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +9.44 | 2 | 0 % de 1 | nada |
| cerebro | **-2.23** | -1.77 | 0.46 | +9.59 | 7 | 50 % de 2 | compra SPY, compra NVDA, compra QQQ |
| azar-1 | **-2.38** | -1.27 | 1.12 | +9.59 | 14 | 0 % de 6 | compra AAPL, compra GLD |
| azar-2 | **-2.53** | -1.31 | 1.22 | +9.59 | 15 | 43 % de 7 | corto SPY |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +20.21 en 12 operaciones; las mismas cuentas sin obedecerla, US$ +14.43 en 14. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +13.28 en 14.

## Noticias de la última hora

Leyó 1 titulares; 0 tocan a los 14 activos.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | compra IWM a 268.36 | 09:45 | +8 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra DIA a 504.09 | 10:40 | +0 | – → – | recién abierta |
| giro | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +13 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +6 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra IWM a 268.36 | 09:45 | +8 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +13 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | -61 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +25 | 0 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +28 | 2 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -54 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +13 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | -61 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | +8 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +11 | 0 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -17 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra TSLA a 394.51 | 10:40 | +0 | – → – | recién abierta |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | -2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | compra SPY a 740.02 | 10:35 | -4 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra SPY a 738.63 | 09:45 | +15 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -44 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra QQQ a 682.90 | 10:35 | -7 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | compra AAPL a 343.32 | 09:45 | +30 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | compra GLD a 333.94 | 10:25 | -22 | 3 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| azar-2 | corto SPY a 739.27 | 10:05 | -6 | 1 → 1 | salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.71 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 736.31 | 740.14 | no | no |
| QQQ | 682.43 | → | → | ↑ | ↑ | ↑ | ↑ | → | 678.80 | 683.25 | no | no |
| IWM | 268.56 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 266.73 | 268.74 | no | no |
| DIA | 504.09 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 504.24 | no | no |
| XLK | 168.01 | → | → | ↑ | ↑ | ↑ | ↑ | → | 166.86 | 168.25 | no | no |
| SMH | 452.03 | → | ↓ | ↑ | → | ↑ | ↑ | ↓ | 449.62 | 454.33 | no | no |
| NVDA | 142.21 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 139.90 | 143.34 | la revisión lo aprueba | no |
| AAPL | 344.36 | ↑ | → | → | ↑ | ↑ | ↑ | → | 342.67 | 344.84 | la revisión lo aprueba | no |
| MSFT | 463.93 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 488.96 | → | → | ↑ | → | ↑ | ↑ | ↓ | 482.24 | 492.14 | no | no |
| TSLA | 394.65 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↓ | 394.30 | 399.26 | la revisión lo aprueba | no |
| GLD | 333.20 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | → | 332.51 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.78 | ↓ | → | ↓ | ↓ | ↓ | ↑ | → | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.26 | ↓ | ↓ | → | ↑ | ↑ | → | ↓ | 51.25 | 51.75 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 10:40 · **tendencia-7s** sale de NVDA a 142.16: US$ -2.34 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 10:40 · **tendencia-7t** sale de NVDA a 142.16: US$ -2.35 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 10:40 · **azar-3** compra TSLA a 394.51. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (semana, día, 4 h, 1 h, 15 min), en contra 5 min; está al 7 % entre el mínimo 394.30 y el máximo 399.26 de hoy.
- 10:40 · **azar-3** sale de DIA a 504.09: US$ +0.12 tras costos, acertó el mercado. Moneda al aire.
- 10:40 · **azar-3** sale de IWM a 268.50: US$ -0.23 tras costos, falló. Moneda al aire.
- 10:40 · **tendencia** compra DIA a 504.09. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 93 % entre el mínimo 502.13 y el máximo 504.24 de hoy; ojo: compra pegado al máximo de 4 h, 1 h, 15 min, 5 min, hoy sin romperlo.
- 10:40 · **tendencia** sale de NVDA a 142.16: US$ -0.11 tras costos, acertó la dirección, pero el costo se la comió. La tendencia se rompió (cruzó el VWAP o las medias).
- 10:40 · **azar-2** seguimiento SPY: salir: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:35 · **tendencia-4-7s** compra SPY a 740.02. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 98 % entre el mínimo 736.31 y el máximo 740.13 de hoy.
- 10:35 · **tendencia-4-7s** compra DIA a 504.20. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 100 % entre el mínimo 502.13 y el máximo 504.20 de hoy.
- 10:35 · **azar-3** sale de AMD a 490.62: US$ +1.09 tras costos, ganó porque se movió todo el mercado. Moneda al aire.
- 10:35 · **cerebro** compra QQQ a 682.90. Razón: siempre dentro: va sobre su apertura. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 95 % entre el mínimo 678.80 y el máximo 683.25 de hoy; ojo: compra pegado al máximo de día, 4 h, 1 h, 15 min, 5 min, hoy sin romperlo.
- 10:35 · **azar-3** seguimiento AMD: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4).
- 10:35 · **azar-2** seguimiento SPY: voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 10:30 · **tendencia-4-7s** nace: hija de tendencia-7s (z 0.46, stop 0.61).

## ¿Sus razones eran ciertas? (hoy)

- Falló: 5
- Acertó por su razón: 1
- Ganó porque se movió todo el mercado: 1
- Acertó la dirección, pero el costo se la comió: 1
- Acertó el mercado: 1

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
