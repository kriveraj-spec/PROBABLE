# Las cuentas de PROBABLE · 23-12 14:15 de Lima (simulación)

Generado por `herramientas/cuentas.py`. Cada cuenta empezó con US$ 1.000 simulados. Miran 14 gráficos cada 5 minutos con precios reales. No se manda ninguna orden.


11 cuentas, 11 movimientos hoy. 0 de 3 cuentas que ya operaron van sobre su break even. La mejor es «cerebro» (US$ -0.07 sobre 1.000). La que está más cerca de pasarlo es «cerebro» (le faltan US$ 0.07).

Ahora mismo: SPY subiendo, media sesión. Todas las cuentas activas juntas: US$ -1.15 antes de costos, US$ 0.46 de costos, **US$ -1.61** al final. Las que tiran una moneda van en promedio US$ -0.07.

## Marcador

| cuenta | gana o pierde US$ | antes de costos | costos | SPY en ese tiempo | movimientos | acierto | tiene ahora |
|---|---:|---:|---:|---:|---:|---:|---|
| rebote | **+0.00** | +0.00 | 0.00 | -0.09 | 0 | – | nada |
| ruptura | **+0.00** | +0.00 | 0.00 | -0.09 | 0 | – | nada |
| fuerza | **+0.00** | +0.00 | 0.00 | -0.09 | 0 | – | nada |
| noticias | **+0.00** | +0.00 | 0.00 | -0.09 | 0 | – | nada |
| azar-3 | **+0.00** | +0.00 | 0.00 | -0.09 | 0 | – | nada |
| cerebro | **-0.07** | -0.03 | 0.04 | -0.09 | 1 | – | compra SPY |
| azar-2 | **-0.10** | +0.00 | 0.10 | -0.09 | 1 | – | corto NVDA |
| azar-1 | **-0.11** | +0.03 | 0.14 | -0.09 | 2 | – | corto IWM, corto MSFT |
| mantener-spy | **-0.21** | -0.09 | 0.12 | -0.09 | 1 | – | compra SPY |
| giro | **-0.70** | -0.52 | 0.18 | -0.09 | 3 | – | compra SPY, compra QQQ, compra NVDA |
| tendencia | **-0.84** | -0.60 | 0.24 | -0.09 | 3 | – | compra NVDA, compra TSLA, compra GLD |

## Lo último que hicieron

- 14:15 · **azar-2** vende en corto NVDA a 138.84. Razón: moneda al aire.
- 14:15 · **azar-1** vende en corto MSFT a 458.76. Razón: moneda al aire.
- 14:10 · **azar-1** vende en corto IWM a 266.50. Razón: moneda al aire.
- 14:06 · **mantener-spy** compra SPY a 732.74. Razón: comprar y no tocar.
- 14:06 · **cerebro** compra SPY a 732.74. Razón: siempre dentro: va sobre su apertura.
- 14:06 · **giro** compra NVDA a 139.00. Razón: siempre dentro: va sobre su apertura.
- 14:06 · **giro** compra QQQ a 674.82. Razón: siempre dentro: va sobre su apertura.
- 14:06 · **giro** compra SPY a 732.74. Razón: siempre dentro: va sobre su apertura.
- 14:06 · **tendencia** compra GLD a 330.21. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP.
- 14:06 · **tendencia** compra TSLA a 393.85. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP.
- 14:06 · **tendencia** compra NVDA a 139.00. Razón: tendencia alcista: media rápida sobre la lenta y precio sobre el VWAP.

## ¿Sus razones eran ciertas? (hoy)

- Aún no se cierra ninguna operación.

## Qué razón funciona en qué situación

Memoria que usa la cuenta `cerebro`. Una sesión entera vale como una sola observación. «Espera» ya está encogido por la duda: con pocas sesiones se queda cerca de −4 pb, lo que cuesta operar (1 pb = 0,01 %).

| razón | situación | sesiones | operaciones | acierto | neto por operación (pb) | espera (pb) |
|---|---|---:|---:|---:|---:|---:|

## Cuándo creerle a una cuenta (fijado antes de empezar)

Al menos 20 sesiones y 100 operaciones, ganancia por sesión mayor que cero después de corregir por todas las cuentas que han nacido, y más que SPY y que las monedas. Van 1 sesiones.
