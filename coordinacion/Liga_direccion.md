# Liga de dirección en vivo

Generado por `herramientas/liga_direccion.py` (protocolo en `investigacion/LAB42.md`). Cada competidor apuesta sube o baja para las 2 horas siguientes al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 (NY), antes de que pase. «Sobre la deriva» compara con comprar siempre en las mismas ventanas; p es unilateral (bootstrap por bloques de sesiones).

Candidato = al menos 40 sesiones y 200 apuestas, neto > 0 y sobre la deriva > 0, ambos con p < 0.05. Un candidato no opera solo: pasa a revisión y, si se aprueba, a un libro paper con control.

| Competidor | Apuestas | Sesiones | Dice sube | Acierto | Bruto (pb) | Neto (pb) | Sobre la deriva (pb) | p | ¿Candidato? |
|---|---|---|---|---|---|---|---|---|---|
| siempre sube (deriva) | 841 | 13 | 100 % | 52.6 % | +3.9 | +0.0 | +0.0 | — | no |
| moneda (control) | 841 | 13 | 49 % | 47.9 % | -2.2 | -6.1 | -6.1 | — | no |
| ruptura sigue (LAB-40) | 44 | 11 | 48 % | 54.5 % | +6.7 | +3.0 | +2.5 | — | no |
| rincones-v1 (LAB-43) | 0 | 0 | — | — | — | — | — | — | no |
| noticias-v1 (LAB-47) | 20 | 4 | 25 % | 35.0 % | -23.3 | -29.3 | -38.9 | — | no |
| subastas-v1 (LAB-50) | 0 | 0 | — | — | — | — | — | — | no |
| integral-v1 (LAB-T8) | 0 | 0 | — | — | — | — | — | — | no |
| forzado-v1 (LAB-48) | 841 | 13 | 93 % | 52.9 % | +3.0 | -0.9 | -0.9 | — | no |
| claude (en vivo) | 122 | 12 | 72 % | 48.4 % | -0.8 | -3.8 | -4.8 | — | no |
| codex (en vivo) | 0 | 0 | — | — | — | — | — | — | no |
| mano-caliente-v1 (LAB-T1) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v1 (LAB-54 a 57, velas :15/:45) | 1135 | 10 | 59 % | 52.6 % | +4.9 | +0.8 | +0.8 | — | no |
| contrario de autoaprendiz-v1 (post-hoc, solo vivo) | 1135 | 10 | 41 % | 46.6 % | -4.9 | -9.0 | -9.1 | — | no |
| autoaprendiz-v2 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v3 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| chartista-v1 (LAB-54 a 57, velas :15/:45) | 934 | 10 | 51 % | 49.9 % | -1.1 | -5.2 | -1.6 | — | no |
| explorador-v1 (LAB-54 a 57, velas :15/:45) | 943 | 9 | 54 % | 53.2 % | +4.1 | +0.0 | +6.0 | — | no |
| explorador-v2 (LAB-54 a 57, velas :15/:45) | 1007 | 9 | 59 % | 54.2 % | +5.5 | +1.4 | +4.3 | — | no |
| siempre sube en esas ventanas (referencia) | 1135 | 10 | 100 % | 54.6 % | +4.2 | +0.1 | +0.0 | — | no |

- forzado-v1 (LAB-48): Brier 0.2498 (moneda 0,25). confianza baja (<55 %): 54 % en 801; confianza media (55–60 %): 40 % en 40
- autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2769 (moneda 0,25). 
- explorador-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2538 (moneda 0,25). 
- explorador-v2 (LAB-54 a 57, velas :15/:45): Brier 0.2449 (moneda 0,25). 
