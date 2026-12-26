# Cerebro integrado

Se compara la regresión de v1, la autocalibración de v2 y el jurado de v3. La revisión en sombra conserva las decisiones originales y no manda órdenes.

## cerebro-v1 (LAB-59)

Generado 2026-12-25 18:33 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (663 decisiones; esperó el 5 %)

| Plazo | Apuestas | Acierto | Neto (pb) |
|---|---|---|---|
| 2 h | 1 | 0 % | -29.0 |
| a 5 días | 128 | 88 % | +291.1 |
| al cierre de hoy | 34 | 41 % | -7.1 |
| al cierre de mañana | 167 | 54 % | -10.9 |

**Diagnóstico automático:** 330 apuestas, acierta 65.8 % (cuando dice sube 79 %, cuando dice baja 17 %), neto +106.5 pb.
Por qué pierde:
- muestra_pequena: 330 apuestas en 6 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: activo TLT: 21 % en 19; activo GLD: 23 % en 22.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.25035 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 659 casos en 6 sesiones, 35 esperas y 9 retornos planos.

## cerebro-v2 (LAB-60)

Generado 2026-12-25 18:33 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.354 | -0.798 |
| al cierre de hoy | -0.508 | -0.915 |
| al cierre de mañana | -0.270 | -0.812 |
| a 5 días | -0.364 | -1.217 |

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (663 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.24903 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 659 casos en 6 sesiones, 659 esperas y 9 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| 2 h | 659 | 659 | 6 | -3.55 |
| al cierre de hoy | 656 | 656 | 6 | +2.88 |
| al cierre de mañana | 623 | 623 | 5 | -15.48 |
| a 5 días | 128 | 128 | 1 | +291.05 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.


Sin entradas revisadas vencidas para medir el efecto de los frenos.

## cerebro-v3 (LAB-61)

Generado 2026-12-25 18:33 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.242 | -1.216 |
| al cierre de hoy | +0.420 | -0.617 |
| al cierre de mañana | -1.111 | -3.583 |
| a 5 días | +0.109 | -6.030 |

Jurado de rasgos: solo votan los que ya demostraron acertar en ese plazo.

- 2 h: nadie
- al cierre de hoy: lo que hizo ayer; cuántos activos subieron ayer
- al cierre de mañana: nadie
- a 5 días: nadie

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (663 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.24923 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 659 casos en 6 sesiones, 659 esperas y 9 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| al cierre de hoy | 656 | 656 | 6 | +3.08 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.


Sin entradas revisadas vencidas para medir el efecto de los frenos.

## Eventos con ventaja (LAB-62)

La víspera de la Fed (comprar índices de 14:00 de la víspera a 13:45 del anuncio) y las subastas largas del Tesoro (vender TLT las 5 sesiones que terminan en la subasta) proponen; el cerebro decide la fuerza (0 = no entra, 1 = completa) según la tendencia, la volatilidad y el tipo de evento. Prueba 2022–2024 (LAB-62): la señal sola ganó +61 pb por evento (p 0,01); el filtro de fuerza no mejoró a tomarlas todas (p 0,78), así que la fuerza es informativa y el tamaño de referencia es el completo. El rebalanceo de fin de mes (LAB-74/75, +83 pb por mes en 2022–2024, p 0,014) entra siempre completo: va contra quien haya ganado en el mes entre acciones y bonos, del cierre de 6 sesiones antes del fin de mes al último día.

| Evento | Activo | Dirección | Entra | Sale | Fuerza | Por qué |
|---|---|---|---|---|---|---|
| rebalanceo de fin de mes | SPY y TLT (y 4 pares) | largo TLT / corto SPY | cierre 2026-12-23 | 2026-12-31 | 100 % | en el mes SPY iba ganando por 173 pb: los fondos rebalancean al revés |
