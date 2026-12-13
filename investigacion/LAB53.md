# LAB-53 · Miles de escenarios con justificación, calificados contra lo real (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pedido de Rivera: simular miles de posibilidades con su justificación para los días siguientes, guardarlas antes de que pase, compararlas con lo que realmente ocurrió y buscar patrones, todo automático y revisable.

## Diseño fijo

- **Cuándo:** en la corrida diaria de la nube (tras el cierre), después del pronóstico diario. Sin intervención.
- **Qué:** para cada activo del pronóstico diario (10) y horizonte (1, 2 y 5 sesiones), cada una de 10 justificaciones simula 1.000 caminos a partir del rango del pronóstico: base, deriva, sigue lo de hoy, revierte lo de hoy, más volátil, más calma, colas gruesas, Fed (LAB-44), subasta (LAB-50) y noticias leídas por Claude (LAB-47). 300 juegos y 300.000 caminos por día.
- **Registro:** `salidas/escenarios.jsonl` (rama `estado-paper`) con hora de creación, cuantiles 5–95 % y probabilidad de subir. Nada se reescribe: al vencer se añaden el resultado real, la pérdida de cuantiles (≈ CRPS) y el acierto de dirección.
- **Patrones:** `coordinacion/Escenarios.md` ordena las justificaciones por pérdida media, frente a la base, por horizonte y por régimen de VIX. Se actualiza solo cada día.
- **Parámetros congelados:** los del código de hoy (`herramientas/escenarios.py`). Una versión nueva se registra aparte; las calificaciones viejas no se tocan.

## Cómo se usa

Es evidencia en vivo, no una orden. Tras 40 sesiones, una justificación que gane de forma estable a la base (bootstrap por días, p < 0,05 con Holm sobre las 9) pasa a candidata para el decisor del plan de dirección.
