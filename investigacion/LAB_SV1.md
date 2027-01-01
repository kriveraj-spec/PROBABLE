# LAB-SV1 · Salirse sin miedo y volver a entrar (protocolo)

Escrito el 31 de diciembre de 2026 (Lima), antes de correr nada con precios reales. Rivera, 31-dic, 21:33: «Q no tenga miedo a salirse de las operaciones y volver a meterse».

## Qué falta medir

LAB-CR1 y LAB-CR2 midieron salir antes sin volver: no gana. LAB-CM3 midió volver en otra cuenta, con entradas distintas, y perdió por los costos de más. Falta la pareja completa sobre la misma idea: salir cuando el gráfico se pone en contra y volver si la apoya otra vez, con el mismo objetivo y el mismo plazo.

## La regla

Las entradas y el plan son los de la cuenta de todos los mercados. En cada vela de 30 minutos cerrada, con las seis señales de `probable/criterio.py`:

- **Salir** si quedan S señales a favor o menos. El dinero pasa a SPY.
- **Volver** si hay cuatro o más, el gráfico no está roto y lo que falta hasta el objetivo es al menos tres veces la ida y vuelta. Cada vuelta estrena freno a un movimiento normal. Máximo tres vueltas y nunca después del plazo de partida.

Se comparan 8 reglas: S 1 o 2; salir solo perdiendo o siempre; volver solo de su propia salida o también después de su freno o su gráfico roto.

Cada vuelta paga vender y comprar el activo y además comprar y vender SPY.

## Examen

48 activos de bolsa, velas SIP de 30 minutos. Con las operaciones de 2016–2021 cuyo plazo acaba antes de 2022 se escoge una regla: la de mayor media diaria. Esa sola se examina en 2022–2024. De 2025 en adelante no se baja nada. Esos tres años ya se miraron en LAB-CR2 y en `casos.py`, con otras preguntas; no es un examen del todo virgen.

- **Contra el plan**, operación por operación.
- **Contra salir y volver a ciegas:** la misma regla con las señales de otra fecha (media de tres).
- Se informa también contra salir igual y no volver, para saber qué suma la vuelta.

Bootstrap por días en bloques de 20, semilla 11227. Pasa si el peor p de las dos primeras es menor de 0,05 y mejora antes y después de julio de 2023.

Una primera corrida con 16 reglas se detuvo sin ver resultados: eran demasiadas para el control de propuestas del proyecto. Quedaron 8.

## Qué se hace con el resultado

Rivera pidió que lo haga, y es dinero simulado. Un tercio de las entradas nuevas de bolsa de la cuenta simulada nueva usará la regla escogida, pase o no, y anotará al lado qué habría hecho el plan. Si no pasa, el informe lo dice y no se extiende a más operaciones. Las coins no entran: cada vuelta cuesta ahí más de 50 pb de comisión y no está medido.

## Adenda C7

Objeción: «ya se sabe que salir antes no gana». Salir solo, sí; la vuelta puede recuperar lo que la salida deja escapar, o solo pagar más costos. Otra: «8 reglas son muchas». Se escoge con otros años y se examina una, por eso la ficha dice una variante.

```propuesta
{"id": "LAB-SV1", "mecanismo": "Salir cuando el gráfico se pone en contra corta la pérdida y volver cuando apoya otra vez evita perderse el resto del movimiento; gana solo si el tramo evitado baja más de lo que cuesta la ida y vuelta", "referencia": "Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets)", "informacion": "precio, volumen y mercado general en velas SIP de 30 minutos durante el plazo de la operación, y SPY como destino del dinero", "frecuencia": "30 minutos", "variantes": 1, "n_esperado": 750, "sigma": 0.003, "efecto_esperado": 0.0003}
```
