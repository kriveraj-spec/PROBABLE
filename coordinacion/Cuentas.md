# Las cuentas de PROBABLE · 24-12 09:50 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


27 cuentas, 24 movimientos hoy. 13 de 16 cuentas que ya operaron van sobre su break even. La mejor es «giro» (US$ +8.31 sobre 1.000). La que está más cerca de pasarlo es «ruptura» (le faltan US$ 0.32).

Ahora mismo: SPY subiendo, primera hora. Todas las cuentas activas juntas: US$ +77.08 antes de costos, US$ 7.18 de costos, **US$ +69.91** al final. Las que tiran una moneda van en promedio US$ -1.38.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| giro | **+8.31** | +8.85 | 0.55 | +7.83 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| tendencia | **+8.02** | +8.89 | 0.88 | +7.83 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| fuerza-7t | **+8.00** | +8.41 | 0.40 | +7.96 | 4 | 100 % de 2 | nada |
| mantener-spy | **+7.71** | +7.83 | 0.12 | +7.83 | 1 | – | compra SPY |
| giro-7t | **+6.25** | +6.80 | 0.55 | +7.96 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| tendencia-7t | **+6.11** | +7.00 | 0.89 | +7.96 | 11 | 75 % de 4 | compra IWM, compra SPY, compra NVDA |
| giro-7s | **+5.50** | +6.05 | 0.55 | +7.68 | 9 | 100 % de 3 | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+5.10** | +5.34 | 0.24 | +7.96 | 3 | 100 % de 1 | compra SPY |
| fuerza-2 | **+5.04** | +5.64 | 0.60 | +7.72 | 6 | 67 % de 3 | nada |
| fuerza | **+4.99** | +5.59 | 0.60 | +7.83 | 6 | 67 % de 3 | nada |
| fuerza-7s | **+4.41** | +4.81 | 0.40 | +7.68 | 5 | 100 % de 3 | nada |
| cerebro-7s | **+4.34** | +4.58 | 0.24 | +7.68 | 3 | 100 % de 1 | compra SPY |
| tendencia-7s | **+4.28** | +5.17 | 0.89 | +7.68 | 12 | 60 % de 5 | compra IWM, compra SPY, compra NVDA |
| cerebro | **+0.52** | +0.64 | 0.12 | +7.83 | 3 | 100 % de 1 | compra SPY |
| rebote | **+0.00** | +0.00 | 0.00 | +7.83 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +7.83 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +7.96 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +7.96 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +7.96 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +7.68 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +7.68 | 0 | – | nada |
| azar-3 | **-0.12** | +1.15 | 1.27 | +7.83 | 15 | 57 % de 7 | compra AMD |
| ruptura | **-0.32** | -0.23 | 0.09 | +7.83 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +7.96 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +7.68 | 2 | 0 % de 1 | nada |
| azar-1 | **-1.53** | -0.50 | 1.03 | +7.83 | 12 | 0 % de 5 | compra AAPL, corto IWM |
| azar-2 | **-2.50** | -1.52 | 0.98 | +7.83 | 12 | 33 % de 6 | nada |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +25.14 en 11 operaciones; las mismas cuentas sin obedecerla, US$ +21.52 en 12. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +18.21 en 13.

## Noticias de la última hora

Leyó 154 titulares; 3 tocan a los 14 activos.
- 09:31 · NVDA
- 09:31 · SPY
- 09:03 · FCX

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| giro | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra QQQ a 681.55 | 09:45 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro | compra NVDA a 142.12 | 09:45 | +75 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia | compra IWM a 268.36 | 09:45 | -16 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra NVDA a 142.12 | 09:45 | +75 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7t | compra QQQ a 681.55 | 09:45 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra NVDA a 143.08 | 09:50 | +0 | – → – | recién abierta |
| tendencia-7t | compra IWM a 268.36 | 09:45 | -16 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7t | compra NVDA a 143.08 | 09:50 | +0 | – → – | recién abierta |
| giro-7s | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | compra QQQ a 681.55 | 09:45 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra NVDA a 143.08 | 09:50 | +0 | – → – | recién abierta |
| cerebro-7t | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra IWM a 268.36 | 09:45 | -16 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia-7s | compra NVDA a 143.08 | 09:50 | +0 | – → – | recién abierta |
| cerebro | compra SPY a 738.63 | 09:45 | -2 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| azar-3 | compra AMD a 488.72 | 09:50 | +0 | – → – | recién abierta |
| azar-1 | compra AAPL a 343.32 | 09:45 | +0 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-1 | corto IWM a 267.92 | 09:50 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 738.45 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 736.31 | 739.05 | no | no |
| QQQ | 681.82 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 678.80 | 682.23 | no | no |
| IWM | 267.92 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 266.73 | 268.36 | la revisión lo aprueba | no |
| DIA | 503.29 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 502.13 | 503.29 | no | no |
| XLK | 167.94 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 166.86 | 167.98 | la revisión lo aprueba | no |
| SMH | 453.29 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 449.62 | 453.29 | la revisión lo aprueba | no |
| NVDA | 143.19 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 139.90 | 143.34 | la revisión lo aprueba | no |
| AAPL | 343.33 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 342.67 | 343.81 | la revisión lo aprueba | no |
| MSFT | 463.82 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 463.31 | 465.69 | la revisión lo aprueba | no |
| AMD | 489.04 | → | → | ↑ | → | ↑ | ↑ | ↑ | 482.24 | 489.39 | la revisión lo aprueba | no |
| TSLA | 395.02 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↑ | 394.30 | 399.26 | la revisión lo aprueba | no |
| GLD | 333.02 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 332.51 | 333.08 | no | la revisión lo aprueba |
| TLT | 79.74 | ↓ | → | ↓ | ↓ | → | → | ↓ | 79.73 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.53 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 51.35 | 51.75 | la revisión lo aprueba | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 09:50 · **giro-7s** compra NVDA a 143.08. Razón: siempre dentro: va sobre su apertura. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 96 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 09:50 · **tendencia-7s** compra NVDA a 143.08. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 96 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 09:50 · **giro-7t** compra NVDA a 143.08. Razón: siempre dentro: va sobre su apertura. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 96 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 09:50 · **tendencia-7t** compra NVDA a 143.08. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 96 % entre el mínimo 139.90 y el máximo 143.34 de hoy.
- 09:50 · **azar-3** compra AMD a 488.72. Razón: moneda al aire. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min); está al 95 % entre el mínimo 482.24 y el máximo 489.39 de hoy.
- 09:50 · **azar-1** vende en corto IWM a 267.92. Razón: moneda al aire. Revisión: 1 de 7 temporalidades a favor (semana), en contra 4 h, 1 h, 15 min, 5 min; está al 73 % entre el mínimo 266.73 y el máximo 268.36 de hoy.
- 09:45 · **cerebro-7s** compra SPY a 738.63. Razón: siempre dentro: va sobre su apertura. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 84 % entre el mínimo 736.31 y el máximo 739.05 de hoy.
- 09:45 · **giro-7s** compra QQQ a 681.55. Razón: siempre dentro: va sobre su apertura. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 94 % entre el mínimo 678.80 y el máximo 682.23 de hoy.
- 09:45 · **giro-7s** compra SPY a 738.63. Razón: siempre dentro: va sobre su apertura. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 84 % entre el mínimo 736.31 y el máximo 739.05 de hoy.
- 09:45 · **tendencia-7s** no pudo DIA: sin precio fresco.
- 09:45 · **tendencia-7s** compra SPY a 738.63. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 84 % entre el mínimo 736.31 y el máximo 739.05 de hoy.
- 09:45 · **tendencia-7s** compra IWM a 268.36. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 4 de 7 temporalidades a favor (4 h, 1 h, 15 min, 5 min), en contra semana; está al 95 % entre el mínimo 266.73 y el máximo 268.29 de hoy.
- 09:45 · **cerebro-7t** compra SPY a 738.63. Razón: siempre dentro: va sobre su apertura. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 84 % entre el mínimo 736.31 y el máximo 739.05 de hoy.
- 09:45 · **giro-7t** compra QQQ a 681.55. Razón: siempre dentro: va sobre su apertura. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 94 % entre el mínimo 678.80 y el máximo 682.23 de hoy.
- 09:45 · **giro-7t** compra SPY a 738.63. Razón: siempre dentro: va sobre su apertura. Revisión: 6 de 7 temporalidades a favor (mes, día, 4 h, 1 h, 15 min, 5 min), en contra semana; está al 84 % entre el mínimo 736.31 y el máximo 739.05 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Aún no se cierra ninguna operación.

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
