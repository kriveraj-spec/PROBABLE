# LAB-MM1 · cinco señales de corto plazo en mercados distintos (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic): «pero porqué solo una? no deberian ser varias? a varios mercados? a varios activos?» y «activos de no necesariamente largas fechas, horas o lo q sea». Las señales que pasaron son casi la misma apuesta (acciones de EE. UU. contra bonos). Aquí se prueban cinco causas **distintas entre sí**, de horas a una semana. Pre-registro: este archivo, `herramientas/labmm1.py` y sus pruebas se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labmm1`).

## Las cinco pruebas (regla fija, una sola versión de cada una)

| id | mercado y plazo | causa | regla | fuente |
|---|---|---|---|---|
| M1 países de noche | 12 fondos de países, ~18 horas | Con su bolsa cerrada, el fondo de un país copia de más a SPY y se corrige cuando su mercado abre | Si SPY se movió ≥ 0,5 % desde el cierre local (9:30 Asia, 11:30 Europa) hasta las 15:45, operar el fondo **contra** ese movimiento y SPY al revés, de 15:45 a la apertura siguiente | Levy y Lieberman (2013) |
| M2 prima de volatilidad | VIXY, 1 semana | Quien compra protección paga una prima; el fondo del VIX la pierde al renovar futuros | Si VIX < VIX3M en la sesión anterior, corto VIXY y corto SPY por su beta de 60 sesiones, de fin de semana bursátil a fin de semana bursátil. Si no, fuera | Simon y Campasano (2014) |
| M3 tendencia en cripto | BTC, ETH y LTC, 1 semana | La atención llega por oleadas y el precio tarda en incorporarla | Comprado la semana siguiente si subió en las 4 anteriores; si no, fuera. Decide el lunes a las 00:00 UTC | Liu y Tsyvinski (2021) |
| M4 petróleo y gas tras el inventario | USO (miércoles) y UNG (jueves), ~5 horas | El dato semanal de la EIA se digiere por partes | Seguir de 11:00 al cierre la dirección de 10:30 a 11:00. Se omiten semanas con feriado que mueva el informe | [Predictibilidad intradía del crudo y anuncios de la EIA](https://digital.library.adelaide.edu.au/items/13d367dd-06b2-4eca-8d21-4dfeb46c4f55) |
| M5 parejas parecidas | 24 parejas (metales, energía, países, empresas), 5 sesiones | Una compra forzada separa a dos activos casi iguales y la brecha se cierra | Si la brecha está a ≥ 2 desviaciones de su media de 20 sesiones, comprar el rezagado y vender el adelantado, de la apertura siguiente al cierre de la 5.ª sesión | Gatev, Goetzmann y Rouwenhorst (2006) |

## Prueba

- Resultado por evento, neto de costos. En M3 además se resta la subida media de la moneda en el tramo, para no premiar solo el estar comprado; M1, M2 y M5 van cubiertas y M4 cambia de lado.
- Costo: `lab39.costo` por pata; UNG y VIXY 12 pb ida y vuelta; préstamo 1 % anual (VIXY 5 %); cripto 30 pb por lado, y solo al cambiar de posición.
- M2 se mide sobre todo el capital comprometido (1 + |beta|) y paga entrada y salida completas cada semana.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes, Holm al 5 % sobre las cinco. Además 2016–2021 > 0 y neto > 0 en 2022–2024. 2025–2026 sigue sellado.
- Menos del 90 % de los eventos con precio en un tramo: «faltan datos», p = 1.
- Descriptivo, no decide: costo doble, sin el mejor 10 %, peor evento, por año, por pareja y la regla de M4 en días sin informe.

## Qué tamaño se puede ver

Supuestos míos antes de la corrida; efecto que se detectaría 4 de cada 5 veces con p < 0,05 y sin corregir por ser cinco:

| | eventos 2022–24 | dispersión supuesta | efecto detectable |
|---|---:|---:|---:|
| M1 | 300 | 45 pb | 7 pb |
| M2 | 140 semanas | 120 pb | 25 pb |
| M3 | 156 semanas | 1000 pb | 199 pb |
| M4 | 290 | 130 pb | 19 pb |
| M5 | 900 | 300 pb | 25 pb |

## Adopción

- Pasa Holm: vigilancia en vivo **sin órdenes** y pieza del consejo (LAB-EX1, PR 249). El umbral se escribe antes de empezar.
- Pasa además la barra dura (p < 0,05/89, por las 89 hipótesis del proyecto): se propone a Rivera un libro paper con placebo.
- No pasa: memoria de errores y lección. No se prueban variantes de la misma regla con estos años.

## Adenda C7

Objeción: «M3 casi no tiene potencia». Respuesta: cierto, solo vería ~2 % por semana. Se incluye porque cripto es un mercado que Rivera pide y nunca se había medido con historia desde 2016. Un «no pasa» significa «no demostrado».

Objeción: «LAB-7 y LAB-19 ya usaron el VIX». Respuesta: usaban el VIX para adivinar SPY. M2 cobra la prima en el propio fondo de volatilidad y cubre SPY. Tiene un riesgo claro: gana poco muchas semanas y puede perder mucho en una. Por eso se informa el peor evento.

Objeción: «LAB-26 y LAB-67 mostraron que seguir el impulso del día no funciona». Respuesta: eran días cualesquiera. M4 solo usa los minutos posteriores a un dato con hora fija, y se compara con los días sin dato.

Objeción: «LAB-1 y LAB-15 descartaron la reversión». Respuesta: era de un activo solo, expuesta al mercado. M5 es entre dos activos y va cubierta. La literatura posterior ya advierte que casi no sobrevive a los costos.

Objeción: «Las parejas y los países se eligieron hoy». Respuesta: cierto; todas las empresas siguen vivas, lo que favorece a M5. Se fijan aquí por parecido de negocio, sin mirar sus precios.

## Fe de errata (23-dic-2026, antes de ver ningún resultado)

La primera corrida (51465442517) se cortó al cruzar VIX y VIX3M, que en Cboe empiezan en fechas distintas. No llegó a calcular ni a mostrar resultados. Se alinean las dos series y se repite; las reglas no cambian.
