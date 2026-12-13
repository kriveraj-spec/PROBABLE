# Revisión descriptiva del riesgo de dos horas

12 de diciembre de 2026. La referencia es la [réplica de F1](Replica_F1_16_resultados.md), commit `ebf4221`. No se alteran pronósticos, umbrales, reglas de retirada ni decisiones de inversión. La muestra es de diseño y ya se conocen los resultados. Esta auditoría no crea otra hipótesis predictiva ni habilita fases.

## Calidad

Contar barras SIP de 15 minutos ausentes dentro de cada sesión NYSE de 2016–2021. Medir extensión de las rachas intradía y coincidencias por instante exacto. Separar huecos de defectos en filas presentes. Conservar los 16 dictámenes de A1 incluso si se encuentran causas comunes. No reparar ni usar periodos posteriores.

## Autocrítica

Para cada serie íntegra, verificar informe y huella del diario. Revisar el Brier individual medio de cada sesión, con igual peso por sesión. Mantener pronósticos congelados. En cada apertura medir la diferencia reciente frente al 10 % nominal y al histórico acumulado usando solo cierres previos. Un delta negativo favorece a la memoria reciente. Separar calentamiento, seguimiento y cautela. No tratar las primeras 20 sesiones como días sin alerta elegibles.

Con 40 o más sesiones cerradas, omitir por turno cada tramo contiguo de 20 puntuaciones, conservando el resto y las predicciones originales. Contar cuántas omisiones mantienen la mejora frente a ambos controles e identificar el primer revés si se pierde. Los tramos se solapan. Es una sensibilidad descriptiva de las puntuaciones, sin inferencia nueva ni reentrenamiento. La comparación global incluye el cierre de la última sesión de diseño. La vista de apertura termina siempre en la víspera.

## Reproducción de decisiones

Recorrer las 1.008 sesiones de 2018–2021 en un archivo local sin red, precios ni órdenes. Ocultar el resultado de la sesión hasta pedirlo expresamente. Al avanzar o cambiar de instrumento, ocultarlo de nuevo. La simulación es retrospectiva. El archivo contiene los resultados de diseño para poder recorrerlos sin conexión y debe quedar en salidas. Ninguna parte del intervalo reservado se usa para crear el panel.
