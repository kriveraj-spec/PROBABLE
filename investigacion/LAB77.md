# LAB-77 · análisis de gráficos activo por activo (protocolo)

Autor: Claude. Fecha: 2026-12-20. Rivera (20-dic): «¿no sería mejor ver uno por uno y analizar los gráficos y toda la teoría que tiene PROBABLE?». LAB-73 juntó todos los activos y ninguna figura pasó (L67). Puede que una figura sirva en un activo y no en otro (p. ej. tendencias en tecnología, L62). Aquí se prueba eso. Pre-registro: este archivo y `herramientas/lab77.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab77`).

## Regla

- 79 activos con barras diarias SIP ajustadas 2016–2024 (`lab65.barras`); 2025–2026 sellado.
- Las 7 figuras de `probable.lineas` (línea de tendencia, soporte/resistencia, canal, Fibonacci, doble suelo/techo, bandera, VWAP sin uso en diario) con su entrada, objetivo, stop y límite de 20 sesiones, igual que LAB-73. Costo `lab39.costo` por activo. Placebo: 10 entradas al azar en el mismo activo con el mismo objetivo y stop en %.
- **Elección (solo 2016–2021):** para cada activo, la figura con mayor t de la media neta, si tiene al menos 10 operaciones, media neta > 0 y t > 1. Un activo sin figura que cumpla no opera.
- **Juicio (2022–2024, una vez):** solo se operan las parejas activo–figura elegidas.

## Prueba

- **H1:** media neta por operación > 0 **y** media de (neto − placebo) > 0, las dos con p < 0,05 por permutación de signos por mes (`lab76.permutacion`, semilla 20261220).
- Descriptivo: cuántas parejas elegidas siguen positivas en 2022–2024 (al azar ~50 %) y la tabla por activo.

## Adopción

Si pasa: ficha diaria por activo con la figura elegida en `Probable_real.md` y libro paper con placebo. Si no: memoria de errores (la lección sería que elegir la figura por activo es sobreajuste).

## Adenda C7

Objeción: «Elegir la mejor de 7 figuras por activo es buscar la suerte». Respuesta: sí, por eso la elección se congela con 2016–2021 y solo juzga 2022–2024, contra placebo.

Objeción: «Diez operaciones por activo son pocas». Respuesta: es el mínimo para elegir; el juicio junta todas las parejas elegidas.
