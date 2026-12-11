# Auditoría de la memoria a dos horas

Diseño exploratorio del 11 de diciembre. El historial de SPY ya se usó para comparar la escala base y la memoria acumulativa. La base utiliza la volatilidad realizada de LAB-25 y un perfil horario fijo. La nube usa además VIX para algunos activos. El ensayo aísla el efecto del aprendizaje y prescinde del VIX. Calibración 2016–2017, evaluación 2018–2021. Evitar el período reservado.

## Una variante adicional en simulación

Al inicio las dos escalas pesan igual. Para cada sesión cerrada calcular el promedio de la pérdida de Winkler de cada rango del 90 %. El indicador penaliza la amplitud y multiplica por 20 la distancia que queda fuera. Actualizar el logaritmo de la razón de pesos memoria/base con (pérdida base − pérdida memoria) / (pérdida base + pérdida memoria). En empate conservar la proporción. Para permitir recuperación, repartir el 1 % del peso total por igual tras cada actualización. Usar esa mezcla de escalas desde la sesión siguiente. Mantener los cuantiles y probabilidades de la distribución de calibración.

Comparar en fechas comunes y medir por sesión la diferencia de pérdida frente a cada referencia, con intervalos descriptivos del 95 % por remuestreo en bloques circulares de 20 sesiones, 4 000 réplicas y semilla 106. Informar además cobertura, amplitud, Brier de caídas mayores al 1 % y resultados por año. Una mejora en SPY se considera exploratoria. La mezcla se mantiene en el laboratorio.
