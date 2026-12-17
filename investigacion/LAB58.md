# LAB-58 · Diagnóstico de por qué pierde el explorador y explorador-v2, que aprende de ese diagnóstico (protocolo)

Autor: Claude. Fecha: 2026-12-17. Pedido de Rivera (16-dic, noche): «haz el diagnóstico del porqué perdió y que ahora sí sepa… no solo PROBABLE… todas las simulaciones que corriste, todo que tenga diagnóstico, y que aprenda PROBABLE». Pre-registro: este archivo, `probable/explorador.py` (CONFIG v2), `probable/errores.py`, `coordinacion/contexto/errores.json` y `herramientas/lab58.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab58`).

## Memoria de errores (lo que el modelo lee solo)

`coordinacion/contexto/errores.json` resume 37 fracasos y aciertos (G01, LAB-1 a LAB-57, LAB-T*, la liga en vivo, la cuenta paper y fallos de operación). Cada uno trae sus causas con códigos fijos (costos, ruido, deriva, sesgo alcista, sin réplica, sobreajuste, confianza al revés, persigue lo último, no se adapta en el día, muestra pequeña, etc.). Cuando una idea de dirección concreta falló (por ejemplo «ir contra el RSI», «seguir la ruptura»), queda marcada. `probable/errores.py`:

- `cicatrices()`: cada marca da 10 fallos de más a esa idea en el explorador. Tiene que demostrar en vivo que ahora sí sirve.
- `diagnosticar()`: para cualquier lista de apuestas dice por qué pierde. Se usa en el informe diario del modelo propio (`coordinacion/Autoaprendiz.md`) y en el contexto que lee la tarea diaria de apuestas de Claude (`herramientas/apuesta_claude.py`), que ahora muestra «Lo que tus apuestas anteriores enseñan» y «Reglas para hoy».

## explorador-v2 (cambios que salen del diagnóstico de v1)

1. **Costos:** una idea acierta solo si gana más que el costo de ida y vuelta, no por adivinar la dirección.
2. **Rachas de suerte:** la creencia de cada idea parte del promedio de todas, con peso de 30 datos. Una racha corta ya no la pone al tope (v1 tenía la confianza al revés).
3. **Condición del mercado:** aprende por separado en 4 condiciones (SPY sube o baja en el día × mañana o tarde), partiendo de lo que sabe en general. Así puede aprender «esta idea funciona cuando el día va en baja».
4. Descarta las mezclas que quedan por debajo del promedio (v1: por debajo del 50 %).

## Prueba (2016–2024, se juzga 2022–2024)

- **Parte 1 (descriptiva):** diagnóstico de v1 en 2016–2021 (costos, sesgo, condición, confianza, franjas y activos).
- **H1:** v2 *sin* memoria de errores, cuando vota, supera a comprar siempre en las mismas ventanas **y** es neto > 0 (bootstrap por días, semilla 57, unilateral; el mayor de los dos p < 0,05).
- **H2:** v2 pierde menos que v1 (diferencia del neto por sesión, p < 0,05).
- v2 *con* memoria de errores es solo descriptivo: sus cicatrices salen de laboratorios juzgados en 2022–2024, así que en esos años ya conoce la respuesta. Su prueba verdadera es la liga en vivo.

## Adopción

- `explorador-v2` (con memoria de errores) **vota en la liga desde el 17-dic pase lo que pase**, arrancando con lo aprendido hasta 2024 (`calibraciones/lab58_explorador.json`). No toca la cuenta paper.
- La memoria de errores se amplía con cada fracaso nuevo (se edita el JSON). El diagnóstico en vivo se recalcula en cada corrida.

## Adenda C7

Objeción: «v2 se diseñó después de ver cómo perdió v1 en 2022–2024: es post-hoc». Respuesta: se acepta en parte. Los cuatro cambios son de mecanismo (costos, previa, condición) y no eligen ideas mirando esos años. Aun así, H1 y H2 se leen con cautela, y la versión con cicatrices se declara contaminada. La evidencia que cuenta es la de la liga desde el 17-dic.

Objeción: «Castigar ideas que fallaron impide que el modelo descubra que ahora funcionan». Respuesta: la cicatriz es de 10 fallos por marca, no infinita. Con el olvido de 0,999 y unas 1.000 ventanas al día, una idea que empieza a acertar en vivo recupera su lugar en pocas sesiones.
