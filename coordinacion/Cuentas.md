# Las cuentas de PROBABLE · 24-12 12:45 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


32 cuentas, 142 movimientos hoy. 12 de 20 cuentas que ya operaron van sobre su break even. La mejor es «tendencia» (US$ +6.50 sobre 1.000). La que está más cerca de pasarlo es «ruptura-3» (le faltan US$ 0.19).

Ahora mismo: SPY subiendo, última hora y media. Todas las cuentas activas juntas: US$ +42.13 antes de costos, US$ 11.65 de costos, **US$ +30.49** al final. Las que tiran una moneda van en promedio US$ -1.62.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| mantener-spy | **+8.58** | +8.69 | 0.12 | +8.69 | 1 | – | compra SPY |
| tendencia | **+6.50** | +7.60 | 1.10 | +8.69 | 15 | 57 % de 7 | compra DIA |
| azar-3 | **+4.61** | +7.08 | 2.47 | +8.69 | 31 | 43 % de 14 | corto SMH, compra DIA, corto NVDA |
| tendencia-7t | **+4.49** | +5.61 | 1.12 | +8.82 | 15 | 57 % de 7 | compra DIA |
| giro-7s | **+4.39** | +5.23 | 0.84 | +8.55 | 15 | 50 % de 8 | compra SPY, corto NVDA |
| fuerza-7t | **+4.35** | +4.89 | 0.55 | +8.82 | 6 | 100 % de 2 | compra NVDA, compra DIA |
| fuerza-2 | **+3.90** | +4.80 | 0.90 | +8.58 | 9 | 67 % de 3 | corto TSLA, corto FCX, compra NVDA |
| fuerza-7s | **+3.76** | +4.56 | 0.80 | +8.55 | 11 | 50 % de 6 | compra DIA, corto NVDA |
| giro | **+3.70** | +4.40 | 0.69 | +8.69 | 11 | 60 % de 5 | compra SPY |
| cerebro-7s | **+2.96** | +3.62 | 0.66 | +8.55 | 10 | 20 % de 5 | compra SPY, compra QQQ, corto NVDA |
| tendencia-7s | **+2.80** | +3.92 | 1.12 | +8.55 | 17 | 56 % de 9 | compra DIA |
| fuerza | **+1.93** | +2.83 | 0.90 | +8.69 | 9 | 67 % de 3 | corto TSLA, corto MSFT, compra NVDA |
| giro-7t | **+1.68** | +2.37 | 0.69 | +8.82 | 11 | 60 % de 5 | compra SPY |
| cerebro-7t | **+0.38** | +0.76 | 0.38 | +8.82 | 5 | 100 % de 1 | compra SPY, compra NVDA, compra QQQ |
| rebote | **+0.00** | +0.00 | 0.00 | +8.69 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | +8.69 | 0 | – | nada |
| rebote-7t | **+0.00** | +0.00 | 0.00 | +8.82 | 0 | – | nada |
| noticias-7t | **+0.00** | +0.00 | 0.00 | +8.82 | 0 | – | nada |
| tendencia-1 | **+0.00** | +0.00 | 0.00 | +8.82 | 0 | – | nada |
| rebote-7s | **+0.00** | +0.00 | 0.00 | +8.55 | 0 | – | nada |
| noticias-7s | **+0.00** | +0.00 | 0.00 | +8.55 | 0 | – | nada |
| giro-7-7s | **+0.00** | +0.00 | 0.00 | -1.09 | 0 | – | nada |
| ruptura-3 | **-0.19** | -0.02 | 0.17 | +0.47 | 4 | 0 % de 2 | nada |
| tendencia-6-7s | **-0.19** | -0.15 | 0.05 | -1.61 | 1 | – | corto TLT |
| ruptura | **-0.42** | -0.25 | 0.17 | +8.69 | 4 | 0 % de 2 | nada |
| ruptura-7t | **-0.42** | -0.25 | 0.17 | +8.82 | 4 | 0 % de 2 | nada |
| ruptura-7s | **-0.42** | -0.25 | 0.17 | +8.55 | 4 | 0 % de 2 | nada |
| fuerza-5 | **-1.36** | -1.06 | 0.30 | -1.15 | 3 | – | corto TSLA, corto FCX, compra NVDA |
| tendencia-4-7s | **-1.93** | -1.56 | 0.37 | -0.87 | 7 | 0 % de 3 | compra DIA, corto TLT |
| azar-2 | **-4.44** | -2.40 | 2.04 | +8.69 | 25 | 33 % de 12 | compra MSFT |
| azar-1 | **-5.03** | -2.52 | 2.51 | +8.69 | 29 | 15 % de 13 | compra XLK, compra MSFT, corto AAPL |
| cerebro | **-5.42** | -4.92 | 0.50 | +8.69 | 8 | 33 % de 3 | compra SPY, compra NVDA |

## ¿Sirve revisar todas las temporalidades antes de entrar?

Las 7 cuentas «-7t» solo entran si al menos 4 de 7 temporalidades (mes, semana, día, 4 h, 1 h, 15 min, 5 min) van a favor y el precio no está pegado al máximo o mínimo. Van US$ +10.48 en 17 operaciones; las mismas cuentas sin obedecerla, US$ +6.29 en 20. Las «-7s» además repiten el análisis con la operación abierta y reducen, salen o se dan la vuelta: US$ +13.49 en 30.

## Noticias de la última hora

Leyó 21 titulares; 0 tocan a los 14 activos.

## Seguimiento de lo que está abierto

| cuenta | operación | entró | va (pb, sin costos) | a favor al entrar → ahora | el seguimiento dice |
|---|---|---|---:|:-:|---|
| tendencia | compra DIA a 504.09 | 10:40 | +6 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto SMH a 452.99 | 11:25 | +82 | 1 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 1) |
| azar-3 | compra DIA a 504.52 | 11:30 | -3 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| azar-3 | corto NVDA a 142.37 | 12:25 | +64 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| tendencia-7t | compra DIA a 504.26 | 10:45 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| giro-7s | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| giro-7s | corto NVDA a 142.29 | 12:30 | +58 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| fuerza-7t | compra NVDA a 142.83 | 10:00 | -96 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| fuerza-7t | compra DIA a 504.52 | 11:30 | -3 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-2 | corto TSLA a 395.63 | 10:15 | +57 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-2 | corto FCX a 51.41 | 10:15 | +28 | 2 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2) |
| fuerza-2 | compra NVDA a 142.97 | 10:15 | -106 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| fuerza-7s | compra DIA a 504.52 | 11:30 | -3 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza-7s | corto NVDA a 142.29 | 12:30 | +58 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| giro | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7s | compra QQQ a 683.31 | 11:15 | -45 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| cerebro-7s | corto NVDA a 142.29 | 12:30 | +58 | 4 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 4) |
| tendencia-7s | compra DIA a 504.26 | 10:45 | +2 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| fuerza | corto TSLA a 395.07 | 10:00 | +43 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza | corto MSFT a 463.14 | 10:00 | -24 | 1 → 1 | voltear: 5 de 7 temporalidades se pusieron en contra (al entrar a favor eran 1) |
| fuerza | compra NVDA a 142.83 | 10:00 | -96 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| giro-7t | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro-7t | compra NVDA a 142.83 | 10:00 | -96 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |
| cerebro-7t | compra QQQ a 683.31 | 11:15 | -45 | 5 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-6-7s | corto TLT a 79.69 | 12:05 | -4 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| fuerza-5 | corto TSLA a 394.29 | 11:45 | +23 | 0 → 2 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 0) |
| fuerza-5 | corto FCX a 51.30 | 11:45 | +7 | 3 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 3) |
| fuerza-5 | compra NVDA a 142.28 | 11:45 | -57 | 3 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 3) |
| tendencia-4-7s | compra DIA a 504.20 | 10:35 | +4 | 5 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 5) |
| tendencia-4-7s | corto TLT a 79.69 | 12:05 | -4 | 6 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 6) |
| azar-2 | compra MSFT a 464.08 | 12:25 | +3 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | compra XLK a 168.07 | 12:05 | -43 | 3 → 3 | reducir: solo 3 de 7 temporalidades siguen a favor (al entrar eran 3) |
| azar-1 | compra MSFT a 463.77 | 12:15 | +10 | 4 → 5 | mantener: 5 de 7 temporalidades siguen a favor (al entrar eran 4) |
| azar-1 | corto AAPL a 344.87 | 12:25 | +4 | 0 → 2 | reducir: solo 2 de 7 temporalidades siguen a favor (al entrar eran 0) |
| cerebro | compra SPY a 738.63 | 09:45 | +7 | 6 → 4 | mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 6) |
| cerebro | compra NVDA a 142.83 | 10:00 | -96 | 5 → 3 | voltear: 4 de 7 temporalidades se pusieron en contra (al entrar a favor eran 5) |

Solo las cuentas «-7s» obedecen el seguimiento; en las demás queda escrito para comparar.

| activo | precio | mes | semana | día | 4 h | 1 h | 15 min | 5 min | mínimo de hoy | máximo de hoy | ¿comprar? | ¿vender? |
|---|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|---|---|
| SPY | 739.13 | ↑ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 736.31 | 740.46 | la revisión lo aprueba | no |
| QQQ | 680.21 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 678.80 | 683.45 | no | no |
| IWM | 268.22 | → | ↓ | → | ↑ | ↑ | ↓ | ↓ | 266.73 | 268.86 | no | no |
| DIA | 504.38 | ↑ | ↓ | → | ↑ | ↑ | ↑ | → | 502.13 | 504.75 | no | no |
| XLK | 167.34 | → | → | ↑ | ↑ | ↑ | ↓ | ↓ | 166.86 | 168.25 | no | no |
| SMH | 449.27 | → | ↓ | ↑ | → | ↑ | ↓ | ↓ | 449.06 | 454.33 | no | no |
| NVDA | 141.46 | ↓ | ↓ | ↑ | ↑ | ↑ | ↓ | ↓ | 139.90 | 143.56 | no | la revisión lo aprueba |
| AAPL | 344.72 | ↑ | → | → | ↑ | ↑ | ↓ | ↓ | 342.67 | 345.15 | no | no |
| MSFT | 464.24 | ↑ | ↓ | ↑ | ↑ | ↑ | ↑ | → | 462.63 | 465.69 | la revisión lo aprueba | no |
| AMD | 482.43 | → | → | ↑ | → | ↑ | ↓ | ↓ | 482.14 | 492.14 | no | no |
| TSLA | 393.38 | → | ↑ | ↑ | ↑ | ↑ | ↓ | ↓ | 393.08 | 399.26 | la revisión lo aprueba | no |
| GLD | 332.65 | ↓ | ↓ | ↓ | ↓ | ↑ | ↓ | ↑ | 332.35 | 334.10 | no | la revisión lo aprueba |
| TLT | 79.72 | ↓ | → | ↓ | ↓ | ↓ | ↓ | → | 79.67 | 79.86 | no | la revisión lo aprueba |
| FCX | 51.26 | ↓ | ↓ | → | ↑ | ↑ | ↓ | ↓ | 51.19 | 51.75 | no | la revisión lo aprueba |

«La revisión lo aprueba» no es una recomendación: solo dice que las temporalidades no se contradicen.

## Lo último que hicieron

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
- 12:45 · **fuerza-2** seguimiento FCX: mantener: 4 de 7 temporalidades siguen a favor (al entrar eran 2).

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
