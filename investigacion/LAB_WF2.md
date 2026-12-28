# LAB-WF2 · Las mismas ideas, mantenidas de uno a tres meses (protocolo)

Autor: Claude. Fecha: 28-dic-2026 (Lima), antes de correr. Rivera: «sigue con todos los hilos». LAB-WF1 mostró que su filtro distingue algo (8,3 pb por operación), pero el costo se lo come con plazos de 1 a 5 sesiones. El costo se paga una vez, dure lo que dure la operación.

## Regla

Igual que [LAB-WF1](LAB_WF1.md) (3.000 ideas al azar, 1994–2024, elegir cada año con los seis anteriores y seguir lo elegido el siguiente), con tres cambios fijados antes de correr:

- la operación dura 20, 40 o 60 sesiones;
- la p para elegir descuenta que las operaciones se enciman (Newey-West), también con un activo;
- el error de los meses mira seis meses hacia atrás.

## Pasa si

Las mismas tres condiciones: lo elegido gana neto (p < 0,05), gana más que lo no elegido (p < 0,05) y es positivo en 2000–2011 y en 2012–2024. Una sola corrida decide.

## Adopción

Si pasa, el experimentador suma 20, 40 y 60 sesiones a los plazos que prueba, con el mismo juez. Si no, no se agregan y no se repite con otros plazos.

## Límites conocidos

- LAB-WF1 ya se miró en estos mismos años: esta es la segunda prueba de la familia. Un paso apenas por debajo de 0,05 sería débil.
- En 2000 operar costaba más que hoy.
- Prestar acciones por meses también cuesta, y aquí no se cuenta.

```propuesta
{"id": "LAB-WF2", "mecanismo": "El costo se paga una vez por operación; si lo que el filtro distingue sigue creciendo después de la primera semana, un plazo de meses deja ganancia neta donde uno de días no", "referencia": "Novy-Marx y Velikov (2016), A Taxonomy of Anomalies and Their Trading Costs", "informacion": "proceso completo de elección de ideas mantenidas 20, 40 y 60 sesiones, repetido cada año con el pasado, 1994-2024", "frecuencia": "mensual", "variantes": 1, "n_esperado": 300, "sigma": 0.02, "efecto_esperado": 0.003}
```

## Adenda C7

Objeción: «es LAB-WF1 otra vez». Respuesta: aquella perdió por costo, y esto cambia justo cuánto pesa el costo. Si falla, la familia se cierra.
