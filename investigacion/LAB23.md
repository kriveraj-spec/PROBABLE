# LAB-23 · Ejecutar a la apertura para amortiguar el primer golpe (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-23`). Fecha: 2026-12-09.

## Por qué

En las pruebas de estrés (lección 28), el punto débil del agente es el primer golpe de un desplome rápido. El agente decide al cierre de d y hoy ejecuta al **cierre** de d+1, así que la sesión entera de d+1 se vive con el tamaño viejo. Ejecutar a la **apertura** de d+1 recorta ese retraso unas 6,5 horas. No cambia ninguna predicción: solo el momento de ejecutar lo ya decidido.

## Diseño fijo

- **Datos:** SPY diario (Stooq, apertura y cierre) y el VIX de FRED. El pronóstico se calibra hasta 2009 y se prueba en 2010–2024. El bloque 2025+ sigue sellado.
- **Agente:** el de siempre, con `pronostico.pronosticar`, tamaño por riesgo y el freno por colas con memoria desde 2010. Se valora al cierre, con costo de 0,05 % y banda de 10 puntos.
- **A:** se ejecuta al cierre de d+1, como hoy.
- **B:** se ejecuta a la apertura de d+1.
- **Métrica principal:** la pérdida media del 5 % de peores semanas de la cuenta (CVaR 5 %, rendimientos de 5 sesiones sin solape).
- **H1:** el CVaR 5 % de B es menos severo que el de A. Bootstrap por bloques de 4 semanas (4000 réplicas, semilla 20261209), unilateral, p < 0,05.
- **Condición de adopción:** si H1 pasa y el rendimiento anual de B no es más de 0,5 puntos peor que el de A, el agente pasa a ejecutar a la apertura.
- **Descriptivo:** rendimiento anual, peor caída y peor semana, en total y en las ventanas de 2020 y 2022.

## Adenda C7

```propuesta
{"id": "LAB-23", "mecanismo": "Tras un cierre que eleva el riesgo, ejecutar la reducción a la apertura siguiente evita vivir la sesión entera con el tamaño anterior; en desplomes con días consecutivos de caída esto recorta la pérdida del primer golpe", "referencia": "lección 28 (pruebas de estrés); Moreira y Muir 2017 (gestión de volatilidad y rapidez de ajuste)", "informacion": "SPY diario con apertura y cierre (Stooq), VIX (FRED)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 750, "sigma": 0.02, "efecto_esperado": 0.002}
```
