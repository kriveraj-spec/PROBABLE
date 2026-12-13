# LAB-49 · Modo a presión «como vida real», aprendiendo en línea (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pedido de Rivera: simular el modo sin esperar como si fuera la vida real, sin memoria previa, que vaya aprendiendo, con muchas simulaciones. Pre-registro: este archivo y `herramientas/lab49.py` se fusionan en `main` antes de la corrida en la nube (`laboratorio.yml`, opción `lab49`).

## Diseño fijo

- **Datos:** SIP 15 min, 16 activos, 2016–2024. 2025+ sellado.
- **Decisiones:** cada día y activo, al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 NY (como la liga). Objetivo: rendimiento de las 2 horas siguientes.
- **Rasgos conocidos al decidir:** movimiento del día, últimas 2 h, gap de apertura, ayer, volatilidad del día, lo mismo del SPY (mercado), día FOMC antes del anuncio, lunes, viernes y franja. Escala fijada con 2016–17.
- **Aprendices sin memoria:** empiezan en cero el día de arranque, deciden con lo publicado y, al cierre de cada día, aprenden de todas las decisiones de ese día:
  - **Logístico en línea** (descenso de gradiente, un paso por día).
  - **Mezclador de expertos (Hedge):** 8 reglas simples (siempre sube, siempre baja, sigue/revierte el día, sigue/revierte 2 h, sigue al mercado, cierra el gap); sube el peso de la que acierta.
- **Modos:** forzado (siempre sube o baja), con abstención (logístico, solo si |p − 0,5| ≥ 0,02), moneda y siempre sube.
- **Corrida principal (fijada antes):** arranque 2018-01-02, ritmo 0,01. Medida en 2022–2024: acierto, neto de costos, sobre la deriva (bootstrap por días, 10.000 réplicas). Pasa un modo forzado si p < 0,05 con Holm sobre los dos forzados.
- **Miles de simulaciones (5.000):** arranque al azar en 2018–2021, ritmo al azar (0,003; 0,01; 0,03; 0,1), 8 de los 16 activos al azar. Se informa la distribución (5 %, mediana, 95 %) y qué fracción supera a la deriva, frente a la moneda. Es descriptivo, no una prueba.
- **Confianza:** acierto y neto del forzado por franja de probabilidad (<52 %, 52–55 %, 55–60 %, ≥60 %).

## Qué se espera

LAB-41 forzado (árbol, 18 rasgos) dio AUC 0,503. Lo esperable es que el forzado quede como la moneda y pierda los costos. El valor está en ver si el aprendizaje en línea encuentra algo en alguna franja de confianza; si aparece, esa franja entra congelada a la liga (no se ajusta con estos datos).

## Adenda C7

Objeción: «5.000 simulaciones con los mismos años no son 5.000 pruebas independientes». Respuesta: correcto; la distribución muestra estabilidad frente a arranques, ritmos y activos, no significancia. Lo que cuenta como prueba es la corrida principal fijada aquí.
