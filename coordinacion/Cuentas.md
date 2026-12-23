# Las cuentas de PROBABLE · 23-12 15:00 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


27 cuentas, 44 movimientos hoy. 10 de 12 cuentas que ya operaron van sobre su break even. La mejor es «fuerza» (US$ +2.61 sobre 1.000). La que está más cerca de pasarlo es «cerebro» (le faltan US$ 0.00).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +22.44 antes de costos, US$ 1.96 de costos, **US$ +20.48** al final. Las que tiran una moneda van en promedio US$ -1.56.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| fuerza | **+2.61** | +2.91 | 0.30 | +0.11 | 3 | – | compra NVDA, corto MSFT, corto AAPL |
| giro-7t | **+2.39** | +2.49 | 0.10 | +0.24 | 1 | – | compra NVDA |
| cerebro-7t | **+2.39** | +2.49 | 0.10 | +0.24 | 1 | – | compra NVDA |
| tendencia-7t | **+2.35** | +2.55 | 0.20 | +0.24 | 2 | – | compra NVDA, compra TSLA |
| fuerza-7t | **+2.29** | +2.49 | 0.20 | +0.24 | 2 | – | compra NVDA, compra SMH |
| tendencia | **+1.98** | +2.22 | 0.24 | +0.11 | 3 | – | compra NVDA, compra TSLA, compra GLD |
| giro | **+1.79** | +1.97 | 0.18 | +0.11 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| giro-7s | **+1.64** | +1.74 | 0.10 | -0.03 | 1 | – | compra NVDA |
| cerebro-7s | **+1.64** | +1.74 | 0.10 | -0.03 | 1 | – | compra NVDA |
| tendencia-7s | **+1.60** | +1.80 | 0.20 | -0.03 | 2 | – | compra NVDA, compra TSLA |
| rebote | **+0.00** | +0.00 | 0.00 | +0.11 | 0 | – | nada |
| ruptura | **+0.00** | +0.00 | 0.00 | +0.11 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +0.11 | 0 | – | nada |
| cerebro | **-0.00** | +0.04 | 0.04 | +0.11 | 1 | – | compra SPY |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +0.24 | 0 | – | nada |
| ruptura-7t | **+0.00** | +0.00 | 0.00 | +0.24 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +0.24 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +0.24 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | -0.03 | 0 | – | nada |
| ruptura-7s | **+0.00** | +0.00 | 0.00 | -0.03 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | -0.03 | 0 | – | nada |
| fuerza-2 | **+0.00** | +0.00 | 0.00 | +0.00 | 0 | – | nada |
| mantener-spy | **-0.01** | +0.11 | 0.12 | +0.11 | 1 | – | compra SPY |
| fuerza-7s | **-0.20** | +0.00 | 0.20 | -0.03 | 2 | – | compra NVDA, compra SMH |
| azar-3 | **-0.87** | -0.13 | 0.74 | +0.11 | 8 | 33 % de 3 | compra QQQ, compra FCX |
| azar-1 | **-1.20** | -0.51 | 0.69 | +0.11 | 8 | 0 % de 4 | nada |
| azar-2 | **-2.62** | -2.17 | 0.45 | +0.11 | 5 | 0 % de 1 | corto NVDA, compra FCX, corto TLT |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +9.42 en 0 operaciones; las mismas cuentas sin obedecerla, US$ +6.38 en 0. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +4.68 en 0.

## Noticias de la última hora

Leyó 53 titulares; 0 tocan a los 14 activos.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| fuerza | compra NVDA a 138.71 | 14:30 | +67 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza | corto MSFT a 458.95 | 14:30 | -1 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | corto AAPL a 342.90 | 14:30 | +16 | 0 → 1 | reducir: solo 1 de 7 temporalidades siguen a favor (al entrar eran 0) |
| giro-7t | compra NVDA a 138.71 | 14:30 | +67 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7t | compra NVDA a 138.71 | 14:30 | +67 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra NVDA a 138.71 | 14:30 | +67 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra TSLA a 393.87 | 14:55 | -3 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7t | compra NVDA a 138.71 | 14:30 | +67 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-7t | compra SMH a 447.69 | 15:00 | +0 | – → – | recién abierta |
| tendencia | compra NVDA a 139.00 | 14:06 | +46 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| tendencia | compra TSLA a 393.85 | 14:06 | -2 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| tendencia | compra GLD a 330.21 | 14:06 | +10 | None → 3 | voltear: 4 de 7 temporalidades se pusieron en contra |
| giro | compra SPY a 732.74 | 14:06 | +2 | None → 6 | mantener: 6 de 7 temporalidades siguen a favor |
| giro | compra QQQ a 674.82 | 14:06 | +4 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro | compra NVDA a 139.00 | 14:06 | +46 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro-7s | compra NVDA a 139.01 | 14:35 | +45 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7s | compra NVDA a 139.01 | 14:35 | +45 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra NVDA a 139.01 | 14:35 | +45 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra TSLA a 393.87 | 14:55 | -3 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 732.74 | 14:06 | +2 | None → 6 | mantener: 6 de 7 temporalidades siguen a favor |
| fuerza-7s | compra NVDA a 139.74 | 15:00 | +0 | – → – | recién abierta |
| fuerza-7s | compra SMH a 447.69 | 15:00 | +0 | – → – | recién abierta |
| azar-3 | compra QQQ a 674.98 | 14:55 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | compra FCX a 51.24 | 15:00 | +0 | – → – | recién abierta |
| azar-2 | corto NVDA a 138.84 | 14:15 | -58 | None → 2 | voltear: 5 de 7 temporalidades se pusieron en contra |
| azar-2 | compra FCX a 51.23 | 14:20 | +4 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| azar-2 | corto TLT a 79.75 | 15:00 | +0 | – → – | recién abierta |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 732.86 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 726.94 | 733.05 | no | no |
| QQQ | 675.12 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 666.41 | 675.20 | no | no |
| IWM | 266.33 | → | ↓ | → | ↑ | ↑ | ↑ | ↓ | 264.62 | 266.67 | no | no |
| DIA | 499.49 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 497.19 | 499.79 | no | no |
| XLK | 166.08 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 163.28 | 166.08 | la revisión lo aprueba | no |
| SMH | 447.54 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 437.00 | 447.62 | la revisión lo aprueba | no |
| NVDA | 139.64 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 133.70 | 139.75 | la revisión lo aprueba | no |
| AAPL | 342.35 | ↑ | → | → | ↑ | ↑ | → | ↓ | 340.48 | 343.09 | no | no |
| MSFT | 459.00 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 454.71 | 460.21 | la revisión lo aprueba | no |
| AMD | 479.79 | → | → | ↑ | → | ↑ | ↑ | ↑ | 467.54 | 480.00 | no | no |
| TSLA | 393.75 | → | ↑ | ↑ | ↑ | ↑ | → | ↓ | 385.19 | 394.87 | la revisión lo aprueba | no |
| GLD | 330.54 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 326.64 | 330.59 | no | la revisión lo aprueba |
| TLT | 79.75 | ↓ | → | ↓ | ↓ | ↓ | → | → | 79.61 | 80.05 | no | la revisión lo aprueba |
| FCX | 51.24 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 50.41 | 51.43 | la revisión lo aprueba | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 15:00 · **fuerza-2** nace: hija de fuerza (stop 1.46, cada 9).
- 15:00 · **fuerza-7s** compra SMH a 447.69. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min), en contra semana; está al 99 % entre el mínimo 437.00 y el máximo 447.62 de hoy.
- 15:00 · **fuerza-7s** compra NVDA a 139.74. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 98 % entre el mínimo 133.70 y el máximo 139.75 de hoy.
- 15:00 · **fuerza-7t** compra SMH a 447.69. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min), en contra semana; está al 99 % entre el mínimo 437.00 y el máximo 447.62 de hoy.
- 15:00 · **azar-3** compra FCX a 51.24. Razón: moneda al aire. Revisión: 4 de 7 temporalidades a favor (4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 82 % entre el mínimo 50.41 y el máximo 51.43 de hoy.
- 15:00 · **azar-3** sale de MSFT a 459.06: US$ -0.40 tras costos, falló. Moneda al aire.
- 15:00 · **azar-3** sale de AMD a 479.75: US$ +0.87 tras costos, acertó por su razón. Moneda al aire.
- 15:00 · **azar-2** vende en corto TLT a 79.75. Razón: moneda al aire. Revisión: 4 de 7 temporalidades a favor (mes, día, 4 h, 1 h); está al 33 % entre el mínimo 79.61 y el máximo 80.05 de hoy.
- 15:00 · **azar-1** sale de FCX a 51.24: US$ -0.27 tras costos, falló. Moneda al aire.
- 15:00 · **azar-2** seguimiento NVDA: voltear: 5 de 7 temporalidades se pusieron en contra.
- 15:00 · **fuerza** seguimiento AAPL: reducir: solo 1 de 7 temporalidades siguen a favor (al entrar eran 0).
- 14:55 · **tendencia-7s** compra TSLA a 393.87. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (semana, día, 4 h, 1 h, 15 min), en contra 5 min; está al 89 % entre el mínimo 385.19 y el máximo 394.87 de hoy.
- 14:55 · **tendencia-7t** compra TSLA a 393.87. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP. Revisión: 5 de 7 temporalidades a favor (semana, día, 4 h, 1 h, 15 min), en contra 5 min; está al 89 % entre el mínimo 385.19 y el máximo 394.87 de hoy.
- 14:55 · **azar-3** compra QQQ a 674.98. Razón: moneda al aire. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 97 % entre el mínimo 666.41 y el máximo 675.20 de hoy; ojo: compra pegado al máximo de día, 1 h, 15 min, hoy sin romperlo.
- 14:55 · **azar-1** sale de AAPL a 342.48: US$ -0.78 tras costos, falló. Moneda al aire.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 5
- Acertó la dirección, pero el costo se la comió: 2
- Acertó por su razón: 1

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 1 sesiones.
