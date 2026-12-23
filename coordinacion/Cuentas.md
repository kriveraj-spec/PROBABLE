# Las cuentas de PROBABLE · 23-12 15:30 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


27 cuentas, 74 movimientos hoy. 10 de 16 cuentas que ya operaron van sobre su break even. La mejor es «fuerza» (US$ +2.56 sobre 1.000). La que está más cerca de pasarlo es «fuerza-7s» (le faltan US$ 0.00).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +16.21 antes de costos, US$ 3.39 de costos, **US$ +12.82** al final. Las que tiran una moneda van en promedio US$ -1.36.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| fuerza | **+2.56** | +2.86 | 0.30 | +0.31 | 3 | – | compra NVDA, corto MSFT, corto AAPL |
| fuerza-7t | **+2.49** | +2.69 | 0.20 | +0.44 | 2 | – | compra NVDA, compra SMH |
| cerebro-7t | **+2.15** | +2.25 | 0.10 | +0.44 | 1 | – | compra NVDA |
| giro-7t | **+1.97** | +2.15 | 0.18 | +0.44 | 3 | – | compra NVDA, compra QQQ, compra SPY |
| giro | **+1.78** | +1.96 | 0.18 | +0.31 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| cerebro-7s | **+1.40** | +1.50 | 0.10 | +0.17 | 1 | – | compra NVDA |
| giro-7s | **+1.22** | +1.40 | 0.18 | +0.17 | 3 | – | compra NVDA, compra QQQ, compra SPY |
| tendencia | **+0.61** | +1.05 | 0.44 | +0.31 | 5 | 0 % de 1 | compra NVDA, compra GLD, compra SMH |
| tendencia-7t | **+0.29** | +0.74 | 0.45 | +0.44 | 5 | 0 % de 1 | compra NVDA, compra SMH, compra XLK |
| mantener-spy | **+0.20** | +0.31 | 0.12 | +0.31 | 1 | – | compra SPY |
| cerebro | **+0.07** | +0.10 | 0.04 | +0.31 | 1 | – | compra SPY |
| rebote | **+0.00** | +0.00 | 0.00 | +0.31 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +0.31 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +0.44 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +0.44 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +0.44 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +0.17 | 0 | – | nada |
| fuerza-7s | **+0.00** | +0.20 | 0.20 | +0.17 | 2 | – | compra NVDA, compra SMH |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +0.17 | 0 | – | nada |
| azar-3 | **-0.15** | +0.78 | 0.93 | +0.31 | 11 | 50 % de 4 | compra FCX, compra IWM, compra AAPL |
| fuerza-2 | **-0.30** | +0.00 | 0.30 | +0.20 | 3 | – | compra NVDA, corto AAPL, compra SMH |
| ruptura | **-0.32** | -0.23 | 0.09 | +0.31 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +0.44 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +0.17 | 2 | 0 % de 1 | nada |
| tendencia-7s | **-0.46** | -0.00 | 0.45 | +0.17 | 5 | 0 % de 1 | compra NVDA, compra SMH, compra XLK |
| azar-1 | **-1.47** | -0.59 | 0.89 | +0.31 | 10 | 0 % de 5 | nada |
| azar-2 | **-2.45** | -1.67 | 0.79 | +0.31 | 9 | 0 % de 3 | corto TLT, compra QQQ, corto AMD |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +6.58 en 2 operaciones; las mismas cuentas sin obedecerla, US$ +4.70 en 2. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +1.84 en 2.

## Noticias de la última hora

Leyó 5 titulares; 1 tocan a los 14 activos.
- 15:01 · MSFT

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| fuerza | compra NVDA a 138.71 | 14:30 | +71 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza | corto MSFT a 458.95 | 14:30 | -0 | 1 → 1 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | corto AAPL a 342.90 | 14:30 | +19 | 0 → 1 | reducir: solo 1 de 7 temporalidades siguen a favor (al entrar eran 0) |
| fuerza-7t | compra NVDA a 138.71 | 14:30 | +71 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-7t | compra SMH a 447.69 | 15:00 | +17 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7t | compra NVDA a 138.71 | 14:30 | +71 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7t | compra NVDA a 138.71 | 14:30 | +71 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7t | compra QQQ a 675.44 | 15:05 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 733.18 | 15:15 | -1 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro | compra SPY a 732.74 | 14:06 | +5 | None → 6 | mantener: 6 de 7 temporalidades siguen a favor |
| giro | compra QQQ a 674.82 | 14:06 | +11 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro | compra NVDA a 139.00 | 14:06 | +50 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| cerebro-7s | compra NVDA a 139.01 | 14:35 | +49 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7s | compra NVDA a 139.01 | 14:35 | +49 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7s | compra QQQ a 675.44 | 15:05 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 733.18 | 15:15 | -1 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| tendencia | compra NVDA a 139.00 | 14:06 | +50 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| tendencia | compra GLD a 330.21 | 14:06 | +21 | None → 3 | voltear: 4 de 7 temporalidades se pusieron en contra |
| tendencia | compra SMH a 449.14 | 15:15 | -15 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra NVDA a 138.71 | 14:30 | +71 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SMH a 449.14 | 15:15 | -15 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra XLK a 166.37 | 15:15 | -9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 732.74 | 14:06 | +5 | None → 6 | mantener: 6 de 7 temporalidades siguen a favor |
| fuerza-7s | compra NVDA a 139.74 | 15:00 | -3 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra SMH a 447.69 | 15:00 | +17 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | compra FCX a 51.24 | 15:00 | +5 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | compra IWM a 266.28 | 15:15 | +9 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| azar-3 | compra AAPL a 342.25 | 15:25 | +0 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| fuerza-2 | compra NVDA a 139.64 | 15:30 | +0 | – → – | recién abierta |
| fuerza-2 | corto AAPL a 342.25 | 15:30 | +0 | – → – | recién abierta |
| fuerza-2 | compra SMH a 448.29 | 15:30 | +0 | – → – | recién abierta |
| tendencia-7s | compra NVDA a 139.01 | 14:35 | +49 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SMH a 449.14 | 15:15 | -15 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra XLK a 166.37 | 15:15 | -9 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-2 | corto TLT a 79.75 | 15:00 | -5 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-2 | compra QQQ a 675.81 | 15:15 | -4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-2 | corto AMD a 482.10 | 15:25 | +22 | 0 → 0 | salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 733.12 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 726.94 | 733.28 | no | no |
| QQQ | 675.54 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 666.41 | 675.98 | no | no |
| IWM | 266.51 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 264.62 | 266.67 | no | no |
| DIA | 499.58 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 497.19 | 499.79 | no | no |
| XLK | 166.22 | → | → | ↑ | ↑ | ↑ | ↑ | ↑ | 163.28 | 166.37 | no | no |
| SMH | 448.47 | → | ↓ | ↑ | → | ↑ | ↑ | ↑ | 437.00 | 449.28 | no | no |
| NVDA | 139.69 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 133.70 | 140.18 | no | no |
| AAPL | 342.25 | ↑ | → | → | ↑ | ↑ | → | ↓ | 340.48 | 343.09 | no | no |
| MSFT | 458.98 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 454.71 | 460.21 | la revisión lo aprueba | no |
| AMD | 481.06 | → | → | ↑ | → | ↑ | ↑ | ↑ | 467.54 | 482.29 | no | no |
| TSLA | 392.84 | → | ↑ | ↑ | ↑ | ↑ | ↓ | ↓ | 385.19 | 394.87 | la revisión lo aprueba | no |
| GLD | 330.89 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 326.64 | 331.05 | no | la revisión lo aprueba |
| TLT | 79.79 | ↓ | → | ↓ | ↓ | ↓ | ↑ | ↑ | 79.61 | 80.05 | no | la revisión lo aprueba |
| FCX | 51.27 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 50.41 | 51.43 | la revisión lo aprueba | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 15:30 · **fuerza-2** compra SMH a 448.29. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min), en contra semana; está al 93 % entre el mínimo 437.00 y el máximo 449.28 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, hoy sin romperlo.
- 15:30 · **fuerza-2** vende en corto AAPL a 342.25. Razón: de los más débiles del día frente a SPY. Revisión: 1 de 7 temporalidades a favor (5 min), en contra mes, 4 h, 1 h; está al 68 % entre el mínimo 340.48 y el máximo 343.09 de hoy.
- 15:30 · **fuerza-2** compra NVDA a 139.64. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 93 % entre el mínimo 133.70 y el máximo 140.18 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, hoy sin romperlo.
- 15:30 · **ruptura-7s** sale de QQQ a 675.44: US$ -0.32 tras costos, falló. Volvió a meterse dentro: ruptura falsa.
- 15:30 · **ruptura-7t** sale de QQQ a 675.44: US$ -0.32 tras costos, falló. Volvió a meterse dentro: ruptura falsa.
- 15:30 · **ruptura** sale de QQQ a 675.44: US$ -0.32 tras costos, falló. Volvió a meterse dentro: ruptura falsa.
- 15:30 · **azar-3** seguimiento AAPL: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3).
- 15:30 · **azar-3** seguimiento IWM: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3).
- 15:30 · **azar-2** seguimiento AMD: salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 15:25 · **ruptura-7s** compra QQQ a 675.91. Razón: rompió el máximo del día 675.87 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 99 % entre el mínimo 666.41 y el máximo 675.98 de hoy.
- 15:25 · **ruptura-7t** compra QQQ a 675.91. Razón: rompió el máximo del día 675.87 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 99 % entre el mínimo 666.41 y el máximo 675.98 de hoy.
- 15:25 · **azar-3** compra AAPL a 342.25. Razón: moneda al aire. Revisión: 3 de 7 temporalidades a favor (mes, 4 h, 1 h), en contra 5 min; está al 67 % entre el mínimo 340.48 y el máximo 343.09 de hoy.
- 15:25 · **azar-3** sale de QQQ a 675.91: US$ +0.38 tras costos, acertó el mercado. Moneda al aire.
- 15:25 · **azar-2** vende en corto AMD a 482.10. Razón: moneda al aire. Revisión: 0 de 7 temporalidades a favor (ninguna), en contra día, 1 h, 15 min, 5 min; está al 99 % entre el mínimo 467.54 y el máximo 482.29 de hoy.
- 15:25 · **ruptura** compra QQQ a 675.91. Razón: rompió el máximo del día 675.87 con 1.7 veces el volumen normal. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min); está al 99 % entre el mínimo 666.41 y el máximo 675.98 de hoy.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 14
- Acertó la dirección, pero el costo se la comió: 2
- Acertó por su razón: 1
- Acertó el mercado: 1

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones (en vivo) | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|
| tendencia al alza | todas | 1 (1) | 1 | 0 % | -22.5 | -4.0 |
| tendencia al alza | SPY subiendo, media sesión | 1 (1) | 1 | 0 % | -22.5 | -4.0 |
| todas las operaciones | todas | 1 (1) | 1 | 0 % | -9.5 | -4.0 |
| todas las operaciones | la revisión aprueba | 1 (1) | 1 | 0 % | -9.5 | -4.0 |
| ruptura al alza | todas | 1 (1) | 1 | 0 % | -9.5 | -4.0 |
| ruptura al alza | SPY subiendo, última hora y media | 1 (1) | 1 | 0 % | -9.5 | -4.0 |

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 1 sesiones.
