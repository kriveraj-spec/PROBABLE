# Cerebro integrado

Se compara la regresión de v1, la autocalibración de v2 y el jurado de v3. La revisión en sombra conserva las decisiones originales y no manda órdenes.

## cerebro-v1 (LAB-59)

Generado 2026-12-18 16:54 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|
| 12:45 | MSFT | SUBE | a 5 días | +70.0 | 55 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 12:45 | IWM | SUBE | a 5 días | +69.0 | 53 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 12:45 | GLD | SUBE | a 5 días | +77.7 | 54 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; por encima de R1 (+) o por debajo de S1 (−) |
| 12:45 | FCX | SUBE | a 5 días | +152.9 | 52 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 12:45 | DIA | SUBE | a 5 días | +36.4 | 55 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 12:45 | CPER | SUBE | a 5 días | +42.9 | 51 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; volumen de la vela frente a lo normal |
| 12:45 | AAPL | SUBE | a 5 días | +28.7 | 54 % | cuántos activos suben hoy; posición en las bandas de Bollinger; ayer cerró en el máximo o mínimo |
| 12:45 | NVDA | SUBE | al cierre de mañana | +328.5 | 55 % | puntaje de noticias leídas; cuántos activos subieron ayer; distancia al precio medio del día (VWAP) |
| 13:15 | XLV | SUBE | a 5 días | +36.0 | 52 % | cuántos activos suben hoy; veces que tocó ese soporte; ayer cerró en el máximo o mínimo |
| 13:15 | XLK | SUBE | a 5 días | +89.5 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; veces que tocó ese soporte |
| 13:15 | XLF | SUBE | a 5 días | +40.3 | 53 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; cuerpo de la última vela (verde +, roja −) |
| 13:15 | XLE | SUBE | a 5 días | +60.5 | 54 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:15 | SPY | SUBE | a 5 días | +63.6 | 53 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:15 | SCCO | BAJA | al cierre de mañana | +221.2 | 48 % | puntaje de noticias leídas; cuántos activos suben hoy; distancia a la media de 50 velas |
| 13:15 | QQQ | SUBE | a 5 días | +84.0 | 53 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; veces que tocó ese soporte |
| 13:15 | TLT | SUBE | a 5 días | +13.5 | 49 % | cuántos activos suben hoy; veces que tocó ese soporte; posición en las bandas de Bollinger |
| 13:15 | MSFT | SUBE | a 5 días | +75.0 | 53 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; distancia a la línea de tendencia de máximos |
| 13:15 | IWM | SUBE | a 5 días | +68.4 | 51 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; veces que tocó ese soporte |
| 13:15 | GLD | SUBE | a 5 días | +84.6 | 48 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; por encima de R1 (+) o por debajo de S1 (−) |
| 13:15 | FCX | SUBE | a 5 días | +130.7 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:15 | DIA | SUBE | a 5 días | +33.9 | 52 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; volumen acumulado del día frente a lo normal |
| 13:15 | CPER | SUBE | a 5 días | +50.8 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; día de la Fed antes del anuncio |
| 13:15 | AAPL | SUBE | a 5 días | +20.7 | 51 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; volumen acumulado del día frente a lo normal |
| 13:15 | NVDA | SUBE | al cierre de mañana | +289.7 | 54 % | puntaje de noticias leídas; cuántos activos subieron ayer; fuerza frente a SPY (5 días) |
| 13:45 | XLF | SUBE | a 5 días | +33.8 | 56 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; doble suelo (+) o doble techo (−) confirmado |
| 13:45 | XLE | SUBE | a 5 días | +39.9 | 58 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:45 | TLT | esperar | esperar | +0.0 | 48 % |  |
| 13:45 | SPY | SUBE | a 5 días | +56.4 | 50 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:45 | SCCO | BAJA | al cierre de mañana | +203.9 | 46 % | puntaje de noticias leídas; cuántos activos suben hoy; veces que tocó esa resistencia |
| 13:45 | QQQ | SUBE | a 5 días | +60.6 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:45 | NVDA | SUBE | al cierre de mañana | +318.4 | 54 % | puntaje de noticias leídas; cuántos activos subieron ayer; fuerza frente a SPY (5 días) |
| 13:45 | FCX | SUBE | a 5 días | +131.4 | 47 % | cuántos activos suben hoy; posición en las bandas de Bollinger; ayer cerró en el máximo o mínimo |
| 13:45 | IWM | SUBE | a 5 días | +54.5 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; histograma del MACD |
| 13:45 | GLD | SUBE | a 5 días | +79.1 | 52 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; por encima de R1 (+) o por debajo de S1 (−) |
| 13:45 | DIA | SUBE | a 5 días | +49.7 | 54 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; volumen acumulado del día frente a lo normal |
| 13:45 | CPER | SUBE | a 5 días | +68.6 | 50 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; volumen de la vela frente a lo normal |
| 13:45 | AAPL | esperar | esperar | +0.0 | 55 % |  |
| 13:45 | XLK | SUBE | a 5 días | +68.4 | 49 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:45 | MSFT | SUBE | a 5 días | +42.4 | 51 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; posición en las bandas de Bollinger |
| 13:45 | XLV | SUBE | a 5 días | +22.5 | 50 % | cuántos activos suben hoy; ayer cerró en el máximo o mínimo; día de la Fed antes del anuncio |

### Resultado de lo que ya venció (256 decisiones; esperó el 1 %)

| Plazo | Apuestas | Acierto | Neto (pb) |
|---|---|---|---|
| al cierre de hoy | 5 | 60 % | +65.0 |

**Diagnóstico automático:** 5 apuestas, acierta 60.0 % (cuando dice sube 60 %, cuando dice baja nan %), neto +65.0 pb.
Por qué pierde:
- muestra_pequena: 5 apuestas en 1 sesiones: aún puede ser suerte o mala racha.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.23788 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 256 casos en 2 sesiones, 3 esperas y 3 retornos planos.

## cerebro-v2 (LAB-60)

Generado 2026-12-18 16:54 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.343 | -0.838 |
| al cierre de hoy | -0.502 | -0.917 |
| al cierre de mañana | -0.261 | -0.821 |
| a 5 días | -0.360 | -1.198 |

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|
| 12:45 | MSFT | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | IWM | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | GLD | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | FCX | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | DIA | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | CPER | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | AAPL | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | NVDA | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLV | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLK | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLF | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLE | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | SPY | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | SCCO | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | QQQ | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | TLT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | MSFT | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | IWM | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | GLD | esperar | esperar | +0.0 | 52 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | FCX | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | DIA | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | CPER | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | AAPL | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | NVDA | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLF | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLE | esperar | esperar | +0.0 | 48 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | TLT | esperar | esperar | +0.0 | 52 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | SPY | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | SCCO | esperar | esperar | +0.0 | 52 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | QQQ | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | NVDA | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | FCX | esperar | esperar | +0.0 | 52 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | IWM | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | GLD | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | DIA | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | CPER | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | AAPL | esperar | esperar | +0.0 | 49 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLK | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | MSFT | esperar | esperar | +0.0 | 50 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLV | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |

### Resultado de lo que ya venció (256 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.25156 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 256 casos en 2 sesiones, 256 esperas y 3 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| 2 h | 256 | 256 | 2 | +15.17 |
| al cierre de hoy | 256 | 256 | 2 | +40.16 |
| al cierre de mañana | 128 | 128 | 1 | -31.79 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.

- 12:45 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2467 en 1 sesiones previas.
- 12:45 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2543 en 1 sesiones previas.
- 12:45 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2524 en 1 sesiones previas.
- 12:45 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2560 en 1 sesiones previas.
- 12:45 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 12:45 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2580 en 1 sesiones previas.
- 12:45 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2527 en 1 sesiones previas.
- 12:45 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2656 en 1 sesiones previas.
- 13:15 XLV · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2510 en 1 sesiones previas.
- 13:15 XLK · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2599 en 1 sesiones previas.
- 13:15 XLF · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2495 en 1 sesiones previas.
- 13:15 XLE · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2555 en 1 sesiones previas.
- 13:15 SPY · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2571 en 1 sesiones previas.
- 13:15 SCCO · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2625 en 1 sesiones previas.
- 13:15 QQQ · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2602 en 1 sesiones previas.
- 13:15 TLT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2496 en 1 sesiones previas.
- 13:15 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2467 en 1 sesiones previas.
- 13:15 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2543 en 1 sesiones previas.
- 13:15 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2524 en 1 sesiones previas.
- 13:15 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2560 en 1 sesiones previas.
- 13:15 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 13:15 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2580 en 1 sesiones previas.
- 13:15 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2527 en 1 sesiones previas.
- 13:15 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2656 en 1 sesiones previas.
- 13:45 XLF · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2495 en 1 sesiones previas.
- 13:45 XLE · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2555 en 1 sesiones previas.
- 13:45 TLT · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2496 en 1 sesiones previas.
- 13:45 SPY · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2571 en 1 sesiones previas.
- 13:45 SCCO · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2625 en 1 sesiones previas.
- 13:45 QQQ · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2602 en 1 sesiones previas.
- 13:45 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2656 en 1 sesiones previas.
- 13:45 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2560 en 1 sesiones previas.
- 13:45 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2543 en 1 sesiones previas.
- 13:45 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2524 en 1 sesiones previas.
- 13:45 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 13:45 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2580 en 1 sesiones previas.
- 13:45 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2527 en 1 sesiones previas.
- 13:45 XLK · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2599 en 1 sesiones previas.
- 13:45 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2467 en 1 sesiones previas.
- 13:45 XLV · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2510 en 1 sesiones previas.

Sin entradas revisadas vencidas para medir el efecto de los frenos.

## cerebro-v3 (LAB-61)

Generado 2026-12-18 16:54 NY por `herramientas/cerebro_vivo.py`. Mira 63 cosas a la vez (gráfico de 15 min, velas y volumen, gráfico diario, otros mercados, eventos y noticias) y decide esperar o sube/baja a 2 h, al cierre de hoy, al de mañana o a 5 días. Arranca con lo aprendido en 2016–2024 y sigue aprendiendo de cada plazo que vence. Solo simulación: no opera.

β estima cuánto se cumple de la señal. Para entrar, su límite bajo debe ser positivo y la ventaja debe cubrir los costos. Esa condición por sí sola no demuestra rentabilidad.

| Plazo | β | Límite bajo |
|---|---|---|
| 2 h | -0.245 | -1.328 |
| al cierre de hoy | +0.474 | -0.597 |
| al cierre de mañana | -1.129 | -3.626 |
| a 5 días | +0.097 | -5.950 |

Jurado de rasgos: solo votan los que ya demostraron acertar en ese plazo.

- 2 h: nadie
- al cierre de hoy: lo que hizo ayer; cuántos activos subieron ayer
- al cierre de mañana: nadie
- a 5 días: nadie

### Últimas decisiones

| Hora NY | Activo | Decide | Plazo | Ventaja esperada (pb) | P(sube 2 h) | Por qué |
|---|---|---|---|---|---|---|
| 12:45 | MSFT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | IWM | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | GLD | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | FCX | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | DIA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | CPER | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | AAPL | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 12:45 | NVDA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLV | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLK | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLF | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | XLE | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | SPY | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | SCCO | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | QQQ | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | TLT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | MSFT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | IWM | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | GLD | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | FCX | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | DIA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | CPER | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | AAPL | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:15 | NVDA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLF | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLE | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | TLT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | SPY | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | SCCO | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | QQQ | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | NVDA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | FCX | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | IWM | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | GLD | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | DIA | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | CPER | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | AAPL | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLK | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | MSFT | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |
| 13:45 | XLV | esperar | esperar | +0.0 | 51 % | Ningún plazo tiene un límite inferior de calibración positivo |

### Resultado de lo que ya venció (256 decisiones; esperó el 100 %)

Esperó en todas las oportunidades.

Probabilidad de subida a 2 h, incluidas las esperas. Brier medio por sesión 0.24802 frente a 0.25000 al pronosticar 50 %. Menor es mejor. 256 casos en 2 sesiones, 256 esperas y 3 retornos planos.

### Señales archivadas por plazo

Simulación diagnóstica de seguir cada señal bruta distinta de cero, incluso al esperar. Se descuenta el costo y se promedia por sesión. Los plazos pueden tener muestras diferentes.

| Plazo | Vencidas | Esperas incluidas | Sesiones | Neto hipotético (pb) |
|---|---|---|---|---|
| al cierre de hoy | 256 | 256 | 2 | +43.14 |

### Revisión en sombra

Solo puede frenar la propuesta original. Las opiniones y la memoria de 2 h solo afectan ese plazo.

- 12:45 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 12:45 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 12:45 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 12:45 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 12:45 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 12:45 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 12:45 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 12:45 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 XLV · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2501 en 1 sesiones previas.
- 13:15 XLK · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 XLF · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 XLE · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 SPY · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 SCCO · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2470 en 1 sesiones previas.
- 13:15 QQQ · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 TLT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2519 en 1 sesiones previas.
- 13:15 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 13:15 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 13:15 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 13:15 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 13:15 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:15 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 13:15 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 XLF · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 XLE · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 TLT · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2519 en 1 sesiones previas.
- 13:45 SPY · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 SCCO · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2470 en 1 sesiones previas.
- 13:45 QQQ · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 NVDA · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 FCX · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2481 en 1 sesiones previas.
- 13:45 IWM · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 13:45 GLD · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2472 en 1 sesiones previas.
- 13:45 DIA · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 CPER · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 AAPL · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 13:45 XLK · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2461 en 1 sesiones previas.
- 13:45 MSFT · Ningún plazo tiene un límite inferior de calibración positivo. 4 opiniones comparables, Brier 0.2512 en 1 sesiones previas.
- 13:45 XLV · Ningún plazo tiene un límite inferior de calibración positivo. 3 opiniones comparables, Brier 0.2501 en 1 sesiones previas.

Sin entradas revisadas vencidas para medir el efecto de los frenos.

## Eventos con ventaja (LAB-62)

La víspera de la Fed (comprar índices de 14:00 de la víspera a 13:45 del anuncio) y las subastas largas del Tesoro (vender TLT las 5 sesiones que terminan en la subasta) proponen; el cerebro decide la fuerza (0 = no entra, 1 = completa) según la tendencia, la volatilidad y el tipo de evento. Prueba 2022–2024 (LAB-62): la señal sola ganó +61 pb por evento (p 0,01); el filtro de fuerza no mejoró a tomarlas todas (p 0,78), así que la fuerza es informativa y el tamaño de referencia es el completo.

Sin eventos en las próximas 10 sesiones.
