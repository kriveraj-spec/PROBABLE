# LAB-52 · La cripto de la noche anticipa la apertura de acciones (protocolo)

Autor: Claude. Fecha: 2026-12-13. Línea 4 del plan de dirección (relaciones adelantadas entre mercados). Pre-registro: este archivo y `herramientas/lab52.py` se fusionan en `main` antes de la corrida (`laboratorio.yml`, opción `lab52`).

## Por qué

La cripto cotiza toda la noche, cuando la bolsa está cerrada. Su movimiento resume el ánimo de riesgo de la noche (sobre todo para tecnológicas). La pregunta no es si explica el gap (eso ya está en el precio de apertura) sino si **sigue empujando** después de abrir. LAB-41 usó 18 rasgos de 15 activos de la sesión regular, pero ninguno de la noche.

## Diseño fijo

- **Datos:** BTC/USD y ETH/USD (Alpaca, 15 min, 2021–2024) y SIP 15 min de acciones; 2025+ sellado.
- **Noche:** log(precio BTC a las 9:45 NY / precio a las 16:00 NY del día hábil anterior), con la vela ya cerrada a esa hora.
- **Objetivo:** rendimiento de la acción de las 9:45 a las 11:45 NY (cierre de la vela de 9:30 → cierre de la de 11:30).
- **Reglas:**
  - **H1:** apostar en la dirección de la noche de BTC.
  - **H2:** lo mismo solo si |noche| supera 1 desviación típica de las 250 noches previas (calculada con lo ya visto); si no, pasa.
- **Prueba:** QQQ y SPY con BTC (4 pruebas), «sobre la deriva» (frente a comprar siempre) > 0, bootstrap por días (10.000 réplicas, semilla 20261213), unilateral, Holm al 5 %. Todo 2021–2024 (la regla no tiene parámetros ajustados).
- **Descriptivo:** ETH, y IWM, NVDA, XLK, GLD y TLT.

## Adopción

Si pasa: competidor congelado en la liga (decisión de las 9:45, que la liga aún no tiene: se añade una franja 0 solo para él) y aviso en Situación al abrir.

## Adenda C7

Objeción: «BTC es una moneda especulativa con régimen cambiante; 2021–2024 son 4 años». Respuesta: se acepta; ~1.000 sesiones dan un error estándar de ~2 pb en la ventaja; solo efectos de ≥5 pb por ventana pasarían. Un fallo se lee como «no demostrado».
