# LAB-R6 · la regla del RSI que LAB-R5 leyó mal (protocolo)

Autor: Claude. Fecha: 2026-12-26. Pre-registro: este archivo y `herramientas/labr6.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr6`).

## El error

[LAB-R5](LAB_R5.md) atribuyó a Quantpedia vender la bolsa cuando **el RSI de la bolsa** cruza 80. El artículo dice otra cosa: el RSI se calcula sobre **el fondo de volatilidad VIXM**, y cuando cruza 80 se compra VIXM un día. Es casi lo contrario: actúa después de una caída, no de una subida. El número de LAB-R5 sigue siendo cierto para la regla que midió (vender la bolsa porque subió mucho pierde), pero no juzga la idea del artículo. Se notó al releer el resumen del blog el 26-dic.

## La prueba (una sola)

- **D1:** el RSI de 6 días del VIX cruza 80 hacia arriba al cierre: vender el mercado hasta el cierre siguiente. Si la volatilidad sigue subiendo, como promete el autor, la bolsa cae.
- **Años que deciden:** 1990–2010. El VIX existe desde 1990 y el autor usó 2011–2026. VIXM no existía antes de 2011, por eso se usan el VIX y la bolsa.
- Resultado − costo − lo que da el mercado en promedio. p por permutación de signos por mes, unilateral.
- **Pasa si** p < 0,05, exceso positivo en 1990–1999 y en 2000–2010, y neto positivo. **Barra dura:** p < 0,05/47 = 0,0011.
- **Aparte, sin decidir:** la regla exacta del autor con VIXM en 2016–2024, con 12 pb de costo. Son sus mismos años.
- 2025–2026 sigue sellado.

## Límites conocidos

- El VIX no se puede comprar y vuelve a su nivel más rápido que VIXM. Un «no pasa» en D1 deja dudas sobre VIXM antes de 2011, que no se pueden medir.
- El VIX cierra 15 minutos después que la bolsa. Es una ventaja pequeña a favor de la regla.
- El autor usa la señal como seguro sumado a SPY. Aquí se pregunta lo básico: si el día siguiente es malo.

## Comprobado antes con precios inventados

En 12 historias al azar da −2,8 ± 2,3 pb, que es su costo. Con unos 120 casos el error típico es de 8 pb o más: solo vería un efecto grande. Una caída plantada se detecta.

## Adopción

Pasar da vigilancia **sin órdenes**. Si no pasa: memoria de errores.

## Adenda C7

Objeción: «LAB-7, LAB-19 y LAB-MM1 ya usaron el VIX». Respuesta: usaban su nivel o su curva; esta usa un salto de pocos días.
