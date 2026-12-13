# LAB-T1 · «Mano caliente»: copiar al mejor de la liga solo si su registro es claro (protocolo)

Autor: Claude. Fecha: 2026-12-13 (antes de la primera sesión de la liga, 14-dic). Pre-registro: este archivo, `herramientas/mano_caliente.py` y su enganche en `herramientas/liga_direccion.py` se fusionan en `main` antes de que exista ninguna apuesta calificada. Sale del [informe sobre traders](../coordinacion/Aprender_de_traders.md).

## Por qué

La evidencia sobre traders reales dice dos cosas a la vez. Casi nadie tiene habilidad: en Taiwán, menos del 1 % de los day traders gana de forma predecible tras comisiones (Barber, Lee, Liu y Odean 2014), y en Brasil el 97 % de quienes insistieron 300 días perdió dinero (Chague, De-Losso y Giovannetti 2020). Pero **entre los mejores, la habilidad persiste**: los 500 mejores de un año siguen ganando el siguiente (Barber et al.), y en fondos de cobertura la persistencia aparece solo entre los superiores (Jagannathan, Malakhov y Novikov 2010). Traducido a PROBABLE: no sabemos qué competidor de la liga, si alguno, tiene habilidad; una regla que siga al que muestra un registro reciente claro lo descubre sin elegirlo a dedo.

## Regla congelada (mano-caliente-v1)

- Antes de cada sesión mira las **20 sesiones anteriores** de la liga (solo ventanas ya cerradas).
- Para cada competidor (menos la moneda de control) calcula el neto medio por sesión tras costos y su t.
- Líder = el de mayor neto medio entre los que tienen al menos 10 sesiones, 50 apuestas y t ≥ 1,645.
- Si hay líder, copia sus votos de esa sesión (también sus «paso»). Si no, pasa toda la sesión.
- Puede elegir «siempre sube»: si la deriva es lo único que gana, la regla lo dirá con honestidad.

## Cómo se califica

Igual que todos los competidores de LAB-42: candidato con ≥40 sesiones, ≥200 apuestas, neto > 0 y sobre la deriva con p < 0,05. No opera solo. Primeras votaciones posibles hacia el 28-dic (10 sesiones de historia).

## Qué se aprende aunque falle

Si nunca encuentra líder, la liga no tiene ningún competidor con habilidad visible (lo esperado, como en los datos de traders). Si copia y pierde, la persistencia a 20 sesiones no existe en PROBABLE. Ambas respuestas sirven al decisor.
