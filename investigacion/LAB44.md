# LAB-44 · Días de la Reserva Federal (FOMC): rango a 2 horas y deriva previa al anuncio (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo, `probable/calendario.py`, `herramientas/verificar_fomc.py` y `herramientas/lab44.py` se fusionan en `main` **antes** de descargar los datos. La corrida la hace el flujo `laboratorio.yml`.

## Por qué

LAB-43 confirmó que los precios de 15 minutos solos no dicen la dirección. Rivera aprobó probar **información que no es precio**, empezando por el calendario de datos económicos. El evento más claro con hora fija es el comunicado de la Reserva Federal (FOMC), a las 14:00 de Nueva York, 8 veces al año. Dos preguntas:

- **H1 (riesgo, lo que ya funciona):** ¿el rango de 2 horas en vivo se queda corto en las ventanas que cruzan el anuncio? Si sí, ensancharlo esos días hace que el sistema diga «esperar» con más razón y que la invalidación sea creíble.
- **H2 (dirección):** la «deriva previa al FOMC» (Lucca y Moench 2015): las acciones de EE. UU. subieron en las 24 horas antes del anuncio en 1994–2011. ¿Sigue viva en 2016–2024, después de publicarse?

## Diseño fijo

- **Fechas:** segundo día de las 71 reuniones programadas de 2016–2024 (`probable/calendario.py`; sin las extraordinarias de marzo de 2020). Solo se usan las que `verificar_fomc` confirma en federalreserve.gov en la misma corrida. Si se confirman menos de 60, el estudio no corre.
- **Datos:** barras SIP de 15 minutos de los 16 activos de acciones y ETF en vivo, 2016–2024. 2025+ sellado.
- **H1:**
  - Escala en vivo de LAB-38 (σ previa más la sesión en curso), z = r / s.
  - Ventana FOMC = día FOMC y franja 10 a 17 (el horizonte de 2 h incluye la vela de las 14:00).
  - Rango A = cuantiles 5–95 % de z por activo en ventanas normales de 2016–2021. Rango B = igual a A salvo en ventanas FOMC, donde usa los cuantiles 5–95 % de z de las ventanas FOMC de 2016–2021 de todos los activos.
  - Prueba 2022–2024 en ventanas FOMC: diferencia de puntaje de Winkler A − B (positiva: B mejor), bootstrap por reunión (4000 réplicas, semilla 20261213, unilateral).
  - **Pasa** si p < 0,05, la diferencia es positiva y la cobertura de B en ventanas FOMC queda entre 85 % y 95 %.
- **H2:**
  - Rendimiento de 14:00 de la víspera (cierre de la vela 17) a 13:45 del día FOMC (cierre de la vela 16), promedio de SPY, QQQ, IWM y DIA.
  - Costo: el promedio de ida y vuelta de esos 4 (regla de la liga).
  - **Pasa** si, con bootstrap por reunión sobre 2016–2024, la media neta es > 0 y la media supera la de la misma ventana en los demás días, ambas con p < 0,05 unilateral.

## Adopción

- **H1 pasa:** en un PR aparte, (1) `Situación` avisa los días FOMC «anuncio de la Fed a las 14:00: rango ancho, no entrar antes» desde ya (solo texto); (2) el rango B entra a `intradia_vivo` cuando termine la congelación del vivo (4–6 semanas), con versión y vuelta atrás.
- **H2 pasa:** libro paper `fomc_previa` (compra a las 14:00 de la víspera, vende 13:45) con su control al azar, después de la congelación. La liga LAB-42 no sirve para esta señal (solo apuesta al alza, y la liga mide sobre la deriva).
- **No pasa:** se registra y se pasa al siguiente evento del calendario (IPC y empleo, 8:30).

## Adenda C7

Objeción: «pocas reuniones».

Respuesta: se acepta para H2: 71 eventos con σ ≈ 1 % en 24 h dan un error estándar de ~12 pb; solo un efecto de ~25 pb (como el original de Lucca y Moench, ~49 pb) se detectaría. H1 tiene más datos (24 reuniones × 16 activos × 8 ventanas) pero las ventanas de una reunión están muy correlacionadas: por eso el bootstrap es por reunión. Un fallo se lee como «no demostrado».

```propuesta
{"id": "LAB-44", "mecanismo": "El comunicado de la Fed a las 14:00 concentra información en una vela: la volatilidad de las ventanas que lo cruzan es mayor que la que el modelo espera; antes del anuncio, la resolución de incertidumbre se ha pagado con una prima (deriva previa)", "referencia": "Lucca y Moench 2015 (The pre-FOMC announcement drift, JF); Savor y Wilson 2013 (How much do investors care about macroeconomic risk?, JFQA); Kurov, Wolfe y Gilbert 2021 (The disappearing pre-FOMC announcement drift, FRL)", "informacion": "calendario de reuniones de la Reserva Federal y barras SIP de 15 minutos", "frecuencia": "intradía (2 horas) y 24 horas", "variantes": 2, "n_esperado": 71, "sigma": 0.01, "efecto_esperado": 0.003}
```
