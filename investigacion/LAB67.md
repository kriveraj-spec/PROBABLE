# LAB-67 · impulso intradía con «zona de ruido» (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): «sigue estas tendencias y innovaciones similares que no has probado aún». Tras LAB-66 (tendencia a días con stop móvil, no pasa), esta es la tendencia **dentro del día**, el plazo que más le interesa (horas). Pre-registro: este archivo, `probable/zona_ruido.py` y `herramientas/lab67.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab67`).

## Fuente

Zarattini, Aziz y Barbon (2024), «Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)», SSRN 4824172. Reportan Sharpe ≈ 1,3 en SPY 2007–2024 tras costos. Nunca se probó aquí: LAB-26 (impulso 1ª → última media hora) y LAB-40 (ruptura del rango de 2 h) son ideas distintas, sin bordes por hora del día ni stop con VWAP.

## Regla (parámetros del artículo, fijados antes de mirar)

- **Zona de ruido** de cada hora: movimiento absoluto medio desde la apertura hasta esa hora en las **14** sesiones anteriores (multiplicador 1). Borde superior = máx(apertura, cierre previo) × (1 + σ); inferior = mín(…) × (1 − σ).
- Cada media hora (10:00 … 15:30), con la vela de 15 min ya cerrada: fuera de la zona por arriba compra, por abajo vende en corto. Stop móvil: el más exigente entre el borde y el VWAP del día. Las órdenes se ejecutan en la apertura de la vela siguiente. A las 16:00 se cierra todo.
- Posición unitaria (el artículo apalanca por volatilidad; eso no cambia el signo). Costo: ida y vuelta de la regla N por operación.
- Datos: velas SIP de 15 min de los 16 activos del laboratorio (SPY QQQ IWM DIA XLE XLF XLK XLV TLT GLD CPER FCX SCCO NVDA AAPL MSFT), 2016–2024; 2025+ sellado.

## Prueba (2022–2024)

- **H1:** SPY, retorno diario neto medio > 0 (días sin operación cuentan 0). Bootstrap por bloques circulares, semilla 67, unilateral, p < 0,05.
- **H2:** cartera de los 16 activos con igual peso, misma prueba.
- **Descriptivo:** 2016–2021, bruto frente a neto, por activo, por año, y dos variantes (zona ×1,5; stop solo con el borde).

## Adopción

Si H1 y H2 pasan: competidor «zona-ruido-v1» en la liga a 2 h y en `Cerebro.md` (no opera); libro paper solo tras evidencia prospectiva. Si solo pasa en bruto: se anota que la señal existe pero no paga costos. Si no: memoria de errores y lecciones.

## Adenda C7

Objeción: «Es una estrategia publicada: si funcionara, ya se habría arbitrado». Respuesta: justamente por eso se prueba en 2022–2024, en parte posterior a la publicación, sin tocar parámetros.

Objeción: «Velas de 15 min en vez de 1 min». Respuesta: el artículo decide cada 30 min; con velas de 15 min se decide con la vela que cierra a :00/:30 y se entra en la siguiente apertura, más conservador que el artículo (que entra al precio de la señal).

Objeción: «Novena prueba sobre 2022–2024». Respuesta: sí; cualquier pase lleva solo a evidencia prospectiva en sombra.
