# LAB-43 · Rincones: dirección a 2 horas por activo, hora y movimiento del día (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/lab43.py` se fusionan en `main` (PR con fecha de GitHub) **antes** de descargar los datos y correr el estudio. La corrida la hace el flujo `laboratorio.yml` en la nube con el código de ese commit.

## Por qué

Rivera pide que el sistema acierte más y que se demuestre en la práctica. LAB-41 buscó dirección con un modelo general para todos los activos y horas y no encontró nada (AUC 0,503). Queda una pregunta distinta: ¿hay **rincones concretos** (un activo, a una hora, después de cierto movimiento del día) donde el precio tienda a seguir o a revertir de forma estable? Si los hay, el modelo general pudo diluirlos.

Esto no es una prueba de ventaja: los años 2016–2024 ya se miraron en LAB-26, 34, 40 y 41. Aquí esos años solo sirven para **elegir y congelar** rincones con reglas estrictas. La prueba es en vivo: la tabla congelada compite en la liga LAB-42 como `rincones-v1` y se juzga con sus reglas (40 sesiones, 200 apuestas, neto > 0 y sobre la deriva > 0, p < 0,05).

## Diseño fijo

- **Datos:** barras SIP de 15 minutos de Alpaca, sesión regular, 2016-01-01 a 2024-12-31, de los 16 activos de acciones y ETF de la vigilancia en vivo (`intradia_vivo.ACCIONES`). El bloque 2025+ sigue sellado.
- **Decisiones:** al cierre de las velas de las 10:00, 11:00, 12:00, 13:00 y 14:00 NY (franjas 1, 5, 9, 13, 17). Objetivo: r = cierre 8 velas después / cierre de la vela de decisión − 1 (2 horas, misma sesión).
- **Movimiento del día:** mov = cierre de la vela de decisión / cierre de la vela de las 9:30 − 1. Se usa el **cierre** de la primera vela, no la apertura, porque es lo que guarda el diario en vivo (`salidas/intradia.jsonl`).
- **Rincón:** (activo, franja, tercil de mov). Los cortes de los terciles se calculan por (activo, franja) con 2016–2021 y se congelan. Total: 16 × 5 × 3 = **240 rincones**.
- **Costo:** el de la liga, 2 × (medio spread medido o 2 pb, + 1 pb).
- **Dirección del rincón:** d = signo de la media de r en 2016–2024.
- **Un rincón entra a la tabla si cumple todo:**
  1. d · media(r) − costo > 0 en cada uno de los tres bloques: 2016–2019, 2020–2021 y 2022–2024.
  2. Prueba t unilateral de d · r − costo (una observación por fecha) con p < 0,05 / 240 (Bonferroni) sobre 2016–2024.
  3. Al menos 150 fechas en cada bloque.
- **Diagnóstico de estructura (descriptivo):** fracción de rincones cuyo signo de media(r) − deriva del (activo, franja) en 2022–2024 coincide con el de 2016–2021, con prueba binomial frente al 50 %. Mide si hay algo persistente aunque ningún rincón pase el umbral.

## Adopción

- La tabla (cortes y rincones elegidos) se guarda en `calibraciones/lab43_rincones.json` y queda congelada. Cambiarla exige una versión nueva (`rincones-v2`) con su propio registro.
- `rincones-v1` vota en la liga como competidor interno: en cada vela de decisión mira su tercil con el diario en vivo y apuesta d si el rincón está en la tabla; en otro caso pasa (0). Solo usa velas ya cerradas.
- Si ningún rincón pasa, la tabla queda vacía, el competidor no apuesta y se registra «no pasa».
- Nada de esto manda órdenes. Un candidato de la liga pasa a revisión y, si Rivera lo aprueba, a un libro paper con control al azar.

## Adenda C7

Objeción: «potencia insuficiente y búsqueda múltiple».

Respuesta: se acepta. Con unas 750 fechas por rincón y σ a 2 h de 0,5–1 %, el error estándar ronda 2–4 pb; con Bonferroni (z ≈ 3,5) solo pasaría un rincón con más de ~8–14 pb netos por apuesta. Lo esperado es que pocos o ninguno pasen. Se prefiere esto a relajar el umbral: un rincón falso en vivo gasta meses de la liga. El resultado se lee como «candidato a probar en vivo», nunca como ventaja demostrada.

```propuesta
{"id": "LAB-43", "mecanismo": "Flujos recurrentes de cada activo a ciertas horas (cobertura de opciones, rebalanceo de fondos, órdenes al cierre) pueden hacer que, tras un movimiento del día grande, el precio tienda a seguir o revertir; un modelo general mezcla activos y horas y lo diluye", "referencia": "Heston, Korajczyk y Sadka 2010 (Intraday patterns in the cross-section of stock returns, JF); Gao, Han, Li y Zhou 2018 (Market intraday momentum, JFE); Baltussen, Da, Lammers y Martens 2021 (Hedging demand and market intraday momentum, JFE)", "informacion": "barras SIP de 15 minutos de 16 activos", "frecuencia": "intradía (2 horas)", "variantes": 240, "n_esperado": 750, "sigma": 0.006, "efecto_esperado": 0.0005}
```
