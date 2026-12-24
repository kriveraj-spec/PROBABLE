# LAB-CM1 · muchas cuentas que se mueven toda la sesión (protocolo)

Autor: Claude. Fecha: 2026-12-23. Pedido de Rivera (23-dic): «que a cada rato hagan cuentas nuevas… siempre metiendo… varias cuentas, varios movimientos», atento a gráficos y noticias, y que PROBABLE contraste «cuál haya ganado o acercado más al punto de quiebre debido a sus razones» y lo siga usando. Este archivo y el código se suben a la rama antes de la primera corrida.

**Todo es simulación en libros propios.** No manda órdenes, no usa la cuenta paper y no toca lo que ya corre.

## Qué hace

- **14 activos:** SPY, QQQ, IWM, DIA, XLK, SMH, NVDA, AAPL, MSFT, AMD, TSLA, GLD, TLT, FCX. Velas de 5 minutos.
- **11 cuentas fundadoras de US$ 1.000**, con parámetros redondos fijados sin mirar datos (`probable/cuentas.py`, `FUNDADORAS`):
  - `tendencia`: sigue la tendencia del día (medias 9/21 y VWAP).
  - `rebote`: compra lo que cayó de más cuando la vela ya giró (y al revés).
  - `ruptura`: entra cuando rompe el máximo o mínimo del día con volumen.
  - `giro`: siempre dentro; si el gráfico la desmiente, se da la vuelta.
  - `fuerza`: compra lo más fuerte frente a SPY y vende en corto lo más débil.
  - `noticias`: sigue al precio cuando reacciona a un titular de los últimos 45 minutos.
  - `cerebro`: elige entre las razones de las otras según su memoria, y guarda un puesto para seguir probando.
  - `azar-1/2/3`: moneda al aire. `mantener-spy`: comprar y no tocar. Son la vara de medir.
- **Hasta 3 posiciones por cuenta**, un tercio cada una. Entra desde las 9:45 y cierra todo antes del final: no duerme con posiciones.
- **El gráfico manda:** si va en contra más de lo que se mueve en una hora, sale (o voltea) sin esperar el plazo.
- **Costos:** medio costo de `probable.intradia` por lado en cada movimiento.
- **Cuentas nuevas:** una cada media hora; 70 % hijas de una de las 3 mejores con ajustes pequeños, 30 % un estilo cualquiera con ajustes grandes. Máximo 30 vivas.
- **Retiro (solo hijas):** cae 3 % desde su punto más alto, o con ≥ 20 operaciones pierde y no le gana al azar.

## Contraste de razones y memoria

Cada operación guarda su razón antes del resultado. Al cerrar se clasifica: acertó por su razón (ganó más de lo que explica SPY), ganó porque se movió todo el mercado, acertó pero el costo se la comió, o falló. En los índices no se puede separar: se anota «acertó el mercado».

La memoria guarda el neto de cada razón en cada situación (SPY sube, baja o plano × parte del día). Una sesión entera vale una observación. Lo esperado se encoge con un peso de 60 sesiones hacia −4 pb, que es perder el costo. Solo aprende de sesiones ya cerradas.

## Prueba con historia

- Velas SIP de 5 min, 2022–2024 (2025 en adelante sellado); titulares de Alpaca solo de 2024. Decide al cierre de una vela y ejecuta en la apertura de la siguiente.
- **Hipótesis (7):** la ganancia media por sesión, tras costos, es > 0 en cada uno de los 6 estilos y en `cerebro`. Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226, Holm al 5 %.
- Lo que se espera: que no pasen. L61, L62, L67 y L71 ya encontraron que la ventaja intradía es menor que el costo.
- El nacimiento de hijas no se prueba con historia: se mide en vivo.

## En vivo

- Precios IEX sin retraso; primero deciden todas y recién después se pide el precio al que se ejecuta. Un precio de más de 2 minutos no sirve. Sin vela reciente de SPY nadie abre.
- La memoria de 2022–2024 se carga una sola vez y lo vivo se suma encima.
- **Para proponer algo serio con una cuenta:** ≥ 20 sesiones y ≥ 100 operaciones, ganancia por sesión > 0 corrigiendo (Bonferroni) por todas las cuentas que han nacido, y mejor que SPY y que las monedas. Aun así solo se propone a Rivera.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierto para una ventaja pequeña. La prueba sirve para medir con precisión el costo de moverse mucho y para dar a la memoria un punto de partida. Un «no pasa» se lee como «no demostrado». Nada opera con dinero ni con órdenes por este resultado.

Objeción: «las lecciones L61, L62, L67 y L71 ya fallaron con ideas parecidas». Respuesta: Rivera pidió ver muchas cuentas moviéndose y aprendiendo en vivo. Lo nuevo es la memoria por razón y situación, y el control al azar que hace el mismo tipo de movimientos.

```propuesta
{"id": "LAB-CM1", "mecanismo": "Los flujos grandes se ejecutan repartidos durante la sesión y las noticias se incorporan con demora, así que la reacción del precio podría continuar; la memoria por situación elegiría cuándo", "referencia": "Gao, Han, Li y Zhou 2018 (Market intraday momentum, J. Financial Economics); Barber y Odean 2000 (Trading is hazardous to your wealth, J. of Finance) como advertencia sobre operar mucho", "informacion": "velas de 5 minutos de 14 activos y titulares, con memoria de razones por situación", "frecuencia": "intradía", "variantes": 7, "n_esperado": 750, "sigma": 0.004, "efecto_esperado": 0.0004}
```

## Nota posterior a la corrida (23-dic, 2:50 p. m.)

La cuenta `noticias` **no se probó con historia**: la fuente gratuita de Alpaca devolvió 0 titulares de 2024, ni siquiera pidiéndolos todos (`salidas/cuentas/prueba_noticias.txt` en la rama `cuentas`). Su línea en los resultados no es un «no pasa»: no hubo datos. En vivo sí llegan, pero casi ninguno lleva el símbolo de los 14 activos (0 en la última hora y 12 en 24 horas). Desde hoy, solo en vivo, se leen todos los de la última hora y se reconoce por palabras fijas a quién tocan (`TEMAS` en `herramientas/cuentas.py`). La regla de la cuenta no cambia. Solo se podrá juzgar con las sesiones que vengan.
