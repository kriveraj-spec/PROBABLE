# La semana en una página (2026-12-14 a 2026-12-18)

Generado por `herramientas/informe_semanal.py` el 2026-12-19 02:15 UTC. Todo es simulación.

## 1. ¿Funcionó? (fiabilidad)

- Revisiones de horas por sesión: 2026-12-14: 13/13, 2026-12-15: 13/13, 2026-12-16: 11/13, 2026-12-17: 14/13, 2026-12-18: 13/13.
- El despertador funcionó todas las sesiones.
- Operaciones de horas: 5; con salida tardía (no cuentan): 3.

## 2. ¿Acierta el riesgo? (rangos 5–95 %)

- A 2 horas: 91 % en 1255 (cumple frente al 90 % prometido).
- A 1 día: 79 % en 24 (muestra chica: aún no dice mucho). Los activos se mueven juntos: un solo día malo cuenta muchas veces.

## 3. ¿Acierta al decir entrar o esperar? (2 h)

- ENTRAR: ningún caso.
- ESPERAR: 1255 casos, acierto 45 %.

## 4. ¿Hay dirección? (liga LAB-42)

- siempre sube (deriva): 280 apuestas, 62 % de acierto, +0.0 pb sobre «siempre sube».
- moneda (control): 280 apuestas, 46 % de acierto, -17.8 pb sobre «siempre sube».
- ruptura sigue (LAB-40): 22 apuestas, 32 % de acierto, -6.7 pb sobre «siempre sube».
- noticias-v1 (LAB-47): 5 apuestas, 0 % de acierto, -248.1 pb sobre «siempre sube».
- forzado-v1 (LAB-48): 280 apuestas, 59 % de acierto, -7.6 pb sobre «siempre sube».
- claude (en vivo): 104 apuestas, 45 % de acierto, -7.8 pb sobre «siempre sube».
- autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): 256 apuestas, 57 % de acierto, -19.3 pb sobre «siempre sube».
- contrario de autoaprendiz-v1 (post-hoc, solo vivo): 256 apuestas, 42 % de acierto, -35.9 pb sobre «siempre sube».
- chartista-v1 (LAB-54 a 57, velas :15/:45): 171 apuestas, 46 % de acierto, -30.5 pb sobre «siempre sube».
- explorador-v1 (LAB-54 a 57, velas :15/:45): 64 apuestas, 52 % de acierto, -7.1 pb sobre «siempre sube».
- explorador-v2 (LAB-54 a 57, velas :15/:45): 128 apuestas, 58 % de acierto, -15.8 pb sobre «siempre sube».
- siempre sube en esas ventanas (referencia): 256 apuestas, 74 % de acierto, +0.0 pb sobre «siempre sube».
- Ningún candidato: no se apuesta a la dirección.

## 5. Cuenta paper frente a los controles

- impulso_1d: +4.58 %
- azar_1d (control): +3.24 %
- mantener_spy (control): +3.13 %
- agente: +2.52 %
- vol_objetivo: +1.82 %
- igual_peso: +1.79 %
- sesenta_cuarenta: +1.20 %
- aleatorio (control): +0.33 %
- cambio_de_mes: +0.00 %
- reportes: +0.00 %
- momento_vivo: +0.00 %
- tendencia_viva: +0.00 %
- rebote_1d: -1.73 %

El agente superó al azar esta semana (+2.19 pp). Una semana es ruido: importa la tendencia de muchas.
