# Escenarios con justificación (LAB-53)

Generado por `herramientas/escenarios.py`. Escenarios simulados hasta hoy: 3.120.000 caminos en 3.120 juegos (activo × horizonte × justificación). Calificados: 2.320.

Cada justificación es una forma de ver el futuro. Se guarda antes de que pase y se califica sola: menor pérdida = describió mejor lo que realmente ocurrió. No es una orden.

## Ranking general

| justificación | qué dice | juegos | pérdida media (pb) | frente a la base | acierto de dirección |
|---|---|---:|---:|---:|---:|
| deriva | el mercado tiende a subir (+3 pb por sesión) | 232 | 59.3 | +0.3 % | 56 % |
| fed | la Fed empuja los índices al alza antes del anuncio (LAB-44) | 232 | 60.1 | +0.0 % | 50 % |
| subasta | TLT baja antes de una subasta larga (LAB-50) | 232 | 60.1 | -0.3 % | 50 % |
| noticias | las noticias leídas por Claude marcan el rumbo | 232 | 60.2 | -0.5 % | 50 % |
| base | nada especial: el rango del pronóstico tal cual | 232 | 60.3 | +0.0 % | 56 % |
| sigue_hoy | lo que se movió hoy sigue (20 % del movimiento de hoy por sesión) | 232 | 60.5 | -1.4 % | 63 % |
| volatil | se viene más movimiento del previsto (rango ×1,5) | 232 | 60.7 | -14.2 % | 49 % |
| colas | pocos días pero bruscos (t de Student, 3 grados) | 232 | 63.0 | +1.9 % | 53 % |
| calma | se viene menos movimiento (rango ×0,7) | 232 | 64.1 | +1.4 % | 48 % |
| revierte_hoy | lo que se movió hoy se devuelve (20 % por sesión) | 232 | 68.1 | -15.2 % | 39 % |

## La mejor justificación por horizonte y por régimen

- horizonte 1: gana «sigue_hoy» (29.7 pb), última «revierte_hoy» (36.4 pb), 10 días.
- horizonte 2: gana «sigue_hoy» (56.4 pb), última «revierte_hoy» (64.9 pb), 11 días.
- horizonte 5: gana «deriva» (94.1 pb), última «revierte_hoy» (112.1 pb), 8 días.
- VIX VIX < 20: gana «colas» (29.3 pb), última «volatil» (33.8 pb), 7 días.
- VIX VIX ≥ 20: gana «volatil» (93.9 pb), última «revierte_hoy» (112.8 pb), 5 días.

Con pocos días calificados el ranking cambia mucho: tomarlo como pista hasta tener 40 sesiones.
