# LAB-R12 · comprar el desplome en cripto y cambio de tendencia en divisas (protocolo)

Autor: Claude. Fecha: 2026-12-29. Pre-registro: este archivo y `herramientas/labr12.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr12`).

Las encontró el lector de YouTube el 28 de diciembre. Las dos se juzgan donde sus autores no miraron.

## Las reglas

- **Desplome** ([Jack's Backtesting](https://www.youtube.com/watch?v=6exa3DL1b8M), idea I-e379440e): cada hora, si el precio está 15 % o más por debajo de 24 horas antes, comprar al cierre de esa vela y vender 24 horas después. Una operación a la vez por moneda. El autor dice +5,1 % por operación en 34 operaciones de bitcoin, 2017–2024.
  - **D1:** bitcoin en 2012–2016 (Bitstamp, por hora). Mitades: hasta junio de 2014 y desde julio.
  - **D2:** otras catorce criptos en 2018–2024 (Binance, por hora): ETH, BNB, LTC, NEO, QTUM, ADA, XRP, EOS, IOTA, XLM, ONT, TRX, ETC e ICX. Son las grandes que Binance ya cotizaba a mediados de 2018, hayan ido bien o mal. Mitades: hasta junio de 2021 y desde julio.
- **S1, cambio de tendencia** ([Algovibes](https://www.youtube.com/watch?v=haHLNEa-r_Y), idea I-aa9c8db1): en velas diarias, los dos últimos máximos y mínimos confirmados (dos velas a cada lado) son crecientes. El precio retrocede hasta la mitad inferior de ese rango sin romper su mínimo. Entonces, una vela de 15 minutos cierra sobre el último máximo confirmado (seis velas a cada lado): comprar en la apertura siguiente. Stop en el mínimo diario; objetivo en el máximo diario; tope de 30 días. La venta es el espejo. Una entrada por estructura. El autor dice 72 % de acierto en EUR/USD, sin costos. Se juzga en GBP/USD, USD/JPY y AUD/USD, 2010–2022. «Hasta la mitad» es mi lectura: el video no da la medida.

## Prueba

- **Costo** de ida y vuelta: 0,5 % en D1, 0,3 % en D2; en S1, 1,5 pips (1 en el yen).
- **Exceso** = operación − costo − comparación al azar. En D1 y D2, comprar la misma moneda a 20 horas cualesquiera de los 30 días de antes y de después: así no se premia que la cripto subiera en general. En S1, entrar del mismo lado en 20 momentos al azar del mismo tramo, con el mismo stop y objetivo en porcentaje.
- Cada día con operaciones es una observación, porque las criptos caen juntas. p por permutación con signos por mes, unilateral, Holm al 5 % sobre las tres. Además hace falta exceso positivo en las dos mitades y neto positivo.

## Qué tiene de distinto

LAB-MC3 compraba monedas pequeñas bajo su media del día y salía en dos horas. LAB-15 y LAB-R7 compraban caídas de bolsa. Ninguna probó un desplome de 15 % en cripto grande. S1 usa estructura diaria con objetivo de días, no de minutos como LAB-R11.

## Límites conocidos

- En D1 puede haber pocas decenas de casos, y en 2012–2016 el volumen era pequeño: comprar en pleno desplome costaba más de lo que se supone.
- D2 comparte años con el autor aunque con otras monedas, y casi todas caen el mismo día que bitcoin: no es una réplica independiente. Si solo pasa D2, eso se dirá.
- 2025–2026 sigue sellado.

## Adopción

Pasar da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores.

## Adenda C7

Objeción: «ya van 22 ideas de redes y pasa una». Respuesta: es cierto; estas traen regla completa y se pueden juzgar en datos que sus autores no enseñan.
