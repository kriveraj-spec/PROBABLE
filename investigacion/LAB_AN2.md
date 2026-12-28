# LAB-AN2 · ¿El rango que se ensancha avisa de caídas? (protocolo)

Escrito el 28 de diciembre de 2026, antes de bajar o mirar estos precios para esto. Rivera pidió leer «bajos mas bajos y altos mas altos» (28-dic, 13:57 de Lima).

## De dónde salen las dos pistas

[LAB-AN1](LAB_AN1_resultados.md) no pasó, pero su tabla sin prueba mostró dos cosas en 2022–2024 y 79 activos, a 10 sesiones:

- Tras altos más altos **y** bajos más bajos (se ensancha), el precio terminó arriba el 47,7 % de las veces y perdió 0,40 %; cualquier día, 53,1 % y +0,18 %.
- Tras altos y bajos bajando, 55,0 % y +0,42 %. LAB-DB2 había visto algo parecido a un mes.

Son vistas después de mirar entre varias formas, con activos que se mueven juntos y en solo tres años. Lo más probable es que sean suerte. Se prueban con otros precios y otros años, que no tocan esos.

## Examen

49 industrias de Kenneth French, cierres diarios del 1-jul-1926 al 31-dic-2015. La misma serpiente y las mismas formas de `probable/analisis.py`, sin cambiar ningún umbral. Como solo hay cierres, la «vela» de cada día es su cierre.

- **H1:** tras ensancharse, las 10 sesiones siguientes rinden menos que tras cualquier otra forma.
- **H2:** tras altos y bajos bajando rinden más que tras altos y bajos subiendo.

Cada sesión vale una observación (se promedian las industrias de ese día) y se agrupa de 20 en 20; bootstrap circular en bloques de 60 sesiones, semilla 81230. Holm sobre 2 al 5 %. Para pasar, además, la diferencia debe tener el mismo signo en 1926–1970 y en 1971–2015. Sin costos.

## Ensayo previo con precios inventados

- 80 mundos sin nada que leer: H1 pasó en el 1 % y H2 en el 5 %.
- Restando 0,4 % tras cada ensanche (un mundo de 12 activos y unos 31 años), H1 dio p 0,04; con 0,2 %, p 0,31. Con 49 industrias y 89 años debería notarse un efecto como el visto, pero no uno de pocos puntos básicos.

## Adopción

Si una pasa, entra a la lista de señales por vigilar en vivo, sin votar ni abrir. Si no pasa, la lectura sigue nombrando la forma y dice que no anticipa nada, y no se repite con estos datos.

## Propuesta

El revisor C7 no puso objeciones.

```propuesta
{"id": "LAB-AN2", "mecanismo": "Un rango que se ensancha refleja desacuerdo creciente entre compradores y vendedores y suele venir con más agitación; si quien no puede apostar a la baja deja el precio alto, después caería. Y tras una bajada con altos y bajos cada vez menores, quien vendió por apuro habría dejado el precio barato", "referencia": "Miller 1977 (Risk, uncertainty and divergence of opinion, J. Finance); Jegadeesh 1990 (Evidence of predictable behavior of security returns, J. Finance)", "informacion": "cierres diarios de 49 industrias de Kenneth French 1926-2015: forma de los altos y bajos de la serpiente", "frecuencia": "diaria", "variantes": 2, "n_esperado": 1100, "sigma": 0.04, "efecto_esperado": 0.004}
```
