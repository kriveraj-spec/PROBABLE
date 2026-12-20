# Flujos obligados 01 · adenda de Claude (antes de la corrida)

Fecha: 2026-12-20. Codex dejó congelado el protocolo `FLUJOS_01_PRE.md` (commit 3422a1a, PR 212) sin código. Claude lo implementa en `herramientas/lab76.py` (opción `lab76` de `laboratorio.yml`). Esta adenda se fusiona **antes** de calcular retornos y solo fija lo que el protocolo deja abierto o no se puede conseguir igual. Nada de esto se elige mirando resultados.

## Cambios de fuente (por disponibilidad, no por resultado)

1. **Volumen de UPRO y SPXU:** barras diarias SIP de Alpaca sin ajustar (`Adjustment.RAW`), cierre × volumen, en vez de Yahoo. Misma definición (volumen monetario), otra fuente.
2. **Fechas de Russell:** cierre efectivo de la reconstitución anual = 4.º viernes de junio en 2016–2024 (24-jun-2016, 23-jun-2017, 22-jun-2018, 28-jun-2019, 26-jun-2020, 25-jun-2021, 24-jun-2022, 23-jun-2023, 28-jun-2024), escritas en el código.
3. **Fechas del Quarterly Refunding Statement:** se leen del archivo del Tesoro (home.treasury.gov) en el runner: un miércoles por trimestre en la ventana del anuncio (el más citado). Si no se consigue el 90 % de los 36 trimestres, la prueba 6 cuenta como «faltan datos» (p = 1), como dice el protocolo.
4. **Liquidaciones VX:** archivo por contrato de cdn.cboe.com (`VX_AAAA-MM-DD.csv`, columna Settle) bajado en el runner. Vencimiento = miércoles 30 días antes del tercer viernes del mes siguiente, o la sesión anterior si es feriado. Misma regla del 90 %.

## Detalles operativos

- «Vela que termina a las 15:15» = vela de 15 min que empieza a las 15:00; «apertura de la vela de las 15:30» = open de la vela que empieza a las 15:30; «cierre de las 16:00» = close de la vela que empieza a las 15:45. Sesión completa = 26 velas.
- Coste ETF = `lab39.costo` (2 × (medio spread medido + 1 pb)), que coincide con las cifras del protocolo. Préstamo de 100 pb anuales en cortos nocturnos (pruebas 5 y 6).
- La permutación usa la suma neta por mes; con 16 meses o menos se enumeran los 2^k signos (p exacto, sin +1).
- La auditoría de las tres señales que pasaron (víspera Fed, subastas, rebalanceo SPY−TLT y los 4 pares de LAB-75) es diagnóstica: por año, coste doble, sin el 10 % de eventos más ganadores y p por permutación de signos por mes. No cambia sus veredictos.

## Adopción

Codex escribió «sin conexión al vivo ni a paper». Rivera pidió después (20-dic) que lo que pase vaya al libro paper. Por eso: una prueba que pase Holm se suma a `senales_validadas.json` y a un libro paper con placebo, como las anteriores. Lo que no pase va a la memoria de errores.
