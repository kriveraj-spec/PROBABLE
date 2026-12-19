# Liga de dirección en vivo

Generado por `herramientas/liga_direccion.py` (protocolo en `investigacion/LAB42.md`). Cada competidor apuesta sube o baja para las 2 horas siguientes al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 (NY), antes de que pase. «Sobre la deriva» compara con comprar siempre en las mismas ventanas; p es unilateral (bootstrap por bloques de sesiones).

Candidato = al menos 40 sesiones y 200 apuestas, neto > 0 y sobre la deriva > 0, ambos con p < 0.05. Un candidato no opera solo: pasa a revisión y, si se aprueba, a un libro paper con control.

| Competidor | Apuestas | Sesiones | Dice sube | Acierto | Bruto (pb) | Neto (pb) | Sobre la deriva (pb) | p | ¿Candidato? |
|---|---|---|---|---|---|---|---|---|---|
| siempre sube (deriva) | 280 | 5 | 100 % | 61.8 % | +16.3 | +12.6 | +0.0 | — | no |
| moneda (control) | 280 | 5 | 44 % | 46.1 % | -1.4 | -5.1 | -17.8 | — | no |
| ruptura sigue (LAB-40) | 22 | 5 | 68 % | 31.8 % | -3.1 | -6.6 | -6.7 | — | no |
| rincones-v1 (LAB-43) | 0 | 0 | — | — | — | — | — | — | no |
| noticias-v1 (LAB-47) | 5 | 1 | 0 % | 0.0 % | -124.1 | -130.1 | -248.1 | — | no |
| subastas-v1 (LAB-50) | 0 | 0 | — | — | — | — | — | — | no |
| integral-v1 (LAB-T8) | 0 | 0 | — | — | — | — | — | — | no |
| forzado-v1 (LAB-48) | 280 | 5 | 95 % | 59.3 % | +8.8 | +5.1 | -7.6 | — | no |
| claude (en vivo) | 104 | 5 | 79 % | 45.2 % | -1.3 | -4.4 | -7.8 | — | no |
| codex (en vivo) | 0 | 0 | — | — | — | — | — | — | no |
| mano-caliente-v1 (LAB-T1) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v1 (LAB-54 a 57, velas :15/:45) | 256 | 2 | 77 % | 56.6 % | +8.3 | +4.2 | -19.3 | — | no |
| contrario de autoaprendiz-v1 (post-hoc, solo vivo) | 256 | 2 | 23 % | 42.2 % | -8.3 | -12.4 | -35.9 | — | no |
| autoaprendiz-v2 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| autoaprendiz-v3 (LAB-54 a 57, velas :15/:45) | 0 | 0 | — | — | — | — | — | — | no |
| chartista-v1 (LAB-54 a 57, velas :15/:45) | 171 | 2 | 60 % | 46.2 % | -9.1 | -13.2 | -30.5 | — | no |
| explorador-v1 (LAB-54 a 57, velas :15/:45) | 64 | 1 | 88 % | 51.6 % | +1.0 | -3.1 | -7.1 | — | no |
| explorador-v2 (LAB-54 a 57, velas :15/:45) | 128 | 1 | 80 % | 57.8 % | +11.5 | +7.4 | -15.8 | — | no |
| siempre sube en esas ventanas (referencia) | 256 | 2 | 100 % | 73.8 % | +27.6 | +23.5 | +0.0 | — | no |

- forzado-v1 (LAB-48): Brier 0.2464 (moneda 0,25). confianza baja (<55 %): 59 % en 270; confianza media (55–60 %): 80 % en 10
- autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2751 (moneda 0,25). 
- explorador-v1 (LAB-54 a 57, velas :15/:45): Brier 0.2711 (moneda 0,25). 
- explorador-v2 (LAB-54 a 57, velas :15/:45): Brier 0.2459 (moneda 0,25). 
