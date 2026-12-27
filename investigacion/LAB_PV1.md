# LAB-PV1 · ¿Puede PROBABLE prever qué precios tocará el gráfico? (protocolo)

Escrito el 27 de diciembre de 2026, antes de ver ningún resultado. Pedido de Rivera (26-dic, 23:07 de Lima): «tienes que preveer, osea innovar y estar ahi metido en los graficos, comparaciones, simulaciones y todo ello».

## Qué es nuevo

Lo ya probado preguntaba si sube o baja (no se sabe), qué figura se dibuja (no ayuda) y si el máximo del día ya se hizo (LAB-OJ1, sí se sabe). Aquí la pregunta es otra: **para cada precio de arriba y de abajo, ¿lo tocará antes del cierre de hoy o del de mañana?** Y con eso, si conviene entrar ya o dejar una orden a mejor precio.

## Datos

- 79 activos, velas SIP de 15 minutos, 2016–2024. 2025 en adelante sigue sellado.
- Se mira a las 10:30, 11:30, 12:30, 13:30, 14:30 y 15:15 de Nueva York, solo en sesiones enteras. Lo de abajo es lo de arriba con el gráfico de cabeza.
- Distancias medidas en «movimientos normales» del activo para el tiempo que queda (volatilidad previa mezclada con la de la sesión). Hasta mañana se suma la noche típica y una sesión más.

## Formas de contestar

1. Bases, que no miran el dibujo: `curva` (cuántas veces llegó ese activo tan lejos, a esa hora y en ese sentido), `riesgo` (la curva corregida por cuánto se mueve y se negocia hoy) y el promedio de las dos.
2. `parecidos`: los 1.000 momentos más parecidos entre hasta 120.000 de otros días y activos, comparando 12 rasgos del gráfico. Corrige la curva por lo que hicieron esos frente a todos.
3. `modelo`: árboles con los 22 detalles de los ojos.
4. `mezcla`: promedio de 2 y 3.

Aprende en 2016–2020, **elige en 2021 una sola forma y la mejor base por plazo**, vuelve a aprender hasta 2021 y **se juzga una vez en 2022–2024**.

## Pruebas

Error: Brier medio de cinco distancias (0,25; 0,5; 1; 1,5 y 2 movimientos normales).

- **H1:** hasta el cierre de hoy, la forma elegida se equivoca menos que la mejor base.
- **H2:** lo mismo hasta el cierre de mañana.
- **H3:** qué toca primero, medio movimiento normal arriba o abajo, hasta el cierre de mañana. Se compara con la frecuencia de siempre. Es dirección disfrazada; se espera que no pase.
- **H4:** a las 10:30, en vez de comprar (o vender) ya, dejar la orden en la distancia más lejana (hasta 1) con 60 % o más de probabilidad de tocarse. Se cumple solo si el precio la pasa por 1 pb. Si no, se entra al cierre. Mejora media del precio en pb mayor que cero.

Cada sesión vale una observación. Bootstrap por bloques circulares de 10 sesiones, semilla 81227, unilateral, Holm sobre 4 al 5 %. No se cambian rasgos, distancias ni umbrales después de mirar.

## Cómo se leerá

- H1 y H2 dicen que mirar el gráfico mejora la previsión de recorrido, no que se gane dinero. Un ensayo con precios inventados al azar, antes de tocar datos reales, enseñó que ganarle solo a la `curva` pasa sin que haya nada que leer (0,3 a 0,5 % de mejora): basta con corregir cuánto se mueve el día. Por eso la base incluye `riesgo`.
- H4 es la única que habla de dinero. Si el precio es un paseo al azar, lo que se ahorra cuando la orden se cumple se pierde cuando no. No descuenta comisiones, que son iguales en los dos casos.
- Mejora de H1 o H2 menor del 1 %: se anota y no se adopta, aunque pase.

## Adopción (solo en sombra, en un PR que revisa Rivera; sin órdenes)

- H1 o H2 pasan con 1 % o más: el observador publica el mapa de precios probables y se califica cada día.
- H4 pasa: se anota en sombra «entrar ya o esperar a tal precio». Si no, PROBABLE no debe prometer que esperar mejora la entrada.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: la σ de 0,02 es prudente. En LAB-OJ1, con el mismo tipo de medida, una mejora de 0,0016 salió con t de 3,5, así que 0,002 debería verse. No hay gasto ni operación detrás, y un «no pasa» se leerá como «no demostrado».

Objeción: «2022–2024 ya se miró muchas veces». Respuesta: nunca con esta pregunta, y la forma se elige en 2021. El vivo lo confirma o lo desmiente.

```propuesta
{"id": "LAB-PV1", "mecanismo": "La volatilidad se agrupa y sigue un horario, así que el recorrido que queda depende de lo que el gráfico ya hizo; el precio podría volver a niveles cercanos si quien da liquidez cobra por absorber prisas", "referencia": "Andersen y Bollerslev 1997 (Intraday periodicity and volatility persistence, J. Empirical Finance); Lo, MacKinlay y Zhang 2002 (Econometric models of limit-order executions, J. Financial Economics)", "informacion": "velas SIP de 15 minutos de 79 activos: recorrido hasta el cierre de hoy y de mañana", "frecuencia": "intradía", "variantes": 4, "n_esperado": 740, "sigma": 0.02, "efecto_esperado": 0.002}
```

## Corrección del 27 de diciembre, después de la primera corrida

Codex señaló dos fugas pequeñas: el aprendizaje «hasta mañana» usaba como respuesta la primera sesión del tramo siguiente, y el perfil horario usado para elegir en 2021 incluía 2021. Se quitan las dos y se repite la corrida entera, sin cambiar nada más. Si acaso favorecían al método, que ya no se adoptaba. La repetición dio las mismas cuatro conclusiones: H1 y H4 iguales, H2 de −0,03 a −0,04 % y H3 de −0,17 a −0,15 %.
