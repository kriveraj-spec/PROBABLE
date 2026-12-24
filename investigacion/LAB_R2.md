# LAB-R2 · la «bala de plata» de ICT y dos ideas más de redes (protocolo)

Autor: Claude. Fecha: 2026-12-23. Segunda tanda del pedido de Rivera (23-dic) de aprender de YouTube e Instagram. Son las tres ideas que quedaron en la cola de `coordinacion/contexto/ideas_redes.jsonl` después de LAB-R1. Pre-registro: este archivo y `herramientas/labr2.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr2`).

## Las tres pruebas (regla fija, una sola versión de cada una)

| id | regla | fuente |
|---|---|---|
| S1 bala de plata (ICT) | Velas de 1 minuto. Entre 10:00 y 11:00 de Nueva York el precio barre el mínimo de ayer o el de 9:30–10:00. Después una vela cierra sobre el máximo de las 5 velas previas al barrido y deja un hueco (su mínimo queda sobre el máximo de dos velas antes). Comprar cuando el precio vuelve al borde del hueco, antes de las 11:00. Stop en el mínimo del barrido; objetivo en el máximo contrario más cercano (9:30–10:00 o ayer); si no llega a ninguno, salir a las 12:00. En espejo para vender. Una operación por día en cada uno de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA y AMD | Guía de Audacity Capital; es el concepto que más se repite en los videos de ICT que salieron al buscar |
| S2 Smash Day (Larry Williams) | Un día cierra bajo los mínimos de los 8 días previos y al día siguiente el precio supera el máximo de ese día: comprar en ese máximo. Al revés para vender. Sale con la señal contraria. 79 activos diarios | Rogue Quant, que probó 15 futuros de 2014 a 2024 |
| S3 lunes de caída | Lunes que cierra más de 1 % bajo su apertura y sobre la media de 200 días: comprar en la apertura siguiente. Sale en la apertura que sigue a un cierre mayor que el de dos días antes, o a los 10 días. Máximo 10 acciones, primero las que más cayeron en 5 días. 48 acciones del universo | StrategyQuant |

Las guías dejan partes a criterio de quien opera. Donde había que elegir (qué extremo barre, 5 velas para el giro, salida a las 12:00) se eligió antes de ver precios y no se probará otra versión con estos años.

## Prueba

- S1: resultado − costo (`minutos.costo`) − lo que da el azar comparable: 20 días cualquiera del mismo activo y periodo, entrando a la misma hora y lado con el mismo stop y objetivo en porcentaje. Si una vela toca el stop y el objetivo, cuenta el stop.
- S2 y S3: resultado diario de la posición − costo − lo que da tener ese activo un día cualquiera del mismo periodo. Los cortos pagan préstamo del 1 % anual.
- El promedio de los activos de cada día es una sola observación.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes, Holm al 5 % sobre las tres. Además, exceso de 2016–2021 > 0, y exceso y neto de 2022–2024 > 0. 2025–2026 sigue sellado.
- **Barra dura:** p < 0,05/37 = 0,0014.
- Descriptivo, no decide: costo doble, sin el 10 % mejor, por año y acierto de S1 frente al azar.

## Límites conocidos

- S2: el autor eligió los 8 días mirando 2014–2024, así que 2022–2024 no es ciego para él.
- S3: el universo son empresas que siguen existiendo hoy. Por eso se compara con tener la misma acción y no con cero.
- Con precios inventados al azar, S1 da un exceso bruto de −0,6 ± 0,6 pb: la prueba no regala ganancia.

## Adopción

Igual que LAB-R1: pasar Holm da vigilancia **sin órdenes**; pasar además la barra dura permite proponerle a Rivera un libro paper. Si no pasa: memoria de errores, lección y menos confianza en la fuente.

## Adenda C7

Objeción: «LAB-72 y LAB-73 ya cerraron las velas de 1 minuto». Respuesta: ninguna de sus reglas usaba barrido, hueco y hora juntos, y es lo que más se enseña. La expectativa sigue siendo baja: el costo es de unos 2,5–3 pb.

Objeción: «Así no opera un trader de ICT, que además mira el contexto». Respuesta: cierto. Lo que no se puede escribir como regla no se puede comprobar ni programar.
