# LAB-CC1 · Experto en cuándo comprar (protocolo)

Autor: Claude. Fecha: 27-dic-2026, escrito antes de ver ningún resultado. Rivera (27-dic): «quiero q te vuelvas un experto en cuando comprar… bueno PROBABLE».

## La pregunta

Comprar el índice cualquier semana ya acierta 58 %. ¿Hay momentos poco frecuentes en que comprar y mantener de uno a seis meses rinde **más que comprar un día cualquiera**? ¿Conviene esperar uno de esos momentos o comprar ya?

## Los diez momentos, fijados ahora

Todos se leen al cierre con el índice y nada más, para poder medirlos en cualquier país. Cuenta el primer día en que se cumplen y no antes de 20 sesiones desde el anterior.

| momento | regla |
|---|---|
| pánico | la volatilidad de 20 sesiones está en el 5 % más alto de su pasado y el índice, 10 % o más bajo su máximo de un año |
| cae 10 % | baja a 10 % de su máximo de un año |
| cae 20 % | baja a 20 % de su máximo de un año |
| vuelve la calma | la volatilidad cae a la mitad de su pico de 60 sesiones, si ese pico fue de pánico |
| rebote confirmado | cruza sobre su media de 50 y en las 60 sesiones previas estuvo 10 % o más bajo el máximo |
| cruce dorado | la media de 50 pasa sobre la de 200 |
| nuevo máximo | primer máximo de un año tras 60 sesiones sin ninguno |
| descanso en subida | baja 5 % desde su máximo de 60 sesiones, sobre la media de 200 |
| impulso | sube 8 % o más en 10 sesiones |
| noviembre | última sesión de octubre |

Plazos: 20, 60 y 120 sesiones. Entra al cierre siguiente.

## Datos y tramos

Índice total de EE. UU. de Kenneth French, diario desde 1926, y sus índices de Europa, Japón y Asia-Pacífico, desde 1990. Todo se mide sobre las letras del Tesoro. 2025 en adelante sigue sellado.

1. **Diseño, EE. UU. 1927–1989.** Para cada momento se toma su plazo con menor p. Sigue adelante si p < 0,05 y gana a un día cualquiera en 1927–1957 y en 1958–1989. Avanzan tres como mucho, los de menor p.
2. **Examen, 1991–2024, una sola vez,** en los cuatro mercados juntos.

**Ventaja:** rendimiento tras el momento menos el promedio de todos los días del mismo mercado y tramo. **p:** se corren todas las fechas juntas en el calendario, 5.000 veces, con el mismo salto en los cuatro mercados. Así se respeta que los pánicos vienen en racimos y llegan a todos los países a la vez. La ventaja se divide entre su propio error, sumada por semestre, porque tras un pánico todo se mueve más. En 200 mundos inventados sin ninguna ventaja, la prueba entera aprueba algo el 5 % de las veces, como debe ser; sin esa división aprobaba 9,5 %.

**Pasa** un momento si su p en el examen cumple Holm al 5 %, gana en EE. UU. y gana en al menos tres de los cuatro mercados.

## Descriptivo, no decide

- La ficha de cada momento: cuántas veces sube a 1, 3 y 6 meses, cuánto rinde y cuánto llega a caer en el camino, contra un día cualquiera.
- **¿Esperar o comprar ya?** Cada mes llega dinero nuevo. Se compara comprar ese día con guardarlo en letras hasta el siguiente momento, un año como máximo.

## Qué pasa después

- **Pasa:** se propone que PROBABLE lo use para decir «buen momento para comprar», primero solo anotando. No manda órdenes ni vota sin el sí de Rivera.
- **No pasa:** PROBABLE queda con la ficha de cada momento como información de riesgo, y con la respuesta sobre esperar o comprar ya.

## Adenda C7

LAB-1, LAB-15 y LAB-R7 probaron comprar caídas para uno a pocos días, y LAB-19 el pánico del VIX a días. Aquí el plazo es de uno a seis meses y el examen usa países no mirados con esta pregunta. Los pánicos son pocos: con unas 200 fechas solo se vería una ventaja de 3 % o más por compra. Menos que eso saldría «no demostrado», no «no existe». Noviembre es un efecto ya publicado con parte de estos años.

```propuesta
{"id": "LAB-CC1", "mecanismo": "Tras ventas forzadas y pánico, quien aún tiene dinero cobra una prima por comprar lo que otros deben soltar, y esa prima tarda meses en pagarse", "referencia": "Nagel 2012 (Evaporating Liquidity, RFS); Bouman y Jacobsen 2002 (The Halloween Indicator, AER)", "informacion": "diez momentos poco frecuentes del índice y su rendimiento de uno a seis meses, 1926–2024 y otros países", "frecuencia": "mensual", "variantes": 3, "n_esperado": 200, "sigma": 0.10, "efecto_esperado": 0.03}
```
