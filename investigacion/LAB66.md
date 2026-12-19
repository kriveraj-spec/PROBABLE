# LAB-66 · seguidor de tendencia con salida móvil (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): «que siga las tendencias de los gráficos, esos análisis super especialistas». Pre-registro: este archivo, `probable/tendencia_movil.py` y `herramientas/lab66.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab66`).

## Qué es nuevo

Las pruebas de tendencia anteriores (LAB-8, LAB-13, LAB-14, LAB-65) miraban plazos fijos o carteras que se rebalancean. Un seguidor de tendencia de verdad **corta rápido lo que va mal y deja correr lo que va bien**: su ganancia depende de cómo sale, no solo de cómo entra. Eso nunca se probó aquí, y tampoco contra un placebo que separe la lectura de la tendencia de la forma de salir.

- **Entrada:** el cierre rompe el máximo (o mínimo) de las N sesiones anteriores (canal de Donchian, N = 20 o 55). Con «3 escalas», además el precio debe estar del mismo lado de sus medias de 20, 60 y 120 sesiones. Se entra en la apertura siguiente. Largos y cortos.
- **Salida:** stop móvil tipo «candelabro»: el mejor cierre desde la entrada menos k ATR de 20 sesiones (k = 2 o 3); solo se mueve a favor. Si el cierre lo cruza, sale en la apertura siguiente.
- **Tamaño:** igual riesgo por posición (0,2 % del capital por ATR, tope ×3), con el ATR del día anterior. Costos de `intradia.costo_ida_vuelta` por activo.
- **8 variantes** (canal × k × escalas). Se elige una sola por Sharpe en 2016–2021.
- **Activos:** los 78 de LAB-65 (barras diarias SIP de Alpaca, 2015 para calentar, 2025+ sellado).

## Prueba (2022–2024, una vez, la variante elegida)

- **H1:** retorno diario neto medio de la cartera > 0. Bootstrap por bloques circulares (20 días), semilla 66, unilateral, p < 0,05.
- **H2:** gana al **placebo**: mismas salidas, mismo tamaño, entradas sorteadas con la misma tasa y la misma parte de largos por activo (promedio de 10 sorteos). Diferencia diaria, mismo bootstrap, p < 0,05.
- **Descriptivo:** las 8 variantes en ambos tramos, por año, solo largos, comprar y mantener con el mismo riesgo, correlación, operaciones (aciertos, ganancia y pérdida media, duración).

## Adopción

Si H1 y H2 pasan: competidor en sombra «tendencia-v1» (no opera) en `coordinacion/Cerebro.md` y en la liga a días; libro paper solo tras semanas de evidencia prospectiva. Si H1 pasa y H2 no: la ganancia viene de la forma de salir o de la deriva, no de leer la tendencia; se anota. Si no pasa: memoria de errores y lecciones.

## Adenda C7

Objeción: «La tendencia ya falló (L4, LAB-13)». Respuesta: sin salida móvil y sin placebo. Aquí se aísla lo que los seguidores de tendencia dicen que importa (cortar pérdidas, dejar correr ganancias).

Objeción: «Las empresas elegidas hoy son sobrevivientes: favorece comprar». Respuesta: sí; H2 contra un placebo con la misma parte de largos neutraliza ese sesgo en la comparación principal.

Objeción: «Octava prueba sobre 2022–2024». Respuesta: sí; cualquier pase lleva solo a evidencia prospectiva en sombra.
