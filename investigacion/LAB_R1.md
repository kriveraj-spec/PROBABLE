# LAB-R1 · cuatro ideas que se enseñan en YouTube y blogs de trading (protocolo)

Autor: Claude. Fecha: 2026-12-23. Pedido de Rivera (23-dic): que PROBABLE aprenda de lo que explican los traders en YouTube, Instagram y otras redes, lo desarrolle y lo implemente. Es la primera tanda de esa fuente. Pre-registro: este archivo y `herramientas/labr1.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr1`).

Ninguna de las cuatro está en `errores.json` con esta regla. Todas son de la familia «reversión», que ya falló muchas veces (LAB-1, LAB-15, LAB-73, LAB-78): la expectativa es baja.

## Las cuatro pruebas (regla fija, una sola versión de cada una)

| id | lo que enseñan | regla | dónde se vio |
|---|---|---|---|
| R1 cierre en el mínimo (IBS) | Cuando el día cierra pegado a su mínimo, al día siguiente rebota | IBS = (cierre − mínimo) / (máximo − mínimo). Si IBS < 0,10, comprar al cierre y vender al cierre siguiente. 22 fondos de acciones | Video de Quantified Strategies (kc4jxkrYG4Q); regla y cifras de Quantpedia (21-dic-2026) sobre Pagonidis (2013) |
| R2 martes de rebote | Un lunes flojo suele traer un martes fuerte | Si el lunes cierra más abajo que la sesión anterior, comprar al cierre del lunes y vender al cierre siguiente. 22 fondos de acciones | Video «Turnaround Tuesday» (gygUx0KH49Q); la regla exacta del autor es de pago, esta es la versión simple |
| R3 barrido de liquidez (CRT, Turtle Soup) | El precio rompe el extremo de la vela anterior para «cazar stops» y se da la vuelta | Rompe un solo extremo de la vela diaria anterior y cierra dentro de ella: operar contra la ruptura, del cierre al cierre siguiente. 79 activos, compra y venta | Videos xzSFYcgKiao (dice acertar 75 %) y d1hcuEVPTKU; reglas en eltraderfinanciado.com |
| R4 «Oops» de Larry Williams | Una apertura exagerada que se arrepiente | Abre bajo el mínimo de ayer y vuelve a tocarlo: comprar en ese precio y vender al cierre del día. Al revés arriba. 79 activos | Video de Unger Academy, con transcripción en ungeracademy.com |

De los videos solo se leyó la ficha (título y descripción) o el artículo que los acompaña, no el audio. R3 y R4 simplifican la salida: los autores usan objetivo y stop. LAB-73 ya mostró que objetivo y stop no cambian el resultado si la dirección no acierta.

## Prueba

- 79 activos de `probable.dias`, barras diarias SIP ajustadas (`lab65.barras`). 2025–2026 sellado.
- Resultado por operación: signo × (rendimiento − media del mismo tramo en días sin señal de ese activo y periodo) − costo. Restar la media evita premiar que el mercado suba.
- Costo: `lab39.costo` ida y vuelta; los cortos pagan préstamo del 1 % anual.
- Los activos se mueven juntos: el promedio de cada día es una sola observación.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes, Holm al 5 % sobre las cuatro. Además, exceso de 2016–2021 > 0, y exceso y neto de 2022–2024 > 0.
- Descriptivo, no decide: acierto frente a entrar cualquier día, costo doble, sin el 10 % mejor, por año, y entrando en la apertura siguiente.
- **Barra dura:** p < 0,05/34 = 0,0015 (30 ideas de fechas anteriores y estas cuatro).

## Límite conocido

2022–2024 no es ciego para R1: Quantpedia publicó que la compra siguió ganando entre 2013 y 2026, sin contar costos. Si R1 pasa, no cuenta como descubrimiento propio: dice que aguanta nuestros costos y nuestros fondos. La prueba limpia es lo que ocurra desde hoy.

## Adopción

- Pasa Holm: vigilancia en vivo **sin órdenes**, con umbral escrito antes de empezar.
- Pasa Holm y la barra dura: se propone además un libro paper con placebo, que Rivera decide.
- No pasa: memoria de errores, lección, y baja la confianza en la fuente. No se prueban variantes de la misma regla con estos años.

## Adenda C7

Objeción: «La familia reversión está agotada». Respuesta: cierto, y por eso se gasta una sola prueba con regla fija de cada idea. IBS y Oops son las dos que tienen números publicados por terceros.

Objeción: «Al cierre no se puede conocer el IBS exacto y a la vez comprar a ese precio». Respuesta: cierto. Se informa también la entrada en la apertura siguiente; si la ventaja solo existe al cierre, se dirá.

Objeción: «Elegir ideas populares es elegir a los sobrevivientes». Respuesta: por eso el juicio es contra entrar cualquier día y con corrección por las cuatro.
