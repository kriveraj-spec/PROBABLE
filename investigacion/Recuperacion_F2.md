# F2 · Retirada de alertas de riesgo

Complemento de F1, separado de la liga prospectiva de dirección LAB-42. Una única regla fija. Antes de abrir, mantener la cautela de F1 salvo cuando la fracción media de fallos en las siete últimas sesiones completas sea inferior al 15 %. No ajustar el pronóstico de probabilidad ni utilizar errores de hoy.

Simular 2.000 trayectorias de 120 días por escenario, con 18 eventos diarios y probabilidad beta de concentración 5 como en F1. Semilla 122026. Media habitual 10 %. Del día 61 al 90 probar estabilidad, estrés moderado (25 %), fuerte (40 %) y recaída (40 % excepto días 73 a 79 al 10 %). Días 91 a 120 normales. Comparar de forma pareada contra F1. Exigir en cada escenario alterado que el límite inferior de la reducción de alertas en recuperación supere cinco puntos porcentuales y el superior de la pérdida de detección en días alterados no exceda tres puntos. Usar tres errores estándar por trayectoria independiente para los seis límites. No aceptar más alertas en estabilidad.

SPY 2018–2021 de diseño ya visto solo describe el coste de retirar alertas. Repetir F1 por activo disponible con el calendario estricto de A1, con corrección Holm de las comparaciones por activo y Bonferroni por los 16 activos previstos. Sin ajustes sobre los resultados. No abrir 2022 en adelante. Una aprobación sintética tampoco autoriza despliegue.
