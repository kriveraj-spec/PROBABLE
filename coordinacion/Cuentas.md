# Las cuentas de PROBABLE · 23-12 15:45 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


27 cuentas, 78 movimientos hoy. 11 de 16 cuentas que ya operaron van sobre su break even. La mejor es «fuerza-7t» (US$ +2.58 sobre 1.000). La que está más cerca de pasarlo es «ruptura» (le faltan US$ 0.32).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +15.95 antes de costos, US$ 3.49 de costos, **US$ +12.45** al final. Las que tiran una moneda van en promedio US$ -1.21.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| fuerza-7t | **+2.58** | +2.78 | 0.20 | +1.02 | 2 | – | compra NVDA, compra SMH |
| giro-7t | **+2.05** | +2.23 | 0.18 | +1.02 | 3 | – | compra NVDA, compra QQQ, compra SPY |
| fuerza | **+2.04** | +2.34 | 0.30 | +0.89 | 3 | – | compra NVDA, corto MSFT, corto AAPL |
| giro | **+1.85** | +2.04 | 0.18 | +0.89 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| cerebro-7t | **+1.85** | +1.95 | 0.10 | +1.02 | 1 | – | compra NVDA |
| giro-7s | **+1.30** | +1.48 | 0.18 | +0.74 | 3 | – | compra NVDA, compra QQQ, compra SPY |
| cerebro-7s | **+1.10** | +1.20 | 0.10 | +0.74 | 1 | – | compra NVDA |
| mantener-spy | **+0.77** | +0.89 | 0.12 | +0.89 | 1 | – | compra SPY |
| azar-3 | **+0.70** | +1.67 | 0.97 | +0.89 | 12 | 60 % de 5 | compra FCX, compra AAPL |
| tendencia | **+0.69** | +1.13 | 0.44 | +0.89 | 5 | 0 % de 1 | compra NVDA, compra GLD, compra SMH |
| tendencia-7t | **+0.42** | +0.87 | 0.45 | +1.02 | 5 | 0 % de 1 | compra NVDA, compra SMH, compra XLK |
| cerebro | **+0.26** | +0.30 | 0.04 | +0.89 | 1 | – | compra SPY |
| fuerza-7s | **+0.04** | +0.29 | 0.25 | +0.74 | 3 | 100 % de 1 | compra NVDA, compra SMH |
| rebote | **+0.00** | +0.00 | 0.00 | +0.89 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +0.89 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +1.02 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +1.02 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +1.02 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +0.74 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +0.74 | 0 | – | nada |
| ruptura | **-0.32** | -0.23 | 0.09 | +0.89 | 2 | 0 % de 1 | nada |
| ruptura-7t | **-0.32** | -0.23 | 0.09 | +1.02 | 2 | 0 % de 1 | nada |
| ruptura-7s | **-0.32** | -0.23 | 0.09 | +0.74 | 2 | 0 % de 1 | nada |
| tendencia-7s | **-0.38** | +0.12 | 0.50 | +0.74 | 6 | 0 % de 2 | compra NVDA, compra SMH, compra XLK |
| fuerza-2 | **-0.39** | -0.09 | 0.30 | +0.78 | 3 | – | compra NVDA, corto AAPL, compra SMH |
| azar-1 | **-1.47** | -0.59 | 0.89 | +0.89 | 10 | 0 % de 5 | nada |
| azar-2 | **-2.85** | -1.97 | 0.89 | +0.89 | 10 | 25 % de 4 | corto TLT, compra QQQ |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +6.58 en 2 operaciones; las mismas cuentas sin obedecerla, US$ +4.52 en 2. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +1.74 en 4.

## Noticias de la última hora

Leyó 6 titulares; 1 tocan a los 14 activos.
- 15:01 · MSFT

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| fuerza-7t | compra NVDA a 138.71 | 14:30 | +47 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-7t | compra SMH a 447.69 | 15:00 | +15 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7t | compra NVDA a 138.71 | 14:30 | +47 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7t | compra QQQ a 675.44 | 15:05 | +0 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 733.18 | 15:15 | -2 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| fuerza | compra NVDA a 138.71 | 14:30 | +47 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza | corto MSFT a 458.95 | 14:30 | +6 | 1 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 1) |
| fuerza | corto AAPL a 342.90 | 14:30 | +18 | 0 → 1 | reducir: solo 1 de 7 temporalidades siguen a favor (al entrar eran 0) |
| giro | compra SPY a 732.74 | 14:06 | +4 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| giro | compra QQQ a 674.82 | 14:06 | +9 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| giro | compra NVDA a 139.00 | 14:06 | +26 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| cerebro-7t | compra NVDA a 138.71 | 14:30 | +47 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7s | compra NVDA a 139.01 | 14:35 | +25 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro-7s | compra QQQ a 675.44 | 15:05 | +0 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 733.18 | 15:15 | -2 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra NVDA a 139.01 | 14:35 | +25 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | compra FCX a 51.24 | 15:00 | +18 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-3 | compra AAPL a 342.25 | 15:25 | +1 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| tendencia | compra NVDA a 139.00 | 14:06 | +26 | None → 4 | mantener: 4 de 7 temporalidades siguen a favor |
| tendencia | compra GLD a 330.21 | 14:06 | +21 | None → 3 | voltear: 4 de 7 temporalidades se pusieron en contra |
| tendencia | compra SMH a 449.14 | 15:15 | -17 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra NVDA a 138.71 | 14:30 | +47 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra SMH a 449.14 | 15:15 | -17 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7t | compra XLK a 166.37 | 15:15 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro | compra SPY a 732.74 | 14:06 | +4 | None → 5 | mantener: 5 de 7 temporalidades siguen a favor |
| fuerza-7s | compra NVDA a 139.74 | 15:00 | -27 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | compra SMH a 447.69 | 15:00 | +15 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra NVDA a 139.01 | 14:35 | +25 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra SMH a 449.14 | 15:15 | -17 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra XLK a 166.37 | 15:15 | -16 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | compra NVDA a 139.64 | 15:30 | -20 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto AAPL a 342.25 | 15:30 | -1 | 1 → 1 | reducir: solo 1 de 7 temporalidades siguen a favor (al entrar eran 1) |
| fuerza-2 | compra SMH a 448.29 | 15:30 | +2 | 4 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-2 | corto TLT a 79.75 | 15:00 | -9 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-2 | compra QQQ a 675.81 | 15:15 | -6 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 733.00 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 726.94 | 733.39 | no | no |
| QQQ | 675.44 | → | → | ↑ | ↑ | ↑ | ↑ | → | 666.41 | 676.01 | no | no |
| IWM | 266.50 | → | ↓ | → | ↑ | ↑ | ↑ | ↑ | 264.62 | 266.82 | la revisión lo aprueba | no |
| DIA | 499.67 | ↑ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 497.19 | 499.79 | no | no |
| XLK | 166.09 | → | → | ↑ | ↑ | ↑ | ↑ | → | 163.28 | 166.38 | no | no |
| SMH | 448.38 | → | ↓ | ↑ | → | ↑ | ↑ | → | 437.00 | 449.28 | no | no |
| NVDA | 139.36 | ↓ | ↓ | ↑ | ↑ | ↑ | ↑ | ↓ | 133.70 | 140.18 | la revisión lo aprueba | no |
| AAPL | 342.29 | ↑ | → | → | ↑ | ↑ | → | ↓ | 340.48 | 343.09 | no | no |
| MSFT | 458.68 | ↑ | ↓ | → | ↑ | ↑ | → | ↓ | 454.71 | 460.21 | no | no |
| AMD | 481.23 | → | → | ↑ | → | ↑ | ↑ | ↑ | 467.54 | 482.29 | no | no |
| TSLA | 393.61 | → | ↑ | ↑ | ↑ | ↑ | ↓ | → | 385.19 | 394.87 | la revisión lo aprueba | no |
| GLD | 330.90 | ↓ | ↓ | ↓ | ↓ | ↑ | ↑ | ↑ | 326.64 | 331.50 | no | la revisión lo aprueba |
| TLT | 79.82 | ↓ | → | ↓ | ↓ | ↓ | ↑ | ↑ | 79.61 | 80.05 | no | la revisión lo aprueba |
| FCX | 51.34 | ↓ | ↓ | → | ↑ | ↑ | ↑ | ↑ | 50.41 | 51.43 | no | no |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 15:45 · **fuerza-7s** reduce a la mitad SMH a 448.81: US$ +0.32 tras costos, acertó el mercado. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **tendencia-7s** reduce a la mitad SMH a 448.81: US$ -0.22 tras costos, falló. Seguimiento: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **azar-3** sale de IWM a 266.59: US$ +0.30 tras costos, acertó el mercado. Moneda al aire.
- 15:45 · **fuerza-2** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **fuerza-7s** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **tendencia-7s** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **fuerza-7t** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **tendencia-7t** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:45 · **fuerza** seguimiento MSFT: reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 1).
- 15:45 · **tendencia** seguimiento SMH: reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 4).
- 15:40 · **azar-2** sale de AMD a 481.26: US$ +0.38 tras costos, acertó por su razón. Moneda al aire.
- 15:35 · **fuerza-2** seguimiento AAPL: reducir: solo 0 de 7 temporalidades siguen a favor (al entrar eran 1).
- 15:30 · **fuerza-2** compra SMH a 448.29. Razón: de los más fuertes del día frente a SPY. Revisión: 4 de 7 temporalidades a favor (día, 1 h, 15 min, 5 min), en contra semana; está al 93 % entre el mínimo 437.00 y el máximo 449.28 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, hoy sin romperlo.
- 15:30 · **fuerza-2** vende en corto AAPL a 342.25. Razón: de los más débiles del día frente a SPY. Revisión: 1 de 7 temporalidades a favor (5 min), en contra mes, 4 h, 1 h; está al 68 % entre el mínimo 340.48 y el máximo 343.09 de hoy.
- 15:30 · **fuerza-2** compra NVDA a 139.64. Razón: de los más fuertes del día frente a SPY. Revisión: 5 de 7 temporalidades a favor (día, 4 h, 1 h, 15 min, 5 min), en contra mes, semana; está al 93 % entre el mínimo 133.70 y el máximo 140.18 de hoy; ojo: compra pegado al máximo de 1 h, 15 min, hoy sin romperlo.

## ¿Sus razones eran ciertas? (hoy)

- Falló: 15
- Acertó el mercado: 3
- Acertó la dirección, pero el costo se la comió: 2
- Acertó por su razón: 2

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
