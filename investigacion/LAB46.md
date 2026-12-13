# LAB-46 · Días de los datos de empleo e inflación (8:30) (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo, `herramientas/lab46.py`, `herramientas/verificar_macro.py` y las fechas de `probable/calendario.py` se fusionan en `main` antes de descargar los datos. Corre en la nube con `laboratorio.yml` (opción `lab46`).

## Por qué

LAB-44 encontró la primera señal de dirección que pasa: la subida antes de la Fed. La explicación de la literatura es una **prima por anuncio**: el mercado cobra por cargar riesgo justo cuando sale información macro programada. Savor y Wilson (2013) la miden también en los días del informe de empleo y del IPC (además de la Fed). Si existe en 2016–2024, da una segunda regla con fecha conocida de antemano.

## Diseño fijo

- **Datos:** cierre diario (última vela de 15 minutos SIP) de SPY, QQQ, IWM y DIA; rendimiento cierre a cierre, promedio de los 4; 2016–2024. 2025+ sellado. El dato sale a las 8:30, antes de la apertura, así que el cierre a cierre del día del dato incluye la reacción.
- **Fechas:** 108 informes de empleo y 108 de IPC de 2016–2024, leídos del archivo de la BLS el 13-dic. La nube los vuelve a comprobar (`verificar_macro`); si la BLS no responde, se usa la lista del código y el informe lo dice. Fechas sin bolsa (Viernes Santo de 2017) se omiten.
- **Comparación:** días sin empleo, sin IPC y sin FOMC.
- **Hipótesis** (el día del dato rinde **más**, unilateral):
  - **H1:** días con empleo o IPC (el grupo grande, la prueba principal).
  - **H2:** días de empleo.
  - **H3:** días de IPC.
- **Prueba:** bootstrap de dos muestras (10.000 réplicas, semilla 20261213), corrección de Holm sobre las 3 al 5 %.
- **Descriptivo:** diferencia por bloque (2016–19, 2020–21, 2022–24), porcentaje de días que suben y movimiento absoluto relativo (cuánto más se mueve el mercado esos días).

## Adopción

- Si H1 (o H2/H3) pasa: libro paper con placebo (cierre a cierre del día del dato frente al mismo día de la semana sin dato) tras la congelación del vivo, y aviso en Situación los días del dato.
- Si no pasa: queda el descriptivo del movimiento absoluto para el aviso de riesgo.

## Adenda C7

Objeción: «la muestra es chica y el efecto es pequeño».

Respuesta: se acepta. Con unos 215 días y σ ≈ 1,1 % el error estándar de la diferencia ronda 8 pb; Savor y Wilson midieron ~11 pb en 1958–2009. Solo un efecto mayor que en la literatura pasará. Un fallo se lee como «no demostrado», no como «no existe». Días que coinciden con la Fed (p. ej. 12-jun-2024) quedan en el grupo del dato.

```propuesta
{"id": "LAB-46", "mecanismo": "Prima por cargar riesgo cuando se publica información macro programada (empleo, inflación)", "referencia": "Savor y Wilson 2013 (How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements, JFQA)", "informacion": "fechas de publicación de la BLS y cierres diarios SIP", "frecuencia": "diaria", "variantes": 3, "n_esperado": 215, "sigma": 0.011, "efecto_esperado": 0.0011}
```
