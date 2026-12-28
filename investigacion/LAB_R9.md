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

- USD/JPY por minuto, precio de venta, de [HistData](https://www.histdata.com/). Entrada y salida al primer precio del minuto; si no hubo, el primero de los cinco siguientes. Tokio no cambia de hora.
- **Deciden 2004–2015**, en dos mitades: 2004–2009 y 2010–2015. De 2016 a 2024 solo se describe. 2025–2026 sigue sellado.
- **Costo:** 2 pips en 2004–2009, 1 en 2010–2015 y 0,4 desde 2016, más 0,2 de deslizamiento. Son redondeos del margen de 18 días sueltos de Dukascopy (ninguno de 2008, 2009 ni 2011–2014).
- **Exceso** = operación − costo − lo que da la misma regla el mismo día de la semana sin pagos, en los mismos años. Los pagos que caen en fin de semana se adelantan al viernes, y así el viernes no sesga.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las dos.
- **Además hace falta:** exceso positivo en las dos mitades y neto positivo. **Barra dura:** p < 0,05/53 = 0,0009.
- Si a más del 5 % de los días de un tramo le faltan precios, no se juzga.

## Límites conocidos

- 2004–2015 no lo miró el autor del video, pero la idea es conocida y hay estudios académicos sobre el precio de las 09:55 que incluyen parte de esos años. Que se repita ahí confirma menos que años nuevos de verdad.
- El stop se mira con el precio de venta, sin sumar el margen: puede saltar un poco antes en la realidad.
- El margen es fijo por tramo y el de verdad cambia cada día. Otro bróker puede costar más, y Alpaca no ofrece divisas.

## Comprobado antes con precios inventados

849 casos deciden. Con un ruido supuesto de 8 pb por operación y un costo supuesto de 1,2 pb, 100 historias al azar dan −1,2 pb por operación, justo el costo, y no pasa ninguna. Con 1 pb de ganancia neta plantado se detecta en 87 de 100; con 2 pb, en 100 de 100. Antes de escribir esto no se miró ningún resultado.

**Cambio de fuente, antes de cualquier resultado.** La primera versión usaba Dukascopy. Un sondeo que solo miró el margen y el número de minutos mostró que limita las descargas (son miles de archivos) y que en tres días de 2004 el precio de compra era igual o menor que el de venta, lo que habría inflado la ganancia. HistData da un archivo por año.

**La hora, antes de cualquier resultado.** La página de HistData dice que sus horas son UTC−5 fijas, sin horario de verano. No es así: el precio salta con el informe de empleo de EE. UU. a las 08:30 de la fuente en invierno y en verano, de 2004 a 2024 (en 2020 el salto de verano es demasiado chico para decidir). Con reloj fijo saltaría a las 07:30 en verano. Se leen como hora de Nueva York; de lo contrario, más de medio año habría quedado corrido una hora.

## Adopción

Pasar Holm da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores y menos confianza en la fuente.

## Adenda 2 · seguimiento sin órdenes desde enero de 2027

Escrita el 28-dic-2026, antes de que exista ese mes. `herramientas/gotobi_vivo.py` corre con el investigador y, cuando HistData publica un mes completo, anota cada día hábil de martes a viernes con la regla G2 sin cambios: 03:00 a 09:55 de Tokio, costo de 0,6 pips. El exceso resta lo que da un día sin pago del mismo día de la semana dentro de lo seguido. 2025–2026 no se mira.

**Se juzga una vez, con 24 meses.** Exceso cero o negativo: se descarta. Exceso positivo con p < 0,05: se propone a Rivera. En medio: no demostrado. Con unos 120 casos solo se vería bien una ventaja de unos 6 pb o más, así que lo más probable es «no demostrado». Antes de los 24 meses las cifras solo describen.

## Las otras seis ideas de la primera lectura

No se prueban. El cruce del MACD y las bandas de Bollinger (Kevin Davey), la CRT (Algovibes) y el rango de apertura con zona de demanda ya se parecen a LAB-78, LAB-R1 y LAB-68, y en las tres primeras el propio autor muestra resultados flojos. El rango de apertura con hueco y el modelo de cinco pasos dejan a ojo qué vela es «impulsiva» o qué bloque vale.

## Adenda C7

Objeción: «LAB-M03 ya probó gotobi y no pasó». Respuesta: usaba un precio al día del BCE, que se toma muchas horas después de las 09:55 de Tokio; su propia lección dice que no se infiera nada de lo que pasa a minutos.

## Adenda 1 · ataque a G2, escrita después del resultado y antes del ataque

G1, la idea del video, no pasa. G2 pasa con la barra dura (+4,3 pb de exceso, 2004–2015). Antes de creerlo se ataca con `herramientas/labr9b.py`, una sola vez. **Aguanta solo si cumple todo:**

1. Con el doble de costo gana en las dos mitades y el neto es positivo.
2. Sin el 5 % de operaciones que más ganaron, el exceso sigue positivo.
3. Entrando y saliendo 5 minutos tarde gana en las dos mitades.
4. Entrando a las 02:00, 04:00 o 05:00 gana en las dos mitades.
5. El día hábil anterior y el siguiente al pago dan menos de la mitad.
6. Gana en 8 o más de los 12 años.

Se describen además otras horas de entrada y salida, cada año y cada día de pago. No se elige una hora mejor con esto.
