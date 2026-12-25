# LAB-R3 · ¿el POC intacto («naked POC») atrae al precio? (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera encontró la idea en redes y mandó dos capturas. Pre-registro: este archivo y `herramientas/labr3.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr3`).

## La idea, como la publican

Cada sesión deja un POC: el precio donde más se negoció. Si el precio se va y no vuelve a tocarlo, ese nivel queda intacto y «el precio suele volver a buscarlo, aunque pasen días». Se usa como objetivo, no como entrada a ciegas; se borra cuando ya se tocó. El propio autor avisa que llegar no significa rebotar y que a veces no vuelve. No da ninguna cifra.

## El problema de comprobarla

Un precio cercano se vuelve a tocar muchas veces por azar. Decir «volvió en 6 de cada 10 casos» no prueba un imán. La pregunta es si vuelve **más que a otro precio igual de lejos que no era el POC**.

## Regla fija

- **Datos:** velas de 1 minuto SIP, sesión regular, 2016–2024, de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA y AMD. La idea habla del Nasdaq: QQQ se muestra aparte, pero deciden los ocho porque uno solo da pocos casos.
- **POC:** el volumen de cada minuto se reparte parejo entre su mínimo y su máximo, en niveles de 0,02 % del precio. El nivel con más volumen es el POC.
- **Intacto:** la sesión siguiente completa no lo tocó. Se decide a ese cierre. Cada POC cuenta una vez.
- **Vuelve:** el precio lo toca en alguna de las 5 sesiones que siguen.
- **Comparación:** 20 precios de otras sesiones del mismo activo y periodo, al mismo lado y a la misma distancia (medida en rangos diarios de 20 días), que también se negociaron en su sesión y tampoco se tocaron en la siguiente, pero que estaban lejos de su propio POC (al menos un décimo del rango). Con menos de 5 comparables, el caso se descarta.

## Las dos pruebas

| id | pregunta | medida |
|---|---|---|
| M1 imán | ¿vuelve al POC intacto más que a otro precio igual? | diferencia en puntos porcentuales |
| M2 dinero | ¿sirve como objetivo? Entrar hacia él en la apertura siguiente, salir al tocarlo o al quinto cierre | resultado − costo (`minutos.costo`) − lo mismo hacia los precios de comparación |

- El promedio de los activos de cada día es una sola observación.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes, Holm al 5 % sobre las dos. Además, la diferencia de 2016–2021 > 0 y, en M2, el neto > 0. 2025–2026 sigue sellado.
- **Barra dura:** p < 0,05/39 = 0,0013.
- Descriptivo, no decide: por distancia, por año y solo QQQ.

## Comprobado antes con precios inventados

- Precio y volumen al azar, 7.765 casos: vuelve al POC 54,1 % y al otro precio 53,9 %. La diferencia es 0,2 ± 0,5 puntos: la prueba no inventa un imán. También muestra que un 54 % de regreso sale solo por azar.
- Con un imán plantado, lo encuentra.

## Límites conocidos

- El POC sale de velas de 1 minuto, no de cada operación, y solo de la sesión regular. Las plataformas usan el futuro del Nasdaq (NQ), que opera casi todo el día; puede dar otro nivel.
- El paso «mira el order flow al llegar» no se prueba: el autor no da una regla.
- Los días de cierre anticipado no están en el panel.

## Adopción

- Solo M1 pasa: el POC intacto queda como referencia visible en los gráficos, sin peso para operar.
- M2 pasa: vigilancia **sin órdenes**; con la barra dura además, se puede proponer a Rivera un libro paper.
- Ninguna pasa: memoria de errores y lección.

## Adenda C7

Objeción: «LAB-73 ya cerró los soportes y resistencias». Respuesta: aquellos niveles salían del precio (máximos y mínimos). Este sale del volumen, y la afirmación es distinta: que el precio vuelve, no que rebota.

Objeción: «potencia insuficiente». Respuesta: M1 cuenta frecuencias sobre miles de casos y puede ver diferencias de pocos puntos. M2 es más ruidosa: un «no pasa» se leerá como «no deja dinero de forma demostrable».
