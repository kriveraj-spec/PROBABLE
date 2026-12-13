# LAB-48 · Modo a presión: siempre sube o baja (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pedido de Rivera: entrenar al modelo sin la opción de esperar. Pre-registro: este archivo y `herramientas/forzado.py` se fusionan antes de su primer voto.

## Diseño fijo

- **Competidor `forzado-v1` de la liga:** vota en todas las decisiones (activo × franja), nunca pasa.
- **Probabilidad de subida congelada:** 0,52 (deriva) + 0,05 el día de la Fed en decisiones antes de las 14:00 (LAB-44 H2) + 0,03 por punto de `noticias-v1` (tope ±0,12), recortada a [0,05; 0,95]. Vota sube si p ≥ 0,5.
- **Medidas:** las de la liga y, además, Brier (moneda = 0,25) y acierto por franja de confianza (<55 %, 55–60 %, ≥60 %).

## Qué se espera

LAB-41 forzado dio AUC 0,503: casi nada. Sin noticias, `forzado-v1` es «siempre sube». El valor está en medir en vivo qué franjas de confianza aciertan más; eso alimenta al decisor (plan, punto 5). Una versión v2 solo puede salir de una revisión pre-registrada, no de ajustar los pesos al ver los resultados.
