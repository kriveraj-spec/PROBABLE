# LAB-R11 · la estrategia de 5 pasos de Lewis Kelly en divisas (protocolo)

Autor: Claude. Fecha: 2026-12-28. Pre-registro: este archivo y `herramientas/labr11.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr11`).

La encontró el lector de YouTube ([video](https://www.youtube.com/watch?v=v4qwe618tuw), idea I-47d69705). El autor dice: 33 % de acierto, 6,23 veces lo arriesgado, 230 operaciones entre 2023 y 2025. No dice si descuenta costos y vende algo.

## La regla (compra; la venta es el espejo)

1. **Tendencia de 15 minutos:** la última ruptura fue por encima de un máximo confirmado (dos velas a cada lado).
2. **Barrido:** dentro de la ventana, el precio baja del mínimo de Asia (20:00–24:00 de Nueva York).
3. **Cambio de estructura:** en 60 minutos una vela de 1 minuto cierra sobre el último máximo confirmado antes del mínimo (tres velas a cada lado).
4. **Entrada:** orden límite en el último hueco alcista de 5 minutos de esa subida; si no hay, en el máximo de la última vela bajista de 5 minutos. Vale 60 minutos, dentro de la ventana.
5. **Salida:** stop en el mínimo del barrido; objetivo, el último máximo confirmado de 15 minutos. Si nada se toca, a las 16:00.

**K1** usa la ventana de Londres (02:00–05:00) y **K2** la de Nueva York (07:00–10:00). Como mucho una operación por par, día y ventana. El video no da medidas exactas: los tamaños y plazos son mi lectura, elegida sin ver resultados.

## Datos y prueba

- EUR/USD, GBP/USD y USD/JPY por minuto (HistData, hora de Nueva York). Juzgan 2010–2022, que el autor no muestra; mitades hasta junio de 2016 y desde julio. 2023–2024 solo se describe, para comparar con lo que él dice. 2025–2026 sigue sellado.
- **Costo** de ida y vuelta: 1 pip en euro y yen, 1,5 en libra.
- **Exceso** = operación − costo − lo que da entrar a la misma hora y lado en 20 días al azar del mismo tramo, con el mismo stop y objetivo en porcentaje.
- Cada día con operaciones es una observación. p por permutación, unilateral, Holm al 5 % sobre las dos. Además hace falta exceso positivo en las dos mitades y neto positivo.

## Qué tiene de distinto

LAB-R2 y LAB-R10 probaron huecos y barridos en acciones e índices con objetivo 1 a 1 o fijo. Esta exige ir a favor de la tendencia de 15 minutos, entra con orden límite, usa un objetivo lejano y es en divisas.

## Límites conocidos

- La orden límite se da por llena al tocar el precio, algo optimista. Si una vela toca stop y objetivo, cuenta el stop.
- Son precios de compra (bid) sin volumen. El filtro humano del autor no se puede copiar.
- Lo esperable, por LAB-R2 y LAB-R10, es que no pase.

## Adopción

Pasar da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores.

## Adenda C7

Objeción: «otra idea de huecos y barridos». Respuesta: trae regla completa y una cifra comprobable, y el objetivo de seis veces el riesgo no se había medido.

## Corrección después de la primera corrida (28-dic-2026)

Codex encontró que la comparación al azar, que entra en la apertura, no podía llegar al objetivo en su primer minuto. Eso favorecía a la estrategia, que aun así no pasó. Se corrige y se repite; la regla y la vara no cambian. La primera corrida queda en 9531ee5.
