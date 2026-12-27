# LAB-R8 · el calendario de energía de un blog, en años que su autor no miró (protocolo)

Autor: Claude. Fecha: 2026-12-27. Rivera (26-dic): «sigue con todo», con YouTube en pausa. Pre-registro: este archivo y `herramientas/labr8.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr8`).

Fuente: [Lay Quant, «The Commodity Calendar Trade»](https://layquant.substack.com/p/the-commodity-calendar-trade). Cada mes del año tiene una compra o una venta fija. El autor la encontró separando rendimientos por mes, con datos desde 2012 (gas) y 2015 (conjunto).

## La regla, como la escribe el autor

Comprar al cierre del último día del mes anterior y vender al cierre del último día del mes. Se prueba solo la parte de energía, siete de los doce meses, porque es la que según el autor da casi toda la ganancia y la única con futuros públicos anteriores a sus años.

| mes | operación | el VIX, el día previo |
|---|---|---|
| febrero | comprar gasolina | bajó |
| abril | comprar gas natural | bajó |
| mayo | comprar gasolina | bajó |
| junio | comprar petróleo | subió |
| agosto | comprar gas natural | subió |
| noviembre | vender petróleo | subió |
| diciembre | vender gas natural | bajó |

- **G1:** las siete operaciones, todos los años.
- **G2:** solo si el VIX se movió hacia ese lado. «El día previo» se lee como la penúltima sesión del mes anterior, que ya se conoce al comprar en la última.

## Prueba

- Futuros de NYMEX que publica la EIA: petróleo desde febrero de 1985, gasolina y gas desde febrero de 1994 (antes falta el segundo contrato). VIX desde 1990.
- El rendimiento del mes usa **un mismo contrato**: el segundo al cierre del mes anterior es el primero al cierre de este. Así no se cuenta como ganancia el salto entre contratos.
- **Deciden los años hasta 2011**, en dos mitades: hasta 2000 y 2001–2011. De 2012 a 2024 solo se describe.
- Exceso = resultado de la operación − 20 pb de costo − lo que da ese producto un mes cualquiera de esos años.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las dos.
- **Además hace falta:** exceso positivo en las dos mitades y neto positivo. **Barra dura:** p < 0,05/51 = 0,0010.
- 2025–2026 sigue sellado.

## Límites conocidos

- Son futuros, no los fondos del autor. Los fondos apalancados pierden más por el camino.
- Los fondos USO, UGA y UNG cambian de contrato a mitad de mes; aquí se mantiene uno solo.
- Son pocos casos y muy movidos: unas 131 operaciones deciden, así que un efecto menor de unos 250 pb por mes difícilmente se distinguiría del azar.
- La EIA publica estos futuros hasta el 5 de abril de 2024. No afecta a los años que deciden.
- A la gasolina de 1994–2006 le faltan días. Un mes solo cuenta si hay precio en su último o penúltimo día hábil y en los del mes anterior; si no, podría mezclar dos contratos.

Antes de escribir esto se bajaron los precios para comprobar el formato: fechas, huecos, movimiento típico y extremos de todos los meses juntos. No se miró qué mes del año gana.

## Comprobado antes con precios inventados

Con los mismos meses y el mismo movimiento típico de cada producto, 100 historias al azar dan −11 ± 10 pb por operación, compatible con lo que cuesta (20), y pasa 1. Con 300 pb plantados en cada operación se detecta en 71 de 100; con 500 pb, en 100 de 100.

## Adopción

Pasar Holm da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores y menos confianza en la fuente.

## Leídas y no probadas

Compra de debilidad en el Nasdaq 100 (el autor ya usó 2007–2026 y depende de órdenes con límite que un dato diario no confirma), gas natural de The Rogue Quant y la regla de Connors de 2009 de Alpha Algo (sus reglas completas son de pago) y los efectos de calendario de CXO Advisory (el cambio de mes, las semanas de la Fed y los feriados ya se probaron aquí, o el propio blog dice que no aguantan).

## Adenda C7

Objeción: «LAB-75 ya probó USO y UNG». Respuesta: miraba el cambio de contrato de unos días al mes; esto es la estación del año. Objeción: «la estación ya está en el precio del futuro». Respuesta: es justo lo que se mide; si está, el resultado será cero menos costos.
