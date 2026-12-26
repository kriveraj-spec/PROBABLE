# Liga de dirección en vivo

Generado por `herramientas/liga_direccion.py` (protocolo en `investigacion/LAB42.md`). Cada competidor apuesta sube o baja para las 2 horas siguientes al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 (NY), antes de que pase. «Sobre la deriva» compara con comprar siempre en las mismas ventanas; p es unilateral (bootstrap por bloques de sesiones).

Candidato = al menos 40 sesiones y 200 apuestas, neto > 0 y sobre la deriva > 0, ambos con p < 0.05. Un candidato no opera solo: pasa a revisión y, si se aprueba, a un libro paper con control.

| Competidor | Apuestas | Sesiones | Dice sube | Acierto | Bruto (pb) | Neto (pb) | Sobre la deriva (pb) | p | ¿Candidato? |
|---|---|---|---|---|---|---|---|---|---|
| siempre sube (deriva) | 541 | 9 | 100 % | 60.6 % | +12.2 | +8.3 | +0.0 | — | no |
| moneda (control) | 541 | 9 | 48 % | 47.9 % | -1.7 | -5.6 | -13.9 | — | no |
| ruptura sigue (LAB-40) | 27 | 7 | 74 % | 44.4 % | +5.8 | +2.0 | -5.5 | — | no |
| rincones-v1 (LAB-43) | 0 | 0 | — | — | — | — | — | — | no |
| noticias-v1 (LAB-47) | 15 | 3 | 0 % | 46.7 % | -25.9 | -31.9 | -51.8 | — | no |
| subastas-v1 (LAB-50) | 0 | 0 | — | — | — | — | — | — | no |
| integral-v1 (LAB-T8) | 0 | 0 | — | — | — | — | — | — | no |
| forzado-v1 (LAB-48) | 541 | 9 | 92 % | 59.7 % | +9.2 | +5.3 | -3.0 | — | no |
| claude (en vivo) | 113 | 8 | 74 % | 45.1 % | -2.6 | -5.6 | -9.1 | — | no |
| codex (en vivo) | 0 | 0 | — | — | — | — | — | — | no |
| mano-caliente-v1 (LAB-T1) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v1 (LAB-54 a 57, velas :15/:45) | 655 | 6 | 67 % | 54.2 % | +5.1 | +1.0 | -9.7 | — | no |
| contrario de autoaprendiz-v1 (post-hoc, solo vivo) | 655 | 6 | 33 % | 44.7 % | -5.1 | -9.2 | -19.9 | — | no |
| autoaprendiz-v2 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v3 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| chartista-v1 (LAB-54 a 57, velas :15/:45) | 504 | 6 | 54 % | 49.4 % | -2.7 | -6.8 | -12.8 | — | no |
| explorador-v1 (LAB-54 a 57, velas :15/:45) | 463 | 5 | 66 % | 50.3 % | +1.7 | -2.3 | -5.0 | — | no |
| explorador-v2 (LAB-54 a 57, velas :15/:45) | 527 | 5 | 67 % | 52.8 % | +3.6 | -0.5 | -8.0 | — | no |
| siempre sube en esas ventanas (referencia) | 655 | 6 | 100 % | 64.3 % | +14.8 | +10.7 | +0.0 | — | no |

- forzado-v1 (LAB-48): Brier 0.2463 (moneda 0,25). confianza baja (<55 %): 60 % en 517; confianza media (55–60 %): 58 % en 24
- autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2717 (moneda 0,25). 
- explorador-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2559 (moneda 0,25). 
- explorador-v2 (LAB-54 a 57, velas :15/:45): Brier 0.2523 (moneda 0,25). 
