# LAB-R9 · dólar y yen en los días de pago de Japón, minuto a minuto (protocolo)

Autor: Claude. Fecha: 2026-12-27. Rivera (27-dic): «hagamos lo de yt tmb» y «tienes mi si para seguir averiguando… q no pare». Pre-registro: este archivo y `herramientas/labr9.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr9`).

Es la primera idea que PROBABLE saca de un video: [Algovibes, minuto 2:47](https://www.youtube.com/watch?v=5JrP-Abm0bg). Las empresas japonesas pagan al extranjero los días que terminan en 5 o 0 (*gotobi*). Compran dólares antes de las 09:55 de Tokio, cuando los bancos fijan el precio del día; después esa compra se acaba.

## Las reglas

| | operación | de dónde sale |
|---|---|---|
| **G1** | vender USD/JPY a las 09:55 de Tokio, cerrar a las 10:30, stop 12 pips más arriba | el video (dice +2,35 pips netos, 58 % de acierto, 2016–2026) |
| **G2** | comprar a las 03:00 de Tokio, cerrar a las 09:55, de martes a viernes | [Bessho, Sugimoto y Suzuki](https://arxiv.org/abs/2301.13204) (2018–2020) |

Día de pago: el 5, 10, 15, 20, 25 y 30; si no es hábil en Japón, el hábil anterior. Días hábiles: calendario de la bolsa de Japón.

## Prueba

- USD/JPY por minuto, compra y venta, de Dukascopy. Entrada y salida al primer precio del minuto. Tokio no cambia de hora.
- **Deciden 2004–2015**, en dos mitades: 2004–2009 y 2010–2015. De 2016 a 2024 solo se describe. 2025–2026 sigue sellado.
- **Costo:** la diferencia real entre compra y venta de ese día (G1 al salir, G2 a las 09:55) más 0,2 pips.
- **Exceso** = operación − costo − lo que da la misma regla el mismo día de la semana sin pagos, en los mismos años. Los pagos que caen en fin de semana se adelantan al viernes, y así el viernes no sesga.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las dos.
- **Además hace falta:** exceso positivo en las dos mitades y neto positivo. **Barra dura:** p < 0,05/53 = 0,0009.
- Si a más del 5 % de los días de un tramo le faltan precios, no se juzga.

## Límites conocidos

- 2004–2015 no lo miró el autor del video, pero la idea es conocida y hay estudios académicos sobre el precio de las 09:55 que incluyen parte de esos años. Que se repita ahí confirma menos que años nuevos de verdad.
- El stop se mira con el precio de venta, sin sumar el margen: puede saltar un poco antes en la realidad.
- El margen es el de Dukascopy. Otro bróker, y Alpaca no ofrece divisas, puede costar más.

## Comprobado antes con precios inventados

849 casos deciden. Con un ruido supuesto de 8 pb por operación y un costo supuesto de 1,2 pb, 100 historias al azar dan −1,2 pb por operación, justo el costo, y no pasa ninguna. Con 1 pb de ganancia neta plantado se detecta en 87 de 100; con 2 pb, en 100 de 100. Antes de escribir esto no se miró ningún precio.

## Adopción

Pasar Holm da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores y menos confianza en la fuente.

## Las otras seis ideas de la primera lectura

No se prueban. El cruce del MACD y las bandas de Bollinger (Kevin Davey), la CRT (Algovibes) y el rango de apertura con zona de demanda ya se parecen a LAB-78, LAB-R1 y LAB-68, y en las tres primeras el propio autor muestra resultados flojos. El rango de apertura con hueco y el modelo de cinco pasos dejan a ojo qué vela es «impulsiva» o qué bloque vale.

## Adenda C7

Objeción: «LAB-M03 ya probó gotobi y no pasó». Respuesta: usaba un precio al día del BCE, que se toma muchas horas después de las 09:55 de Tokio; su propia lección dice que no se infiera nada de lo que pasa a minutos.
