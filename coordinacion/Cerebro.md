# Cerebro integrado

Se compara la regresión de v1, la autocalibración de v2 y el jurado de v3. La revisión en sombra conserva las decisiones originales y no manda órdenes.

## cerebro-v1 (LAB-59)

Generado 2027-01-01 15:49 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (1175 decisiones; esperó el 7 %)

| Plazo | Apuestas | Acierto | Neto (pb) |
|---|---|---|---|
| 2 h | 2 | 0 % | -34.5 |
| a 5 días | 403 | 70 % | +148.9 |
| al cierre de hoy | 40 | 48 % | -2.4 |
| al cierre de mañana | 228 | 49 % | -23.6 |

**Diagnóstico automático:** 673 apuestas, acierta 61.5 % (cuando dice sube 66 %, cuando dice baja 35 %), neto +80.9 pb.
Por qué pierde:
- muestra_pequena: 673 apuestas en 9 sesiones: aún puede ser suerte o mala racha.
- Donde más falla: activo GLD: 21 % en 42; activo TLT: 31 % en 36.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.25159 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 1171 casos en 10 sesiones, 78 esperas y 11 retornos planos.

## cerebro-v2 (LAB-60)

Generado 2027-01-01 15:49 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.345 | -0.750 |
| al cierre de hoy | -0.479 | -0.882 |
| al cierre de mañana | -0.255 | -0.797 |
| a 5 días | -0.352 | -1.198 |

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (1175 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.24987 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 1171 casos en 10 sesiones, 1171 esperas y 11 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| 2 h | 1171 | 1171 | 10 | -4.63 |
| al cierre de hoy | 1168 | 1168 | 10 | +1.62 |
| al cierre de mañana | 1039 | 1039 | 9 | -11.68 |
| a 5 días | 631 | 631 | 5 | +94.17 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.


Sin entradas revisadas vencidas para medir el efecto de los frenos.

## cerebro-v3 (LAB-61)

Generado 2027-01-01 15:49 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.239 | -1.126 |
| al cierre de hoy | +0.494 | -0.509 |
| al cierre de mañana | -1.105 | -3.581 |
| a 5 días | +0.106 | -5.956 |

Jurado de rasgos: solo votan los que ya demostraron acertar en ese plazo.

- 2 h: nadie
- al cierre de hoy: lo que hizo ayer; cuántos activos subieron ayer
- al cierre de mañana: nadie
- a 5 días: nadie

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|

### Resultado de lo que ya venció (1175 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.25005 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 1171 casos en 10 sesiones, 1171 esperas y 11 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| al cierre de hoy | 1168 | 1168 | 10 | +6.51 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.


Sin entradas revisadas vencidas para medir el efecto de los frenos.

## Eventos con ventaja (LAB-62)

La víspera de la Fed (comprar índices de 14:00 de la víspera a 13:45 del anuncio) y las subastas largas del Tesoro (vender TLT las 5 sesiones que terminan en la subasta) proponen; el cerebro decide la fuerza (0 = no entra, 1 = completa) según la tendencia, la volatilidad y el tipo de evento. Prueba 2022–2024 (LAB-62): la señal sola ganó +61 pb por evento (p 0,01); el filtro de fuerza no mejoró a tomarlas todas (p 0,78), así que la fuerza es informativa y el tamaño de referencia es el completo. El rebalanceo de fin de mes (LAB-74/75, +83 pb por mes en 2022–2024, p 0,014) entra siempre completo: va contra quien haya ganado en el mes entre acciones y bonos, del cierre de 6 sesiones antes del fin de mes al último día.

Sin eventos en las próximas 10 sesiones.
