# Indicadores de TradingView en PROBABLE (sombra)

Cierre del 2026-12-31. 79 activos. No manda órdenes ni vota: en la historia ninguno de estos indicadores dejó ventaja tras costos ([LAB-85](../investigacion/LAB85_resultados.md)), así que un aviso no es motivo para entrar.

## Qué dice cada uno hoy

| activo | supertrend | ut_bot | chandelier | squeeze | wavetrend | hull |
|---|---|---|---|---|---|---|
| SPY | sube | baja (nuevo) | sube | baja | sube | sube |
| QQQ | baja | baja (nuevo) | sube | sube | sube | sube |
| IWM | baja | baja | baja | sube | sube | baja (nuevo) |
| DIA | sube | baja (nuevo) | sube | baja | sube | sube |
| TLT | baja | baja | baja | sube | sube | baja |
| GLD | baja | baja | baja | baja | sube | baja |
| USO | sube | sube (nuevo) | baja | baja | baja | sube |
| NVDA | baja | sube | baja | baja | sube | sube |
| AAPL | baja | baja (nuevo) | baja | baja | baja | baja |
| MSFT | baja | sube | sube | baja | sube | sube |
| FCX | sube (nuevo) | sube | sube (nuevo) | sube | sube | sube |
| SCCO | baja | sube | baja | sube | sube | sube |

## Marcador en vivo desde el 2026-12-24

Con menos de 200 operaciones cerradas no se concluye nada.

| indicador | qué hace | cerradas | abiertas | acierto % | pb por operación |
|---|---|---|---|---|---|
| supertrend | compra cuando el cierre supera la banda de 3 ATR y vende cuando la pierde | 1 | 12 | 0.0 | -91.9 |
| ut_bot | stop móvil de 1 ATR pegado al cierre; avisa cuando el cierre lo cruza | 2 | 17 | 0.0 | -147.1 |
| chandelier | stop móvil a 3 ATR del mejor cierre de 22 velas; avisa cuando se rompe | 3 | 11 | 0.0 | -175.9 |
| squeeze | espera a que el precio se comprima y sigue el impulso cuando se suelta | 0 | 18 | — | — |
| wavetrend | compra el cruce al alza en sobreventa y vende el cruce a la baja en sobrecompra | 1 | 2 | 0.0 | -166.0 |
| hull | sigue el giro de la media de Hull de 55 velas | 0 | 29 | — | — |
