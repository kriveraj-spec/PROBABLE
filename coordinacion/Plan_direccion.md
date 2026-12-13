# Plan de dirección: saber cuándo sube o baja y si conviene apostar

Pedido de Rivera (13-dic-2026): «propón y desarrolla miles de cosas para saber la dirección y apostarlo o no», y un modo «a presión» que siempre diga sube o baja. Este plan ordena el trabajo. Cada idea se pre-registra (protocolo + código fusionados antes de ver datos), se corrige por familia (Holm) y, si pasa, entra **congelada** a la liga en vivo (LAB-42). Nada opera solo. Sin gasto.

## Dónde estamos

- Con precios de 15 min no queda ventaja de dirección (LAB-26, 34, 39–41, 43).
- La primera señal que pasó: la subida de la víspera de la Fed (LAB-44 H2). El rango en días de la Fed se corrigió (LAB-44b).
- No pasaron: vencimiento de opciones, víspera de feriado (LAB-45), días de empleo e IPC (LAB-46).
- Por eso el plan mira **información distinta al precio** y **evidencia en vivo**.

## Líneas de trabajo (orden flexible)

1. **Eventos con fecha conocida.** Hecho: Fed, opciones, feriados, empleo, IPC. Siguen: resultados de empresas (NVDA, AAPL, MSFT, FCX, SCCO; deriva antes/después), subastas del Tesoro (TLT antes de la subasta), rebalanceos de índices y fin de mes (flujos).
2. **Noticias leídas por Claude (LAB-47, en marcha).** La nube junta titulares gratuitos (Alpaca, Fed). Una sesión programada de Claude los convierte en rasgos (activo, signo, intensidad 1–3, tipo) con hora de lectura. Regla congelada `noticias-v1` en la liga. Solo prospectivo: Claude conoce el pasado, así que no se le prueba con años viejos.
3. **Datos gratuitos que no son precio.** Form 4 de insiders (EDGAR), short interest (FINRA), sentimiento AAII, Google Trends, flujos de ETF, put/call de Cboe, COT a mano si hace falta. Cada uno se prueba en la nube con años 2016–24 si hay historia, o entra en vivo si no.
4. **Relaciones adelantadas entre mercados.** Cripto de la noche, oro, cobre, dólar y bonos antes de la apertura → primeras horas de acciones.
5. **Decisor.** Junta las señales que sobrevivan en una probabilidad; apuesta solo si la ventaja esperada supera el costo; tamaño según confianza; si no, espera. Se calibra con el diario en vivo.
6. **Modo a presión (LAB-48, en marcha).** `forzado-v1` dice sube o baja en todas las decisiones con una probabilidad congelada (deriva + Fed + noticias). Se mide con acierto y Brier por franja de confianza: así se ve dónde sabe y dónde no, y eso alimenta al decisor.

## Reglas

- Pre-registro, Holm por familia, 2025+ sellado, costos descontados.
- Todo entra a la liga congelado; candidato = ≥40 sesiones, ≥200 apuestas, p < 0,05 neto y sobre la deriva.
- Vivo congelado hasta mediados de enero de 2027: las mejoras al vivo esperan.
