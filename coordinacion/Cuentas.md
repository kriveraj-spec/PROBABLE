# Las cuentas de PROBABLE · 23-12 14:30 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


19 cuentas, 22 movimientos hoy. 0 de 8 cuentas que ya operaron van sobre su break even. La mejor es «cerebro» (US$ -0.08 sobre 1.000). La que está más cerca de pasarlo es «cerebro» (le faltan US$ 0.08).

Ahora mismo: SPY subiendo, media sesión. Todas las cuentas activas juntas: US$ -1.22 antes de costos, US$ 1.16 de costos, **US$ -2.39** al final. Las que tiran una moneda van en promedio US$ -0.43.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| azar-2 | **+0.05** | +0.25 | 0.20 | -0.13 | 2 | – | corto NVDA, compra FCX |
| rebote | **+0.00** | +0.00 | 0.00 | -0.13 | 0 | – | nada |
| ruptura | **+0.00** | +0.00 | 0.00 | -0.13 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | -0.13 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +0.00 | 0 | – | nada |
| ruptura-7t | **+0.00** | +0.00 | 0.00 | +0.00 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +0.00 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +0.00 | 0 | – | nada |
| azar-1 | **-0.07** | +0.17 | 0.24 | -0.13 | 3 | 0 % de 1 | corto IWM |
| cerebro | **-0.08** | -0.04 | 0.04 | -0.13 | 1 | – | compra SPY |
| tendencia-7t | **-0.10** | +0.00 | 0.10 | +0.00 | 1 | – | compra NVDA |
| giro-7t | **-0.10** | +0.00 | 0.10 | +0.00 | 1 | – | compra NVDA |
| fuerza-7t | **-0.10** | +0.00 | 0.10 | +0.00 | 1 | – | compra NVDA |
| cerebro-7t | **-0.10** | +0.00 | 0.10 | +0.00 | 1 | – | compra NVDA |
| mantener-spy | **-0.25** | -0.13 | 0.12 | -0.13 | 1 | – | compra SPY |
| fuerza | **-0.30** | +0.00 | 0.30 | -0.13 | 3 | – | compra NVDA, corto MSFT, corto AAPL |
| tendencia | **-0.59** | -0.35 | 0.24 | -0.13 | 3 | – | compra NVDA, compra TSLA, compra GLD |
| giro | **-1.02** | -0.83 | 0.18 | -0.13 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| azar-3 | **-1.27** | -1.07 | 0.20 | -0.13 | 2 | – | corto TSLA, compra AMD |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ -0.40 en 0 operaciones; las mismas cuentas sin obedecerla, US$ -1.99 en 0.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 732.67 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 726.94 | 733.05 | no | no |
| QQQ | 674.71 | → | → | ↑ | ↑ | ↑ | ↑ | → | 666.41 | 675.04 | no | no |
| IWM | 266.48 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 264.62 | 266.67 | no | no |
| DIA | 499.42 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 497.19 | 499.79 | la revisión lo aprueba | no |
| XLK | 165.87 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 163.28 | 165.97 | no | no |
| SMH | 446.54 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 437.00 | 446.76 | no | no |
| NVDA | 138.75 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 133.70 | 139.62 | la revisión lo aprueba | no |
| AAPL | 342.93 | ↑ | → | → | ↑ | ↑ | ↑ | ↑ | 340.48 | 343.04 | no | no |
| MSFT | 458.99 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 454.71 | 460.21 | la revisión lo aprueba | no |
| AMD | 478.38 | → | → | ↑ | → | ↑ | ↑ | ↑ | 467.54 | 480.00 | la revisión lo aprueba | no |
| TSLA | 394.08 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↑ | 385.19 | 394.75 | no | no |
| GLD | 330.09 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | → | 326.64 | 330.54 | no | la revisión lo aprueba |
| TLT | 79.72 | ↓ | → | ↓ | ↓ | ↓ | → | → | 79.61 | 80.05 | no | la revisión lo aprueba |
| FCX | 51.20 | ↓ | ↓ | → | ↑ | ↑ | ↑ | → | 50.41 | 51.43 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 14:30 · **tendencia-1** nace: hija de tendencia (z 2.15, stop 1.39).
- 14:30 · **cerebro-7t** compra NVDA a 138.71. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana, 5 min; está al 85 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:30 · **fuerza-7t** compra NVDA a 138.71. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana, 5 min; está al 85 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:30 · **giro-7t** compra NVDA a 138.71. Razón: siempre dentro: va sobre su apertura. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana, 5 min; está al 85 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:30 · **tendencia-7t** compra NVDA a 138.71. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana, 5 min; está al 85 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:30 · **azar-3** compra AMD a 478.22. Razón: moneda al aire. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min); está al 87 % entre el mínimo 467.54 y el máximo 480.00 de hoy.
- 14:30 · **fuerza** vende en corto AAPL a 342.90. Razón: de los más débiles del día frente a SPY. Revisión: 0 de 7 temporalidades a favor (ninguna), en contra mes, 4 h, 1 h, 15 min, 5 min; está al 96 % entre el mínimo 340.48 y el máximo 343.04 de hoy.
- 14:30 · **fuerza** vende en corto MSFT a 458.95. Razón: de los más débiles del día frente a SPY. Revisión: 1 de 7 temporalidades a favor (semana), en contra mes, 4 h, 1 h, 15 min, 5 min; está al 78 % entre el mínimo 454.71 y el máximo 460.21 de hoy.
- 14:30 · **fuerza** compra NVDA a 138.71. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana, 5 min; está al 85 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:20 · **azar-3** vende en corto TSLA a 393.23. Razón: moneda al aire.
- 14:20 · **azar-2** compra FCX a 51.23. Razón: moneda al aire.
- 14:20 · **azar-1** sale de MSFT a 458.66: US$ -0.13 tras costos, acertó la dirección, pero el costo se la comió. Moneda al aire.
- 14:15 · **azar-2** vende en corto NVDA a 138.84. Razón: moneda al aire.
- 14:15 · **azar-1** vende en corto MSFT a 458.76. Razón: moneda al aire.
- 14:10 · **azar-1** vende en corto IWM a 266.50. Razón: moneda al aire.

## ¿Sus razones eran ciertas? (hoy)

- Acertó la dirección, pero el costo se la comió: 1

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 1 sesiones.
