# LAB-CM3 · seguir revisando las temporalidades con la operación abierta (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic, 2:28 p. m.): «revisar respecto a varios tiempos antes de meterle siempre y el análisis también, el seguimiento de estos mientras está nuestra operación, siempre analizando esto». Escrito y subido antes de correrlo y antes de conocer LAB-CM2.

## El seguimiento

En cada vela de 5 minutos se repite la revisión de LAB-CM2 (`probable/temporalidades.py`) para cada operación abierta. Se compara con la de la entrada y se escribe qué cambió y qué haría:

- **Mantener:** al menos 4 de 7 temporalidades siguen a favor.
- **Reducir a la mitad (una vez):** quedan menos de 4 a favor.
- **Salir:** 4 o más se pusieron en contra.
- **Darse la vuelta:** lo anterior, y además la revisión aprueba el lado contrario.

Lo hacen y lo publican todas las cuentas. Solo lo **obedecen** siete gemelas nuevas («-7s»), que entran con el mismo filtro que las «-7t». La única diferencia entre las dos es el seguimiento. Las salidas propias de cada estilo siguen activas en ambas. Reglas únicas, sin variantes.

## Prueba con 2022–2024

Media por sesión de las 7 cuentas de cada grupo, costos incluidos.

- **H1:** las «-7s» ganan más que las «-7t».
- **H2:** las «-7s» ganan dinero (> 0).
- Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226, Holm sobre 2 al 5 %. El detalle por cuenta y la peor caída son descriptivos.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierto para una mejora pequeña; se informa el intervalo. La prueba decide qué grupo se usa como referencia en simulación, no autoriza dinero ni órdenes.

Objeción: «seguir más de cerca mueve más y cuesta más». Respuesta: es justo lo que se mide; el costo de cada reducción y vuelta se cobra.

```propuesta
{"id": "LAB-CM3", "mecanismo": "Cuando la tendencia de varios plazos se gira contra la posición, la razón de la entrada dejó de existir; cortar ahí limitaría las pérdidas largas", "referencia": "Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets)", "informacion": "tendencia y extremos de 7 temporalidades repetidos mientras la operación está abierta", "frecuencia": "intradía", "variantes": 1, "n_esperado": 750, "sigma": 0.0015, "efecto_esperado": 0.0001}
```
