# LAB-78 · replay ciego diario de gráficos: 24 estrategias × 79 activos (protocolo)

Autor: Claude. Fecha: 2026-12-22. Rivera (22-dic, por voz): «que sea por días, el análisis de gráfico… que haga comparaciones usando todas las estrategias posibles y los índices posibles… que analice, imagine y cheque si está o no está bien» y «necesito que suba ese porcentaje de acierto… con muchas más apuestas sin saber el futuro». Pre-registro: este archivo, `probable/estrategias_diarias.py` y `herramientas/lab78.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab78`).

## Regla

- 79 activos (`probable.dias.UNIVERSO`) con barras diarias SIP ajustadas 2016–2024 (`lab65.barras`); 2025–2026 sellado.
- 24 estrategias de gráficos en velas diarias (`probable.estrategias_diarias.ESTRATEGIAS`): medias 50/200, 10/30 y 200, MACD, RSI (reversión y tendencia), Bollinger (reversión y ruptura), canal Donchian, nube y Tenkan/Kijun de Ichimoku, Heikin-Ashi, Supertrend, ADX/DMI, estocástico, soporte/resistencia, retroceso de Fibonacci, cuadrado de 9 de Gann, vela envolvente, hueco, impulso 20, reversión 5, volumen de ruptura y SAR parabólico. Cada una dice +1/−1/0 al cierre usando solo hasta ese cierre; nadie opina antes de 200 sesiones.
- **Replay ciego:** se recorre la historia día por día. El «jurado» lleva la memoria de aciertos de cada estrategia (con olvido de vida media V); en el día t solo conoce los resultados hasta t−1. Una estrategia vota si ya vio ≥ 30 resultados y su acierto con olvido supera 50 % + M; su voto pesa (acierto − 50 %). La apuesta es el signo de la suma (o nada).
- Rendimiento: cierre de t a cierre de t+1. Costo `lab39.costo` por activo, solo al abrir, cerrar o dar vuelta la posición.
- 24 configuraciones del jurado: V ∈ {20, 60, 250}, M ∈ {0; 0,5; 1; 2 %}, memoria global o por activo.
- **Elección (solo 2016–2021):** la configuración con más pb sobre «siempre sube» con ≥ 1.000 apuestas.
- **Verificación (2022–2024, una vez):** la configuración elegida sigue aprendiendo en orden de reloj, sin cambiar sus parámetros.

## Prueba

- **H1:** en 2022–2024, media neta por apuesta > 0 **y** media de (neto − rendimiento del activo ese día) > 0, las dos con p < 0,05 por permutación de signos por mes (`lab76.permutacion`).
- Descriptivo: acierto de cada estrategia sola en 2016–21 y 2022–24 frente a «siempre sube» en los mismos días, y el acierto del jurado por año.

## Adopción

Si pasa: el jurado entra a la liga en vivo y a un libro paper pequeño con placebo. Si no: memoria de errores. En los dos casos `herramientas/graficos_diario.py` sigue registrando en vivo, cada cierre, lo que imagina cada estrategia y lo califica (en sombra, sin órdenes), porque es lo que pidió Rivera.

## Adenda C7

Objeción: «24 estrategias y 24 configuraciones: alguna saldrá bien por suerte». Respuesta: se elige una sola con 2016–2021 y se verifica una vez; las estrategias sueltas son descriptivas, no candidatas.

Objeción: «Acierto no es dinero». Respuesta: por eso H1 usa pb netos de costo y sobre la deriva; el acierto se informa como lo pidió Rivera, junto al de «siempre sube» en los mismos días (sin esa comparación un 53 % puede ser solo que el mercado subió).

Objeción: «Ya probamos figuras (LAB-73, 77) y el gimnasio (LAB-64/65)». Respuesta: aquí entran 24 indicadores clásicos que no se habían probado así (Ichimoku, Heikin-Ashi, Supertrend, SAR, Gann, ADX) y un jurado que pesa por acierto reciente, no un modelo de rasgos.
