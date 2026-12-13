# LAB-50b · Competidor congelado `subastas-v1` en la liga (protocolo)

Autor: Claude. Fecha: 2026-12-13. Sigue a LAB-50 (H1 pasó: TLT −4,7 pb/día en los 5 días que terminan en una subasta a 10/20/30 años, frente a +4,7 pb los demás, p 0,010).

## Diseño fijo

- **Subastas en vivo:** cada corrida intradía de la nube lee las subastas anunciadas en fiscaldata.treasury.gov (`upcoming_auctions`) y guarda las largas (10, 20 y 30 años, nuevas y reaperturas, sin TIPS) en `salidas/subastas_proximas.jsonl` con la hora en que las vio.
- **Regla:** en la liga (LAB-42), para TLT, apuesta **baja** en todas las decisiones de las 5 sesiones de bolsa que terminan en una subasta que ya estaba anunciada al cierre de la vela de decisión; en otro caso pasa. Ningún parámetro se ajusta.
- **Calificación:** la de la liga. El efecto histórico es diario (~9,5 pb/día); en ventanas de 2 horas se espera ~2–3 pb, cerca del costo: por eso se mide también «sobre la deriva».

## Adopción

Con ≥40 sesiones y ≥200 apuestas y p < 0,05 neto y sobre la deriva: libro paper de TLT con placebo tras la congelación del vivo.
