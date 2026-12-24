# Las cuentas de PROBABLE · 24-12 12:50 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


32 cuentas, 142 movimientos hoy. 12 de 20 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +6.50 sobre 1.000). La que está más cerca de pasarlo es «tendencia-6-7s» (le faltan US$ 0.07).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +43.50 antes de costos, US$ 11.65 de costos, **US$ +31.85** al final. Las que tiran una moneda van en promedio US$ -1.38.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+8.66** | +8.78 | 0.12 | +8.78 | 1 | – | compra SPY |
| tendencia | **+6.50** | +7.60 | 1.10 | +8.78 | 15 | 57 % de 7 | compra DIA |
| azar-3 | **+4.70** | +7.17 | 2.47 | +8.78 | 31 | 43 % de 14 | corto SMH, compra DIA, corto NVDA |
| fuerza-7t | **+4.57** | +5.12 | 0.55 | +8.91 | 6 | 100 % de 2 | compra NVDA, compra DIA |
| tendencia-7t | **+4.49** | +5.61 | 1.12 | +8.91 | 15 | 57 % de 7 | compra DIA |
| giro-7s | **+4.30** | +5.14 | 0.84 | +8.63 | 15 | 50 % de 8 | compra SPY, corto NVDA |
| fuerza-2 | **+4.30** | +5.20 | 0.90 | +8.67 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| giro | **+3.73** | +4.42 | 0.69 | +8.78 | 11 | 60 % de 5 | compra SPY |
| fuerza-7s | **+3.65** | +4.45 | 0.80 | +8.63 | 11 | 50 % de 6 | compra DIA, corto NVDA |
| cerebro-7s | **+2.98** | +3.63 | 0.66 | +8.63 | 10 | 20 % de 5 | compra SPY, compra QQQ, corto NVDA |
| tendencia-7s | **+2.80** | +3.92 | 1.12 | +8.63 | 17 | 56 % de 9 | compra DIA |
| giro-7t | **+1.71** | +2.40 | 0.69 | +8.91 | 11 | 60 % de 5 | compra SPY |
| fuerza | **+1.45** | +2.35 | 0.90 | +8.78 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| cerebro-7t | **+0.83** | +1.22 | 0.38 | +8.91 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra QQQ |
| rebote | **+0.00** | +0.00 | 0.00 | +8.78 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +8.78 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +8.91 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +8.91 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +8.91 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +8.63 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +8.63 | 0 | – | nada |
| giro-7-7s | **+0.00** | +0.00 | 0.00 | -1.01 | 0 | – | nada |
| tendencia-6-7s | **-0.07** | -0.02 | 0.05 | -1.53 | 1 | – | corto TLT |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | +0.55 | 4 | 0 % de 2 | nada |
| ruptura | **-0.42** | -0.25 | 0.17 | +8.78 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +8.91 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +8.63 | 4 | 0 % de 2 | nada |
| fuerza-5 | **-0.97** | -0.67 | 0.30 | -1.07 | 3 | – | corto TSLA, corto FCX, compra NVDA |
| tendencia-4-7s | **-1.80** | -1.43 | 0.37 | -0.79 | 7 | 0 % de 3 | compra DIA, corto TLT |
| azar-2 | **-4.09** | -2.05 | 2.04 | +8.78 | 25 | 33 % de 12 | compra MSFT |
| azar-1 | **-4.76** | -2.25 | 2.51 | +8.78 | 29 | 15 % de 13 | compra XLK, compra MSFT, corto AAPL |
| cerebro | **-5.17** | -4.67 | 0.50 | +8.78 | 8 | 33 % de 3 | compra SPY, compra NVDA |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +11.18 en 17 operaciones; las mismas cuentas sin obedecerla, US$ +6.09 en 20. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +13.31 en 30.

## Noticias de la última hora

Leyó 21 titulares; 0 tocan a los 14 activos.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | compra DIA a 504.09 | 10:40 | +2 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto SMH a 452.99 | 11:25 | +84 | 1 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 1) |
| azar-3 | compra DIA a 504.52 | 11:30 | -6 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto NVDA a 142.37 | 12:25 | +68 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -100 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| fuerza-7t | compra DIA a 504.52 | 11:30 | -6 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | -1 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | corto NVDA a 142.29 | 12:30 | +62 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +59 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +37 | 2 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -110 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| giro | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| fuerza-7s | compra DIA a 504.52 | 11:30 | -6 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | corto NVDA a 142.29 | 12:30 | +62 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra QQQ a 683.31 | 11:15 | -37 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | corto NVDA a 142.29 | 12:30 | +62 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | -1 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| fuerza | corto TSLA a 395.07 | 10:00 | +45 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -32 | 1 → 1 | voltear: 6 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -100 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -100 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| cerebro-7t | compra QQQ a 683.31 | 11:15 | -37 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-6-7s | corto TLT a 79.69 | 12:05 | -1 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| fuerza-5 | corto TSLA a 394.29 | 11:45 | +26 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-5 | corto FCX a 51.30 | 11:45 | +16 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| fuerza-5 | compra NVDA a 142.28 | 11:45 | -62 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | +0 | 5 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | corto TLT a 79.69 | 12:05 | -1 | 6 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 6) |
| azar-2 | compra MSFT a 464.08 | 12:25 | +12 | 4 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | compra XLK a 168.07 | 12:05 | -40 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| azar-1 | compra MSFT a 463.77 | 12:15 | +19 | 4 → 6 | mantener: 6 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | corto AAPL a 344.87 | 12:25 | -3 | 0 → 1 | salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| cerebro | compra SPY a 738.63 | 09:45 | +8 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -100 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.20 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 736.31 | 740.46 | la revisión lo aprueba | no |
| QQQ | 680.80 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 678.80 | 683.45 | no | no |
| IWM | 268.22 | → | ↓ | → | ↑ | ↑ | ↓ | ↓ | 266.73 | 268.86 | no | no |
| DIA | 504.20 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 502.13 | 504.75 | no | no |
| XLK | 167.40 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 166.86 | 168.25 | no | no |
| SMH | 449.19 | → | ↓ | ↑ | → | ↑ | ↓ | ↓ | 448.45 | 454.33 | no | no |
| NVDA | 141.40 | ↓ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 139.90 | 143.56 | no | la revisión lo aprueba |
| AAPL | 344.98 | ↑ | → | → | ↑ | ↑ | ↓ | ↑ | 342.67 | 345.15 | no | no |
| MSFT | 464.64 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | ↑ | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 482.43 | → | → | ↑ | → | ↑ | ↓ | ↓ | 480.96 | 492.14 | no | no |
| TSLA | 393.28 | → | ↑ | ↑ | ↑ | ↑ | ↓ | ↓ | 393.08 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.43 | ↓ | ↓ | ↓ | ↓ | ↑ | ↓ | ↓ | 332.35 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.69 | ↓ | → | ↓ | ↓ | ↓ | ↓ | ↓ | 79.67 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.22 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 51.19 | 51.75 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

- 12:50 · **azar-1** seguimiento AAPL: salir: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0).
- 12:45 · **tendencia-4-7s** sale de SPY a 739.11: US$ -0.49 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **giro-7s** sale de QQQ a 680.35: US$ -0.34 tras costos, falló. El gráfico me desmintió: se devolvió 1.0 veces lo que se mueve en una hora.
- 12:45 · **tendencia-7s** sale de SPY a 739.11: US$ +0.14 tras costos, acertó el mercado. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **tendencia-7s** sale de IWM a 268.22: US$ -0.13 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **giro-7t** sale de NVDA a 141.38: US$ -4.20 tras costos, falló. El gráfico me desmintió: se devolvió 1.4 veces lo que se mueve en una hora.
- 12:45 · **giro-7t** sale de QQQ a 680.35: US$ -0.68 tras costos, falló. El gráfico me desmintió: se devolvió 1.0 veces lo que se mueve en una hora.
- 12:45 · **tendencia-7t** sale de SPY a 739.11: US$ +0.14 tras costos, acertó el mercado. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **tendencia-7t** sale de IWM a 268.22: US$ -0.26 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **cerebro** sale de QQQ a 680.35: US$ -1.33 tras costos, falló. El gráfico me desmintió: se devolvió 1.0 veces lo que se mueve en una hora.
- 12:45 · **giro** sale de NVDA a 141.38: US$ -1.97 tras costos, falló. El gráfico me desmintió: se devolvió 1.4 veces lo que se mueve en una hora.
- 12:45 · **giro** sale de QQQ a 680.35: US$ -0.68 tras costos, falló. El gráfico me desmintió: se devolvió 1.0 veces lo que se mueve en una hora.
- 12:45 · **tendencia** sale de SPY a 739.11: US$ +0.14 tras costos, acertó el mercado. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **tendencia** sale de IWM a 268.22: US$ -0.26 tras costos, falló. La tendencia se rompió (cruzó el VWAP o las medias).
- 12:45 · **fuerza-5** seguimiento FCX: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3).

## ¿Sus razones eran ciertas? (hoy)

- Falló: 38
- Acertó la dirección, pero el costo se la comió: 8
- Acertó el mercado: 6
- Acertó por su razón: 3
- Ganó porque se movió todo el mercado: 2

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
| giro al alza | todas | 754 (2) | 4206 | 40 % | +5.5 | +4.9 |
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
