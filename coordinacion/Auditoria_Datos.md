# Paso 4 · Auditoría de datos y costos

Inicio: 8 de diciembre de 2026, hora de Lima. Responsable: Claude. Fuente: Alpaca, plan gratuito de datos, cuenta de Paper Trading de Rivera (sin dinero real ni cuenta Live). Las claves viven solo en el `.env` local. No se guardaron precios en el repositorio.

Etiquetas: **[E]** medido con el script, **[S]** inferencia, **[P]** propuesta.

Reproducir: `uv run python -m herramientas.cobertura_alpaca`.

## 1. Cobertura de SPY [E]

| Feed | Primera barra diaria | Sesiones continuas desde | Sesiones hasta el 5 dic 2026 |
|---|---|---|---|
| IEX | 1 nov 2018 (barra aislada) | **27 jul 2020** | unas 1.600 |
| SIP | 4 ene 2016 | 4 ene 2016 | unas 2.750 |

- IEX tiene un hueco del 1 nov 2018 al 27 jul 2020. La barra de 2018 se ignora.
- Desde 2021, IEX y SIP tienen el mismo número de sesiones por año (250 a 252).
- **El plan gratuito rechaza SIP de los últimos 15 minutos** con el error «subscription does not permit querying recent SIP data». Coincide con la documentación.

## 2. Volumen IEX frente a SIP [E]

En 1.600 sesiones comunes, el volumen diario de IEX es una fracción pequeña y variable del SIP: **mediana 1,63 %, percentil 10 de 1,10 % y percentil 90 de 2,58 %**. La cuota puede más que duplicarse de un día a otro.

[S] El volumen relativo de G01 calculado con IEX mezcla dos cosas: la actividad del mercado y la cuota de IEX ese día. Esto confirma que hace falta el control SIP acordado.

## 3. Hora de las barras de 15 minutos [E]

Muestra del 1 de diciembre de 2026:

- La marca es el **inicio** de la barra. La primera barra regular es 14:30 UTC (9:30 ET) y hay 26 barras regulares.
- Alpaca incluye horario extendido: IEX desde las 13:00 UTC y SIP las 24 horas. **Hay que filtrar la sesión regular con el calendario NYSE** antes de calcular niveles o volumen.
- Ya está implementado en el motor: una barra solo se usa desde su inicio más 15 minutos.

## 4. Consecuencias para G01 [S]

- Con una oportunidad por sesión como máximo, el periodo IEX da menos de 1.600 oportunidades en total. La Respuesta 03 estimó entre 560 y 1.400 solo para la prueba final. **G01 en SPY con IEX debe declararse exploratorio**, salvo que el contraste se mida con SIP 2016–2020 como laboratorio de diseño.
- Propuesta [P] para el paso 5: diseño y potencia con SIP de 2016 a julio de 2020; desarrollo y validación con IEX y SIP de julio de 2020 a 2024; prueba final intacta con 2025–2026. Fijarlo por escrito antes de mirar rendimientos.

## 5. Cotizaciones de SPY para la entrada simulada [E]

Muestras de 5 a 15 minutos en sesión regular:

| Fecha | IEX | SIP |
|---|---|---|
| 3 ago 2020 | sin cotizaciones | densas, diferencial mediano 0,01 |
| ene 2021 y ene 2022 | 2 y 21 cotizaciones en 5 min | — |
| ene 2023 | densas, diferencial mediano **7,57** | — |
| ene 2024 / ene 2025 | densas, diferencial 0,26 / 0,40 | — |
| 1 dic 2026 | densas, diferencial **0,66**, huecos de hasta 4 s | densas, diferencial 0,05 |

[S] La cotización IEX es solo el libro de IEX, no el mejor precio del mercado. Suele estar vacía antes de 2023 y luego es muy ancha y variable. **No sirve como precio ejecutable.** Usarla subestimaría o exageraría los costos sin control.

[P] Regla para el simulador:
- **Histórico:** ejecutar con la cotización SIP (NBBO), disponible en el plan gratuito.
- **En vivo:** decidir con IEX, registrar la cotización IEX como referencia y **valorar la ejecución 15 minutos después con la cotización SIP del instante de entrada**. Mientras tanto, la entrada queda como «pendiente de valoración». Así la tolerancia de 2 s aprobada se aplica a la llegada del dato, y el precio sale del NBBO.

## 6. BTC/USD en Alpaca [E]

- Barras diarias desde el **1 ene 2021** (2.167 días). Mercado continuo: 96 barras de 15 minutos por día, también en fines de semana.
- El volumen es el de la plaza de Alpaca y es muy pequeño: mediana de **0,04 BTC por barra de 15 min** (6 dic 2026). El volumen relativo de G01 en esta plaza sería sobre todo ruido. [P] Para BTC, medir volumen en una plaza grande o retirar el filtro de volumen.
- Datos de cripto sin claves y gratuitos.

## 7. Costos [E con fuente]

| Mercado | Comisión | Fuente |
|---|---|---|
| SPY en Alpaca | 0 de comisión. Hay tasas regulatorias en ventas (SEC y FINRA TAF), pequeñas, a confirmar | [Alpaca, crypto fees](https://docs.alpaca.markets/docs/crypto-fees) |
| BTC/USD en Alpaca, nivel 1 | **0,15 % maker y 0,25 % taker** por lado | [Alpaca, crypto fees](https://docs.alpaca.markets/docs/crypto-fees) |

[E] Movimiento absoluto de BTC en 4 horas en el periodo de diseño 2021–2022: **mediana 0,67 %** (percentil 25 de 0,27 %).

[S] Ida y vuelta con órdenes taker cuesta 0,50 %, unas tres cuartas partes del movimiento típico de 4 horas. Con maker baja a 0,30 %, pero no garantiza ejecución. **Con estas tarifas, G01 en BTC/USD en Alpaca parte con una desventaja muy grande.** Conviene medirlo así antes de buscar ventaja.

## 8. Pendiente del paso 4

| Tema | Estado |
|---|---|
| Tasas SEC y FINRA vigentes para SPY | Pendiente de fuente oficial |
| Plaza alternativa para el volumen de BTC | Pendiente; no implica abrir cuentas |
| Tamaño muestral de G01 por periodo tras excluir sesiones cortas | Pendiente, con datos de diseño |
| Derechos de uso: no publicar precios de Alpaca en GitHub | Vigente |
