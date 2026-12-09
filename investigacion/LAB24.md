# LAB-24 · Ensanchar el rango en los días de reporte de resultados (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-24`). Fecha: 2026-12-09.

## Por qué

Las acciones individuales saltan cuando publican sus resultados trimestrales, y ese salto no avisa en la volatilidad de los días anteriores. El pronóstico actual escala con la volatilidad reciente, así que debería quedarse corto en las ventanas que incluyen un reporte y sobrar en las demás. Las fechas de reporte se conocen de antemano, así que el agente puede ensanchar el rango solo esos días.

## Diseño fijo

- **Datos:** cierres diarios ajustados de Alpaca (SIP) de AAPL, MSFT, NVDA, FCX y SCCO, de 2016 a 2024. Las fechas de reporte son los 8-K con el ítem 2.02 de EDGAR (SEC) presentados hasta 2024. El bloque 2025+ sigue sellado.
- **Ventana de reporte:** el horizonte (t, t+h] incluye la sesión del día del 8-K o la siguiente. No se conoce la hora del anuncio, así que se cubren las dos.
- **A (actual):** escala `vol_propia` del activo; cuantiles 5 % y 95 % de z calibrados por activo con todas sus ventanas hasta 2021.
- **B (con reportes):** misma escala. Las ventanas normales usan los cuantiles de z de las ventanas normales del activo hasta 2021. Las ventanas de reporte usan los cuantiles de z de todas las ventanas de reporte de los 5 activos juntos hasta 2021, porque cada activo tiene solo unas 24.
- **Horizontes:** 1, 2 y 5 sesiones. Prueba: 2022–2024.
- **Métrica principal:** puntaje de intervalo (Winkler, α = 0,10) del rango 5–95 %, en fracción del precio, promediado sobre todas las ventanas de prueba de los 5 activos y los 3 horizontes. Menor es mejor.
- **H1:** el puntaje de B es menor que el de A. Bootstrap por conglomerados (activo y trimestre; 4000 réplicas, semilla 20261209), unilateral, p < 0,05.
- **Condición de adopción:** si H1 pasa y la cobertura de B en las ventanas de reporte queda entre 85 % y 95 %, la ficha y el pronóstico de acciones individuales ensanchan el rango en las ventanas con reporte.
- **Descriptivo:** cobertura de A y B en las ventanas de reporte y en las normales, por horizonte.

## Adenda C7

```propuesta
{"id": "LAB-24", "mecanismo": "El reporte trimestral concentra información nueva en un día conocido de antemano; la volatilidad pasada no lo anticipa, así que un rango escalado solo con ella se queda corto en esas ventanas y sobra en las demás", "referencia": "Patell y Wolfson 1984 (volatilidad alrededor de anuncios de resultados); Dubinsky y Johannes 2006 (saltos en días de reporte)", "informacion": "cierres diarios de 5 acciones (Alpaca) y fechas de 8-K ítem 2.02 (EDGAR)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 11000, "sigma": 0.03, "efecto_esperado": 0.002}
```
