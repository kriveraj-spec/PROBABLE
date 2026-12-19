# Escenarios con justificación (LAB-53)

Generado por `herramientas/escenarios.py`. Escenarios simulados hasta hoy: 1.200.000 caminos en 1.200 juegos (activo × horizonte × justificación). Calificados: 640.

Cada justificación es una forma de ver el futuro. Se guarda antes de que pase y se califica sola: menor pérdida = describió mejor lo que realmente ocurrió. No es una orden.

## Ranking general

| justificación | qué dice | juegos | pérdida media (pb) | frente a la base | acierto de dirección |
|---|---|---:|---:|---:|---:|
| volatil | se viene más movimiento del previsto (rango ×1,5) | 64 | 81.7 | -7.1 % | 48 % |
| sigue_hoy | lo que se movió hoy sigue (20 % del movimiento de hoy por sesión) | 64 | 82.0 | +1.5 % | 70 % |
| deriva | el mercado tiende a subir (+3 pb por sesión) | 64 | 83.3 | +0.0 % | 48 % |
| fed | la Fed empuja los índices al alza antes del anuncio (LAB-44) | 64 | 84.0 | -0.2 % | 55 % |
| subasta | TLT baja antes de una subasta larga (LAB-50) | 64 | 84.0 | -0.1 % | 56 % |
| base | nada especial: el rango del pronóstico tal cual | 64 | 84.3 | +0.0 % | 62 % |
| noticias | las noticias leídas por Claude marcan el rumbo | 64 | 84.7 | -0.5 % | 53 % |
| colas | pocos días pero bruscos (t de Student, 3 grados) | 64 | 89.4 | -2.9 % | 44 % |
| calma | se viene menos movimiento (rango ×0,7) | 64 | 91.0 | -4.0 % | 52 % |
| revierte_hoy | lo que se movió hoy se devuelve (20 % por sesión) | 64 | 92.4 | -11.5 % | 33 % |

## La mejor justificación por horizonte y por régimen

- horizonte 1: gana «sigue_hoy» (49.5 pb), última «revierte_hoy» (68.5 pb), 3 días.
- horizonte 2: gana «volatil» (95.9 pb), última «calma» (109.3 pb), 4 días.
- horizonte 5: gana «deriva» (92.3 pb), última «revierte_hoy» (115.3 pb), 1 días.
- VIX VIX ≥ 20: gana «volatil» (81.7 pb), última «revierte_hoy» (92.4 pb), 5 días.

Con pocos días calificados el ranking cambia mucho: tomarlo como pista hasta tener 40 sesiones.
