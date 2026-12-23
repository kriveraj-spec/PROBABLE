# Las cuentas de PROBABLE · 23-12 14:45 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


26 cuentas, 30 movimientos hoy. 5 de 11 cuentas que ya operaron van sobre su break even. La mejor es «tendencia-7t» (US$ +0.38 sobre 1.000). La que está más cerca de pasarlo es «tendencia» (le faltan US$ 0.04).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +1.68 antes de costos, US$ 1.46 de costos, **US$ +0.22** al final. Las que tiran una moneda van en promedio US$ -0.49.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| tendencia-7t | **+0.38** | +0.48 | 0.10 | +0.03 | 1 | – | compra NVDA |
| giro-7t | **+0.38** | +0.48 | 0.10 | +0.03 | 1 | – | compra NVDA |
| fuerza-7t | **+0.38** | +0.48 | 0.10 | +0.03 | 1 | – | compra NVDA |
| cerebro-7t | **+0.38** | +0.48 | 0.10 | +0.03 | 1 | – | compra NVDA |
| fuerza | **+0.29** | +0.59 | 0.30 | -0.10 | 3 | – | compra NVDA, corto MSFT, corto AAPL |
| rebote | **+0.00** | +0.00 | 0.00 | -0.10 | 0 | – | nada |
| ruptura | **+0.00** | +0.00 | 0.00 | -0.10 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | -0.10 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +0.03 | 0 | – | nada |
| ruptura-7t | **+0.00** | +0.00 | 0.00 | +0.03 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +0.03 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +0.03 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | -0.24 | 0 | – | nada |
| ruptura-7s | **+0.00** | +0.00 | 0.00 | -0.24 | 0 | – | nada |
| fuerza-7s | **+0.00** | +0.00 | 0.00 | -0.24 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | -0.24 | 0 | – | nada |
| tendencia | **-0.04** | +0.20 | 0.24 | -0.10 | 3 | – | compra NVDA, compra TSLA, compra GLD |
| cerebro | **-0.07** | -0.03 | 0.04 | -0.10 | 1 | – | compra SPY |
| mantener-spy | **-0.21** | -0.10 | 0.12 | -0.10 | 1 | – | compra SPY |
| azar-2 | **-0.31** | +0.09 | 0.40 | -0.10 | 4 | 0 % de 1 | corto NVDA, compra FCX |
| tendencia-7s | **-0.36** | -0.26 | 0.10 | -0.24 | 1 | – | compra NVDA |
| giro-7s | **-0.36** | -0.26 | 0.10 | -0.24 | 1 | – | compra NVDA |
| cerebro-7s | **-0.36** | -0.26 | 0.10 | -0.24 | 1 | – | compra NVDA |
| giro | **-0.40** | -0.22 | 0.18 | -0.10 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| azar-1 | **-0.56** | -0.18 | 0.39 | -0.10 | 5 | 0 % de 2 | compra AAPL |
| azar-3 | **-0.60** | -0.30 | 0.30 | -0.10 | 3 | 0 % de 1 | compra AMD |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +1.52 en 0 operaciones; las mismas cuentas sin obedecerla, US$ -0.22 en 0. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ -1.08 en 0.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia-7t | compra NVDA a 138.71 | 14:30 | +19 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7t | compra NVDA a 138.71 | 14:30 | +19 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-7t | compra NVDA a 138.71 | 14:30 | +19 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7t | compra NVDA a 138.71 | 14:30 | +19 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza | compra NVDA a 138.71 | 14:30 | +19 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza | corto MSFT a 458.95 | 14:30 | -2 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | corto AAPL a 342.90 | 14:30 | +2 | 0 → 0 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| tendencia | compra NVDA a 139.00 | 14:06 | -2 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| tendencia | compra TSLA a 393.85 | 14:06 | +13 | None → 6 | mantener: 6 de 7 temporalidades siguen a favor |
| tendencia | compra GLD a 330.21 | 14:06 | -0 | None → 3 | voltear: 4 de 7 temporalidades se pusieron en contra |
| cerebro | compra SPY a 732.74 | 14:06 | +0 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| azar-2 | corto NVDA a 138.84 | 14:15 | -9 | None → 2 | voltear: 4 de 7 temporalidades se pusieron en contra |
| azar-2 | compra FCX a 51.23 | 14:20 | +11 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| tendencia-7s | compra NVDA a 139.01 | 14:35 | -4 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7s | compra NVDA a 139.01 | 14:35 | -4 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7s | compra NVDA a 139.01 | 14:35 | -4 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro | compra SPY a 732.74 | 14:06 | +0 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro | compra QQQ a 674.82 | 14:06 | +2 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro | compra NVDA a 139.00 | 14:06 | -2 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| azar-1 | compra AAPL a 343.08 | 14:35 | -8 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra AMD a 478.22 | 14:30 | +24 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 732.75 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 726.94 | 733.05 | no | no |
| QQQ | 674.94 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 666.41 | 675.20 | no | no |
| IWM | 266.45 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 264.62 | 266.67 | la revisión lo aprueba | no |
| DIA | 499.61 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 497.19 | 499.79 | no | no |
| XLK | 165.97 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 163.28 | 166.00 | no | no |
| SMH | 447.20 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 437.00 | 447.26 | la revisión lo aprueba | no |
| NVDA | 138.97 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 133.70 | 139.62 | la revisión lo aprueba | no |
| AAPL | 342.81 | ↑ | → | → | ↑ | ↑ | ↑ | → | 340.48 | 343.09 | la revisión lo aprueba | no |
| MSFT | 459.04 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 454.71 | 460.21 | la revisión lo aprueba | no |
| AMD | 479.38 | → | → | ↑ | → | ↑ | ↑ | ↑ | 467.54 | 480.00 | no | no |
| TSLA | 394.36 | → | ↑ | ↑ | ↑ | ↑ | ↑ | ↑ | 385.19 | 394.87 | no | no |
| GLD | 330.20 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 326.64 | 330.54 | no | la revisión lo aprueba |
| TLT | 79.72 | ↓ | → | ↓ | ↓ | ↓ | → | ↓ | 79.61 | 80.05 | no | la revisión lo aprueba |
| FCX | 51.28 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 50.41 | 51.43 | la revisión lo aprueba | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 14:45 · **azar-2** sale de MSFT a 458.99: US$ -0.30 tras costos, falló. Moneda al aire.
- 14:45 · **fuerza** seguimiento AAPL: voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 14:40 · **azar-2** seguimiento MSFT: voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).
- 14:35 · **cerebro-7s** compra NVDA a 139.01. Razón: siempre dentro: va sobre su apertura. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana; está al 90 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:35 · **giro-7s** compra NVDA a 139.01. Razón: siempre dentro: va sobre su apertura. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana; está al 90 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:35 · **tendencia-7s** compra NVDA a 139.01. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 4 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min), en contra mes, semana; está al 90 % entre el mínimo 133.70 y el máximo 139.62 de hoy.
- 14:35 · **azar-3** sale de TSLA a 394.48: US$ -1.26 tras costos, falló. Moneda al aire.
- 14:35 · **azar-2** vende en corto MSFT a 458.85. Razón: moneda al aire. Revisión: 1 de 7 temporalidades a favor (semana), en contra mes, 4 h, 1 h, 15 min, 5 min; está al 75 % entre el mínimo 454.71 y el máximo 460.21 de hoy.
- 14:35 · **azar-1** compra AAPL a 343.08. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (mes, 4 h, 1 h, 15 min, 5 min); está al 100 % entre el mínimo 340.48 y el máximo 343.04 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, 5 min, hoy sin romperlo.
- 14:35 · **azar-1** sale de IWM a 266.45: US$ -0.03 tras costos, acertó la dirección, pero el costo se la comió. Moneda al aire.
- 14:35 · **azar-3** seguimiento TSLA: salir: 6 de 7 temporalidades se pusieron en contra.
- 14:35 · **azar-2** seguimiento NVDA: voltear: 4 de 7 temporalidades se pusieron en contra.
- 14:35 · **azar-1** seguimiento IWM: voltear: 4 de 7 temporalidades se pusieron en contra.
- 14:35 · **fuerza** seguimiento AAPL: salir: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 14:35 · **fuerza** seguimiento MSFT: voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1).

## ¿Sus razones eran ciertas? (hoy)

- Acertó la dirección, pero el costo se la comió: 2
- Falló: 2

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 1 sesiones.
