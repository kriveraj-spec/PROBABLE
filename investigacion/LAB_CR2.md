# LAB-CR2 · Escoger la mejor opción en cada revisión (protocolo)

Escrito el 29 de diciembre de 2026 (Lima), antes de correr nada con precios reales. Rivera, 29-dic, 19:05: «que siempre mire […] y si probable con su criterio decide sacarla o como ps»; 19:06: «osea que escoja la mejor opcion ps».

## Qué cambia frente a LAB-CR1

LAB-CR1 decidía por señales sueltas («hoy no entraría aquí») y perdió por salir de más. Aquí no hay señal que mande. En cada situación se compara lo que dejó cada opción en operaciones que estaban igual y se escoge la mayor. Si ninguna fue claramente mejor, se sigue con el plan.

## Las opciones

Las entradas y el plan de partida son los de la cuenta de todos los mercados. En cada vela de 30 minutos cerrada:

- **Dejar:** seguir con su objetivo, su freno y su plazo.
- **Sacar:** vender ya y pasar el dinero a SPY.
- **Cuidar:** acercar el freno a medio movimiento normal del precio.
- **Correr:** alejar el objetivo un movimiento normal y dejar el freno a un movimiento normal.

El freno solo se acerca. Si el plan sale por freno, por plazo o porque el gráfico dejó de darle la razón, no se discute; si sale por llegar al objetivo, se puede dejar correr, salvo que ese día también se acabe el plazo o el gráfico se rompa. «Cambiarse a otra» se mide contra SPY, que es adonde va el dinero libre de la cuenta; ninguna lectura ha demostrado saber cuál otra operación es mejor. Todas las opciones acaban en una venta, así que el costo de vender es el mismo. No se cuenta la comisión de pasar a SPY.

## Las situaciones

90 por plazo: seis tramos de camino recorrido hacia el objetivo, cinco de señales a favor (las seis de `probable/criterio.py`) y tres de plazo gastado. Fijadas de antemano en `probable/opciones.py`.

Una opción gana solo si dejó más que el plan con al menos 3 errores estándar, 100 operaciones y 20 semanas. Cada semana cuenta como una observación.

## Examen

48 activos de bolsa, velas SIP de 30 minutos. Aprende con las operaciones de 2016 a 2021 cuyo plazo entero acaba antes de 2022, para que ninguna opción use precios del examen. Se examina una sola vez con las abiertas de 2022 a 2024. De 2025 en adelante no se baja nada.

- **Contra el plan fijo**, operación por operación.
- **Contra escoger a ciegas:** la misma tabla con las señales de otra fecha (media de tres).

Bootstrap por días en bloques de 20, semilla 81241. Pasa si el peor p de las dos comparaciones es menor de 0,05 y mejora antes y después de julio de 2023. Es una sola variante.

Una primera corrida se detuvo sin ver resultados para corregir dos fallas que halló la revisión del código: operaciones de fines de 2021 que podían usar precios de 2022, y correr por encima del gráfico roto.

## Qué se hace con el resultado

Rivera pidió que el criterio decida, así que decidirá en un tercio de las operaciones nuevas de bolsa de la cuenta simulada, pase o no. El resto sigue con su plan. En cada una de las que maneja se anota cuándo y a cuánto habría salido con el plan. Si no pasa, el informe lo dice y no se extiende a más operaciones.

## Adenda C7

Objeción: «si LAB-CR1 falló, esto falla igual». Puede ser: usa las mismas señales y parte de los mismos años para aprender. Lo distinto es que apartarse del plan exige evidencia de cada opción, y que el examen son años que LAB-CR1 no miró. Otra: «con 540 comparaciones algo saldrá por azar». Con 3 errores estándar se espera menos de una, y el examen es aparte.

```propuesta
{"id": "LAB-CR2", "mecanismo": "El valor de seguir en una operación depende de cuánto avanzó, de la fuerza del gráfico y del tiempo que queda; comparar lo que dejó cada opción en la misma situación evita salir por dudas que no cuestan", "referencia": "Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets); Longstaff y Schwartz 2001 (Valuing American options by simulation, Review of Financial Studies)", "informacion": "precio, volumen y mercado general en velas SIP de 30 minutos mientras la operación está abierta, y SPY como destino del dinero", "frecuencia": "30 minutos", "variantes": 1, "n_esperado": 750, "sigma": 0.003, "efecto_esperado": 0.0003}
```
