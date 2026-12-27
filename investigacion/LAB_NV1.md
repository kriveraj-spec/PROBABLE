# LAB-NV1 · Qué publicaciones avisan que un activo se va a mover más de lo normal (protocolo)

Autor: Claude. Fecha: 27-dic-2026 (Lima), antes de correr. Rivera: «sigue investigando todo innovando y mejorando el pensamiento de probable, su conciencia en internet que funcione». Para reaccionar bien a lo que pasa afuera, PROBABLE necesita saber qué clase de publicación importa y cuál es ruido. No busca dirección: LAB-51, 81, 82 y 83 ya mostraron que noticias y reportes no la dan.

## Regla

- **Activos:** los 79 de `probable.dias.UNIVERSO`, cierres diarios ajustados de Alpaca, 2016–2024. 2025–2026 sellado para estudios.
- **Publicaciones:** todo lo que las 48 empresas presentaron a la SEC, con la hora en que se aceptó (EDGAR, gratis y oficial), y los días de anuncio de la Fed, empleo e inflación.
- **Clases, fijadas antes:** resultados (8-K 2.02), directivos (5.02), acuerdo (1.01, 2.01), recorte o pérdida (2.05, 2.06), grave (1.03, 3.01, 4.01, 4.02), votación (5.07), deuda (2.03), anuncio (7.01, 8.01), otro 8-K, informe trimestral o anual, accionista grande (13D, 13G), directivo compra o vende (4), emisión (S-3, 424B), junta (DEF 14A), fed, empleo e ipc. Las tres últimas se miden por separado en empresas, fondos de acciones, bonos y otros.
- **Cuándo cuenta:** la primera sesión que **abre después** de publicarse. Así la expectativa siempre es anterior al movimiento que juzga. Empleo e inflación salen a las 8:30 y la Fed a las 14:00, en fecha conocida: cuentan ese mismo día.
- **Día fuerte:** el movimiento de cierre a cierre supera la volatilidad reciente del activo (vida media de 20 sesiones), medida al cierre anterior.
- **Vara:** la frecuencia de días fuertes de ese activo en sus 250 sesiones anteriores.
- **Expectativa:** la vara más lo que cada clase le sumó o restó en 2017–2021, encogido hacia cero con 50 casos ficticios. Si coinciden varias clases, manda la que más se aparta. Una clase con menos de 100 casos en 2017–2021 no opina.
- **Prueba:** 2022–2024, una vez, solo en días y activos con alguna publicación.

## Pasa si

1. **Todas:** el error de la probabilidad (Brier) baja frente a la vara, con p < 0,025 (permutación por mes, unilateral).
2. **Sin resultados:** lo mismo quitando los días con reporte de resultados, que ya se sabe que mueven (LAB-24). Si solo pasa la primera, lo único que avisa es el reporte.

En las dos, además, el promedio prometido y lo que pasó no pueden diferir más de 5 puntos.

## Adopción

Si pasa, cada novedad que PROBABLE lea trae escrita la probabilidad de día fuerte, y se califica después en vivo. Si no pasa la segunda, solo los resultados llevan número y lo demás se cuenta sin él. No vota, no abre operaciones ni cambia tamaños.

## Límites conocidos

- Mide si se mueve mucho, no hacia dónde.
- Lo presentado durante la sesión cuenta desde la siguiente: parte del movimiento ya ocurrió ese día.
- Disney cambió de número en la SEC en 2019: antes de esa fecha no tiene publicaciones aquí.
- Las noticias de prensa no están: no hay historia gratuita con hora confiable de los 79 activos.

```propuesta
{"id": "LAB-NV1", "mecanismo": "Una publicación nueva obliga a muchos a revisar cuánto vale el activo a la vez; unas clases traen información y otras son trámite", "referencia": "Patell y Wolfson (1984), The intraday speed of adjustment of stock prices to earnings and dividend announcements; Lerman y Livnat (2010), The new Form 8-K disclosures", "informacion": "clase y hora de cada documento presentado a la SEC y días de Fed, empleo e inflación, contra la frecuencia de días fuertes", "frecuencia": "diaria", "variantes": 2, "n_esperado": 750, "sigma": 0.05, "efecto_esperado": 0.005}
```

## Adenda C7

Objeción: «los días de resultados se mueven más, eso ya se sabe». Respuesta: por eso hay una segunda prueba sin ellos.

Objeción: «con tantas clases alguna saldrá». Respuesta: todas entran juntas en una sola expectativa, calculada con años anteriores; las cifras por clase son descriptivas.

Objeción: «¿y de qué sirve si no dice hacia dónde?». Respuesta: para no confundir ruido con noticia, avisar de riesgo en lo abierto y dejar de tratar igual un trámite y un reporte.
