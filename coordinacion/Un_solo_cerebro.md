# Un solo cerebro: cómo entra cada pieza y cuánto pesa

Rivera, 23-dic-2026: que todo lo pedido termine dentro de PROBABLE y que elijamos «el camino mejor hecho». Este es el camino: **una pieza nueva entra enseguida, pero pesa solo por lo que demostró con datos que no había visto.**

Código: `probable/consejo.py` (reglas) y `herramientas/consejo.py` (nube). Corre en la tanda nocturna del experimentador. Es simulación: no manda órdenes ni cambia ningún libro.

## Papeles

| papel | qué hace | hoy |
|---|---|---|
| `direccion` | puede votar sube o baja | empleo vota; Fed (78 %) y rebalanceo (68 %, y 60 % en 4 pares) pasaron su prueba y se siguen sin apostar; subastas, indicadores de TradingView, gráficos, titulares e ideas propias no |
| `extremos` | dice hasta dónde puede llegar el día | ojos (LAB-OJ1) |
| `riesgo` | dice cuánto se puede mover | rango de 2 horas (LAB-38) |
| `memoria` | contrasta razones | cuentas simuladas (LAB-CM1) |

Solo `direccion` vota. Las demás se muestran al lado de la decisión y no la cambian.

## Cómo se calcula el peso

1. Los puntos básicos medidos se encogen con una previa escéptica N(0, 2,5 pb). El error sale del que declara la prueba o del que implica su p. Si la pieza trae `evidencia_vieja` (1994–2015), se suma como otra muestra.
2. Lo calificado en vivo se suma con su propio error, desde 5 casos.
3. Cada duda abierta de una auditoría deja el peso en la mitad.
4. Vota si la probabilidad de que la ventaja media sea mayor que cero es de 80 % o más. No es su porcentaje de aciertos.
5. Lo que no pasó su prueba vale 0 hasta juntar 20 casos en vivo con p < 0,05 dividido por las piezas que lo intentan.
6. De un mismo grupo (misma causa) solo manda la más fuerte.

Los números 80 %, mitad y 20 casos son decisiones de diseño, no resultados. Se fijaron antes de la primera decisión y no se cambian mirando el marcador. La previa era de 20 pb hasta el 25-dic-2026: [LAB-CAL1](../investigacion/LAB_CAL1_resultados.md) mostró en 1994–2015 que así la certeza exageraba, y Rivera dejó en manos de Claude corregirla ([LAB-CAL2](../investigacion/LAB_CAL2_resultados.md)). Las decisiones llevan `version` 1 o 2 según la cuenta usada.

## Cómo se sabe si sirve

Cada decisión se anota antes de la entrada en `salidas/consejo.jsonl` (rama `experimentador`) y se califica con precios reales y costos. También se califican las señales con fecha que solo escucha. El marcador compara lo que apostó con hacerles caso a todas por igual. Si pesar no gana, pesar no sirve. Con unas pocas señales al mes, tardará meses en decir algo.

## Cómo sumar una pieza

Agrega un archivo `calibraciones/piezas/ID.json` en tu PR, uno por pieza:

```json
{"id": "...", "nombre": "como lo diría PROBABLE", "grupo": "misma causa", "papel": "direccion",
 "lab": "LAB-XX", "paso": false, "dudas": [],
 "evidencia": {"media_pb": 0.0, "p": 0.5, "n": 0, "tramo": "2022–2024", "nota": "de dónde sale"}}
```

- `paso`: `true` si pasó su prueba pre-registrada con la corrección por varias pruebas; `false` si no; `null` si todavía no termina.
- `evidencia`: solo el tramo que no se usó para elegirla, neto de costos. `null` si no hay.
- `regla` (opcional): si la señal tiene fecha conocida, para que se anote y se califique sola. Ver `fed.json` y `empleo.json`.
- Una idea sacada de redes o YouTube entra igual que las demás: `paso: null` hasta que se pruebe.
