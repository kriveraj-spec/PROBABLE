# La semana en una página (2026-12-24 a 2026-12-31)

Generado por `herramientas/informe_semanal.py` el 2027-01-02 03:31 UTC. Todo es simulación.

## 1. ¿Funcionó? (fiabilidad)

- Revisiones de horas por sesión: 2026-12-24: 7/7, 2026-12-28: 13/13, 2026-12-29: 14/13, 2026-12-30: 14/13, 2026-12-31: 14/13.
- El despertador funcionó todas las sesiones.
- Operaciones de horas: 14; con salida tardía (no cuentan): 1.

## 2. ¿Acierta el riesgo? (rangos 5–95 %)

- A 2 horas: 93 % en 1208 (más ancho de lo necesario frente al 90 % prometido).
- A 1 día: 100 % en 32 (muestra chica: aún no dice mucho). Los activos se mueven juntos: un solo día malo cuenta muchas veces.

## 3. ¿Acierta al decir entrar o esperar? (2 h)

- ENTRAR: ningún caso.
- ESPERAR: 1208 casos, acierto 67 %.

## 4. ¿Hay dirección? (liga LAB-42)

- siempre sube (deriva): 841 apuestas, 53 % de acierto, +0.0 pb sobre «siempre sube».
- moneda (control): 841 apuestas, 48 % de acierto, -6.1 pb sobre «siempre sube».
- ruptura sigue (LAB-40): 44 apuestas, 55 % de acierto, +2.5 pb sobre «siempre sube».
- noticias-v1 (LAB-47): 20 apuestas, 35 % de acierto, -38.9 pb sobre «siempre sube».
- forzado-v1 (LAB-48): 841 apuestas, 53 % de acierto, -0.9 pb sobre «siempre sube».
- claude (en vivo): 122 apuestas, 48 % de acierto, -4.8 pb sobre «siempre sube».
- autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): 1135 apuestas, 53 % de acierto, +0.8 pb sobre «siempre sube».
- contrario de autoaprendiz-v1 (post-hoc, solo vivo): 1135 apuestas, 47 % de acierto, -9.1 pb sobre «siempre sube».
- chartista-v1 (LAB-54 a 57, velas :15/:45): 934 apuestas, 50 % de acierto, -1.6 pb sobre «siempre sube».
- explorador-v1 (LAB-54 a 57, velas :15/:45): 943 apuestas, 53 % de acierto, +6.0 pb sobre «siempre sube».
- explorador-v2 (LAB-54 a 57, velas :15/:45): 1007 apuestas, 54 % de acierto, +4.3 pb sobre «siempre sube».
- siempre sube en esas ventanas (referencia): 1135 apuestas, 55 % de acierto, +0.0 pb sobre «siempre sube».
- Ningún candidato: no se apuesta a la dirección.

## 5. Cuenta paper frente a los controles

Cambio desde el cierre del 2026-12-23.

- reportes: +0.00 %
- momento_vivo: +0.00 %
- tendencia_viva: +0.00 %
- impulso_1d: -0.01 %
- aleatorio (control): -1.16 %
- agente: -1.17 %
- igual_peso: -1.29 %
- vol_objetivo: -1.49 %
- mantener_spy (control): -1.50 %
- rebote_1d: -1.51 %
- cambio_de_mes: -1.80 %
- sesenta_cuarenta: -1.95 %
- azar_1d (control): -2.22 %

El agente no superó al azar esta semana (-0.01 pp). Una semana es ruido: importa la tendencia de muchas.
