# Cómo leer un footprint con PROBABLE

Una vela dice dónde abrió, cerró y hasta dónde llegó el precio. El footprint la abre por dentro: en cada precio muestra cuánto se vendió con apuro (izquierda) y cuánto se compró con apuro (derecha). «Con apuro» quiere decir que alguien aceptó el precio que había en ese momento en lugar de esperar.

| palabra | qué es |
|---|---|
| delta | comprado menos vendido con apuro en la vela |
| delta acumulado | la suma del delta de las velas que se ven |
| punto de control | el precio donde más se negoció |
| área de valor | los precios que juntan el 70 % del volumen |
| desequilibrio | un lado triplica al otro, comparado en diagonal |
| zona apilada | tres o más desequilibrios seguidos |
| absorción | mucho apuro de un lado en el extremo de la vela y el precio cierra hacia el otro |
| divergencia | precio máximo nuevo con más ventas, o mínimo nuevo con más compras |

## ¿Sirve para anticipar?

Hasta ahora no. En [LAB-FP1](../investigacion/LAB_FP1_resultados.md) ninguna de estas lecturas mejoró la predicción de hacia dónde va el precio, y operar con ellas no pagó los costes. Sirven para entender quién empujó. Por eso PROBABLE las cuenta y no votan.

## Uso

```
uv run python -m herramientas.footprint dibujar BTC
uv run python -m herramientas.footprint dibujar SPY --fecha 2026-12-22 --velas 12 --minutos 15
uv run python -m herramientas.footprint convertir mis_operaciones.csv
```

`convertir` acepta un archivo con las columnas hora, precio y cantidad, y opcionalmente lado (compra o venta). Devuelve una tabla con cada casilla y el dibujo. Un archivo de velas no alcanza: hacen falta las operaciones sueltas.

## Qué tan completo es

- **Cripto:** completo y al momento, solo del mercado de Binance, con el lado exacto. Uso personal y no comercial (CC BY-NC-SA 4.0).
- **Acciones:** todas las bolsas, con 15 minutos de retraso. El lado es una estimación: en dos muestras coincidió con la regla de cotizaciones en 79 % de las operaciones.
- **Acciones en tiempo real:** gratis solo se ve IEX, cerca del 2 % del volumen. No se usa, porque un footprint con tan poco volumen engaña.
