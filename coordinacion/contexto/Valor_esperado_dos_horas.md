# Valor esperado de una decisión de dos horas

Protocolo de investigación v1. Una sola configuración. Usar los pronósticos cronológicos de tres resultados del laboratorio y todos los turnos vencidos, incluidos aquellos en que el agente habría esperado. Las tres clases son largo rentable, corto rentable y ninguna dirección cubre costos.

Por activo, conservar los últimos 60 retornos brutos divididos por el riesgo conocido en el momento de su decisión, por cada clase. Esperar hasta tener diez observaciones vencidas de cada clase. Multiplicar la media de cada clase por su probabilidad, sumar y volver a la escala del riesgo actual. Aplicar los costos del laboratorio a ese retorno esperado. Elegir el lado con mayor ganancia esperada positiva, o efectivo. La simulación no envía órdenes.

Calentar con 2016–2017 y medir en 2018–2021, una unidad de nominal por turno. Comparar con efectivo, elegir la clase más probable tras el mismo calentamiento y 10 000 permutaciones de las decisiones dentro de cada mes y horario. Registrar el resultado por turno, los errores de dirección, los movimientos insuficientes para pagar costos y las oportunidades omitidas al esperar. El desempeño en este tramo ya explorado es descriptivo.

## Resultado de SPY

Barras SIP de 15 minutos. En 2 007 turnos de 2018–2021, la política simuló 20 largos, todos en 2018, cero cortos y 1 987 esperas. Las 12 ganancias promediaron 26,89 puntos básicos y las ocho pérdidas promediaron −47,71. Hubo siete errores de dirección y un movimiento favorable insuficiente para cubrir costos. Por operación, el modelo esperaba +6,84 puntos básicos y obtuvo −2,95.

| Política | Puntos básicos netos por turno |
| --- | ---: |
| Valor esperado | −0,029 |
| Clase más probable | −3,058 |
| Efectivo | 0 |
| Azar con frecuencia, mes, horario y lado conservados, media | −0,120 |

El percentil 95 del control fue +0,062 puntos básicos por turno. Aproximadamente el 21 % de las permutaciones igualó o superó al modelo. En 1 313 esperas, alguna dirección habría cubierto costos vista en retrospectiva. Esto no demuestra que se pudiera anticipar cuál. Con tan pocas operaciones concentradas en un año, la política permanece experimental.

Para replicar desde la raíz con un directorio de archivos SIP o con el ZIP de varios símbolos:

```sh
python -m herramientas.aprender_senales RUTA_DATOS --salidas salidas/memoria_senales
```

El archivo decisiones_valor.csv conserva la predicción, los tamaños de las tres memorias, el lado, el resultado neto y el diagnóstico de cada turno. resumen_valor.csv compara las políticas por activo. Cada activo tiene memoria independiente. El comando reconstruye las magnitudes desde el histórico. Para la réplica de Claude con los 16 activos, usar estas mismas reglas y reportar también los activos con cero operaciones. Conservar los años posteriores a 2021 para la evaluación prevista.
