# Auditoría de la memoria a dos horas

Diseño exploratorio del 11 de diciembre. El historial de SPY ya se usó para comparar la escala base y la memoria acumulativa. La base utiliza la volatilidad realizada de LAB-25 y un perfil horario fijo. La nube usa además VIX para algunos activos. El ensayo aísla el efecto del aprendizaje y prescinde del VIX. Calibración 2016–2017, evaluación 2018–2021. Evitar el período reservado.

## Una variante adicional en simulación

Al inicio las dos escalas pesan igual. Para cada sesión cerrada calcular el promedio de la pérdida de Winkler de cada rango del 90 %. El indicador penaliza la amplitud y multiplica por 20 la distancia que queda fuera. Actualizar el logaritmo de la razón de pesos memoria/base con (pérdida base − pérdida memoria) / (pérdida base + pérdida memoria). En empate conservar la proporción. Para permitir recuperación, repartir el 1 % del peso total por igual tras cada actualización. Usar esa mezcla de escalas desde la sesión siguiente. Mantener los cuantiles y probabilidades de la distribución de calibración.

Comparar en fechas comunes y medir por sesión la diferencia de pérdida frente a cada referencia, con intervalos descriptivos del 95 % por remuestreo en bloques circulares de 20 sesiones, 4 000 réplicas y semilla 106. Informar además cobertura, amplitud, Brier de caídas mayores al 1 % y resultados por año. Una mejora en SPY se considera exploratoria. La mezcla se mantiene en el laboratorio.

## Resultado reproducido en SPY

8 676 ventanas de calibración y 18 138 de evaluación en 1 008 sesiones. El ancho y la pérdida de Winkler se expresan en puntos básicos de retorno. Una pérdida menor indica mejor equilibrio entre precisión y cobertura. El Brier mide el error de la probabilidad de caer más del 1 % en dos horas. Un valor menor es mejor.

| Método | Cobertura | Ancho | Winkler por sesión | Brier |
| --- | ---: | ---: | ---: | ---: |
| Base | 88,81 % | 126,29 | 193,53 | 0,024182 |
| Memoria acumulada | 91,69 % | 147,06 | 195,46 | 0,024198 |
| Mezcla adaptativa | 89,47 % | 130,51 | 192,21 | 0,024137 |

La diferencia de Winkler de la mezcla frente a la base fue de −1,32 puntos básicos (intervalo de −3,60 a +0,42). Frente a la memoria fue de −3,25 (−7,37 a +0,91). Ambos intervalos incluyen cero. La mezcla superó a la base en 2018 y 2021 y quedó por detrás en 2019 y 2020. Se mantiene experimental. Estos resultados son de pronóstico de riesgo. El ensayo no evalúa ganancias de compraventa.

Para repetir en PowerShell desde la raíz con las barras SIP disponibles en la laptop de Rivera:

```powershell
$archivos = (Get-ChildItem datos/*_15m_sip_20160101_20250101.parquet).FullName
uv run --locked python -m herramientas.evaluar_memoria_2h @archivos
```

Comparar los mismos métodos en cada símbolo, incluyendo resultados desfavorables. El comando informa por activo y año. Usa exclusivamente 2016–2021 y no modifica el diario ni la cuenta de simulación.

## Auditoría del diario de la nube

En una copia de estado-paper del 11 de diciembre, 10 de 320 pronósticos tenían escala indefinida en la primera vela de ocho ETF y dos criptomonedas. El indicador de cobertura contaba 270 aciertos sobre 320. Al excluir esas diez filas del denominador queda 270/310. Se preservan sus claves y el resultado original para auditoría. La exclusión es una corrección contable. El diario combina ventanas superpuestas y reconstrucciones al cierre. Su cobertura no certifica pronósticos enviados en tiempo real.

La rutina admite perfiles antiguos. El nuevo cálculo suma las ocho franjas siguientes y exige el precio en el instante exacto del vencimiento. Cada error entra en la memoria a partir de ese cierre. La vista de situación y la opción `--ahora` excluyen pronósticos inválidos, futuros, ya resueltos o vencidos. Si la rutina solo corre al final del día, durante la sesión siguiente puede faltar un rango vigente. Para observar pronósticos a tiempo se necesita actualizar durante la sesión.
