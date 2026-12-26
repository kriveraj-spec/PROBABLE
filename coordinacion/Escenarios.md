# Escenarios con justificación (LAB-53)

Generado por `herramientas/escenarios.py`. Escenarios simulados hasta hoy: 2.160.000 caminos en 2.160 juegos (activo × horizonte × justificación). Calificados: 1.440.

Cada justificación es una forma de ver el futuro. Se guarda antes de que pase y se califica sola: menor pérdida = describió mejor lo que realmente ocurrió. No es una orden.

## Ranking general

| justificación | qué dice | juegos | pérdida media (pb) | frente a la base | acierto de dirección |
|---|---|---:|---:|---:|---:|
| volatil | se viene más movimiento del previsto (rango ×1,5) | 144 | 76.5 | -8.8 % | 51 % |
| deriva | el mercado tiende a subir (+3 pb por sesión) | 144 | 76.6 | +1.5 % | 65 % |
| fed | la Fed empuja los índices al alza antes del anuncio (LAB-44) | 144 | 78.2 | +0.2 % | 55 % |
| subasta | TLT baja antes de una subasta larga (LAB-50) | 144 | 78.2 | +0.2 % | 54 % |
| noticias | las noticias leídas por Claude marcan el rumbo | 144 | 78.5 | -0.3 % | 53 % |
| sigue_hoy | lo que se movió hoy sigue (20 % del movimiento de hoy por sesión) | 144 | 78.5 | +0.8 % | 65 % |
| base | nada especial: el rango del pronóstico tal cual | 144 | 78.6 | +0.0 % | 57 % |
| colas | pocos días pero bruscos (t de Student, 3 grados) | 144 | 83.3 | -1.2 % | 50 % |
| calma | se viene menos movimiento (rango ×0,7) | 144 | 85.0 | -2.1 % | 49 % |
| revierte_hoy | lo que se movió hoy se devuelve (20 % por sesión) | 144 | 89.4 | -19.4 % | 38 % |

## La mejor justificación por horizonte y por régimen

- horizonte 1: gana «sigue_hoy» (37.1 pb), última «revierte_hoy» (46.7 pb), 6 días.
- horizonte 2: gana «sigue_hoy» (71.1 pb), última «revierte_hoy» (82.3 pb), 7 días.
- horizonte 5: gana «volatil» (123.8 pb), última «revierte_hoy» (150.4 pb), 5 días.
- VIX VIX < 20: gana «deriva» (27.7 pb), última «volatil» (31.2 pb), 3 días.
- VIX VIX ≥ 20: gana «volatil» (93.9 pb), última «revierte_hoy» (112.8 pb), 5 días.

Con pocos días calificados el ranking cambia mucho: tomarlo como pista hasta tener 40 sesiones.
