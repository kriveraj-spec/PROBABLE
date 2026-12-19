# LAB-68 · ruptura del rango de apertura y «acciones en juego» (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): «sigue estas tendencias y innovaciones similares que no has probado aún». Tercera idea de tendencia de la serie (LAB-66 días, LAB-67 zona de ruido). Pre-registro: este archivo, `probable/apertura.py` y `herramientas/lab68.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab68`).

## Fuente

- Zarattini y Aziz (2023), «Can Day Trading Really Be Profitable?», SSRN 4416622: ruptura del rango de los primeros 5 min en QQQ, stop en el extremo opuesto, objetivo 10R.
- Zarattini, Barbon y Aziz (2024), «A Profitable Day Trading Strategy for the U.S. Equity Market», SSRN 4729284: la misma regla solo en «acciones en juego» (volumen relativo de la apertura alto).
- Nunca probado aquí. LAB-26 usaba la primera media hora para predecir la última, sin stop ni volumen relativo.

## Regla (fijada antes de mirar)

- Primera vela de 15 min (9:30–9:45): si cierra arriba de su apertura, compra; abajo, vende en corto; sin cuerpo, no opera. Entra en la apertura de las 9:45.
- Stop en el extremo opuesto de la primera vela (si una vela abre más allá, sale a esa apertura; si stop y objetivo caen en la misma vela, cuenta el stop). Objetivo 10R; si no, cierra a las 16:00.
- RVOL = volumen de la primera vela / promedio de las primeras velas de las 14 sesiones previas.
- Posición unitaria; costo de la regla N por operación. 16 activos de 15 min del laboratorio, 2016–2024; 2025+ sellado.

## Prueba (2022–2024)

- **H1:** QQQ todos los días, retorno neto diario medio > 0. Bootstrap por bloques, semilla 68, unilateral, p < 0,05.
- **H2:** «en juego»: operaciones con RVOL ≥ 1,5 en los 16 activos, media por día (solo días con alguna), > 0 con p < 0,05 y ≥ 100 días.
- **Descriptivo:** por activo (aciertos, R medio, bruto y neto), umbrales de RVOL 0/1/1,5/2/3, por año, 2016–2021.

## Adopción

Si H1 y H2 pasan: competidor «apertura-v1» en la liga (no opera). Si solo pasa en bruto: señal que no paga costos. Si no: memoria de errores.

## Adenda C7

Objeción: «Los artículos usan 5 min y miles de acciones». Respuesta: sí; aquí se mide si funciona con lo que PROBABLE tiene (15 min, 16 activos líquidos). Un no aquí no refuta el artículo, refuta usarlo en PROBABLE.

Objeción: «Con 15 min el stop queda más lejos y el 10R casi nunca se toca». Respuesta: entonces la regla se vuelve «seguir la primera vela hasta el cierre con stop», que es justamente lo que interesa saber.

Objeción: «Décima prueba sobre 2022–2024». Respuesta: sí; cualquier pase lleva solo a evidencia prospectiva.
