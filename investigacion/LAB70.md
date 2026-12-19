# LAB-70 · evolución de estrategias (protocolo)

Autor: Claude. Fecha: 2026-12-19. Pedido de Rivera (19-dic): «que se lance una y otra vez sobre simulaciones, que compare cada vez, use lo ganador (índices, gráficos, todo), se vuelva a lanzar para que aprenda y pruebe lo mejor con miles de datos, no solo una fórmula ganadora». Pre-registro: este archivo, `probable/evolucion.py` y `herramientas/lab70.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab70`).

## Qué es

Una población de 200 estrategias que evoluciona. Cada estrategia junta de 1 a 4 piezas con signo (seguir o ir al revés), un umbral de votos, un filtro opcional y «solo largos» o ambos lados.

- **27 piezas:** gráficos (precio sobre su media de 10, 20, 50, 100 y 200; cruces 10/50, 20/100, 50/200; canal de Donchian 20 y 55; MACD; RSI 2 extremo; RSI 14 sobre 50; ruptura de Bollinger), impulso propio (5 a 250 sesiones), puesto entre los 79 activos (5, 20, 60), reversión de 1, 3 y 5 días, cambio de mes y víspera de la Fed.
- **5 filtros:** calma, agitado, tendencia limpia (eficiencia de Kaufman ≥ 0,3), mercado sobre o bajo su media de 200.
- **Cada generación:** 40 mundos nuevos, cada uno con 15 bloques de 20 sesiones de 2016–2021 y 25 de los 79 activos al azar. Nota = percentil 20 entre mundos del retorno neto diario **sobre «siempre comprado»** (igual riesgo por activo, costos al cambiar de posición, decisión al cierre y ejecución en la apertura siguiente), menos 0,02 pb por pieza. Sobreviven las de mejor nota media acumulada (10 %); el resto nace de cruces (70 %) y mutaciones (80 %), con 5 % de estrategias nuevas al azar.
- **Decide el grupo:** las 20 estrategias con mejor nota media acumulada (al menos 5 mediciones). Su posición es el promedio de las 20.
- **Aprende sin fin:** cada corrida sigue desde el estado guardado (`calibraciones/lab70_gimnasio.json`, rama `laboratorio-lab70`). Hasta 3.000 generaciones o 25 minutos por corrida, y se relanza cada noche.

## Prueba (primera corrida, 2022–2024 en orden de reloj, 79 activos)

- **H1:** el grupo rinde más que «siempre comprado» (media diaria de la diferencia > 0). Bootstrap por bloques circulares, semilla 70, unilateral, p < 0,05.
- **H2:** el grupo gana neto (> 0), misma prueba.
- Solo la primera corrida es veredicto. Las siguientes repiten la cuenta como descripción (2022–2024 ya visto).
- **Descriptivo:** curva de aprendizaje, las 20 mejores con su resultado propio en 2022–2024, piezas más usadas y resultado por año.

## Adopción

Si H1 y H2 pasan: el grupo entra como competidor en sombra a días (no opera) y se registra cada día en vivo. Si no: memoria de errores. La evolución sigue corriendo de noche y su informe muestra qué combinaciones va prefiriendo.

## Adenda C7

Objeción: «Una búsqueda tan grande encuentra suerte». Respuesta: (1) la nota es el percentil 20 de 40 mundos nuevos en cada generación, no el promedio de un solo pasado; (2) el grupo de 20 suaviza; (3) 2022–2024 nunca se usa para elegir, y 2025–26 sigue sellado.

Objeción: «Sobre "siempre comprado" castiga a las que solo compran». Respuesta: sí, a propósito (L57): ganar porque el mercado sube no es saber cuándo sube.

Objeción: «Sin pieza "siempre comprado" no puede inclinarse a comprar». Respuesta: puede con «solo largos» y con piezas que suelen estar compradas (precio sobre la media); lo que no puede es copiar la deriva sin más.

Objeción: «Duodécima prueba sobre 2022–2024». Respuesta: sí; cualquier pase lleva solo a evidencia en vivo.
