# Señales de negociación y cambios de decisión

Comparación de desarrollo anterior a 2022. Se mantiene el selector bidireccional de dos horas del PR 84: mismo activo elegible por turno, efectivo disponible, costos, regresión ridge, ajuste por riesgo y entrenamiento con años anteriores. Contrastar la base con tres variantes: (1) distancia del último cierre al VWAP real de las dos últimas velas cerradas, ponderado por su volumen, dividida por el riesgo conocido; (2) signo del impulso por el logaritmo del cociente entre el número de transacciones de ambas velas y la mediana de los 20 turnos anteriores de la misma hora; (3) ambas señales. Se usa un panel común con datos válidos para las cuatro variantes.

Una decisión cambia al cambiar la dirección (incluido esperar) o el activo de una posición. Se computará el diferencial realizado entre la variante y la base por turno y por cambio, cuántos cambios ayudaron, perjudicaron o empataron, y transiciones. Para aprender de esos errores se observarán todas las alternativas en sombra. Cada enero se permite sustituir la base únicamente por la variante con mayor diferencial medio por turno en años de evaluación previos, con diferencial positivo y al menos 20 cambios previos. En caso de empate se aplica el orden anterior. La primera elección es la base. No se ajusta retrospectivamente el umbral según el resultado.

Comparación multiactivo: mismo reloj por candidato y máximo una posición entre los activos disponibles. El modo de 16 símbolos verifica la lista de LAB-25 y genera también la reproducción del selector original de solo compras del PR 84 sobre su cobertura original. La comparación externa usa los agregados que publicó Claude, con su propia metodología identificada. El período posterior a 2021 queda fuera de esta corrida.

## Reentrenamiento SPY y revisión cruzada con Claude

2.007 turnos de desarrollo evaluados cronológicamente, 2018–2021. El riesgo y los rasgos nuevos se calculan con barras previas; los ajustes anuales solo usan etiquetas vencidas. Se reprodujeron las seis compras y 42 cortos del modelo bidireccional de referencia.

| Variante | Cambios | Mejoran | Empeoran | Media neta, pb/turno | Diferencia frente al azar, pb/turno |
|---|---:|---:|---:|---:|---:|
| Base | 0 | 0 | 0 | −0,454 | −0,185 |
| Distancia al VWAP | 20 | 9 | 11 | −0,579 | −0,217 |
| Número de transacciones | 24 | 11 | 13 | −0,575 | −0,281 |
| Ambas | 43 | 21 | 22 | −0,492 | −0,095 |
| Elección con memoria | 15 | 7 | 8 | −0,528 | −0,289 |

Las dos señales juntas añadieron 22 compras y 11 posiciones cortas, y retiraron cinco compras y cinco cortos. Las compras añadidas dieron +0,060 % por operación en promedio; los nuevos cortos, −0,141 %. Estos subconjuntos se identificaron después del ensayo. El resultado conjunto siguió siendo negativo.

La memoria eligió la base en 2018, ambas señales en 2019 y 2020 y la base en 2021. Los cambios de 2019 aportaron un diferencial positivo que no persistió en 2020. El contraste principal de la memoria en SPY fue p = 0,902 frente a operaciones aleatorias con los mismos cupos. Este es un resultado exploratorio según la adenda. La versión se conserva para investigación.

Claude ya evaluó el selector original de compras sobre 16 activos: 508 entradas, 44 % ganadoras y un rendimiento 3,9 pb por operación por debajo de la cesta de esos mismos instantes. En LAB-34 evaluó una familia distinta de 9.254 reglas; 0 de las 10 elegidas superaron la corrección de Holm en 2022–2024. Esos datos agregados no permiten calcular los nuevos indicadores por vela. [Corrida original](https://github.com/kriveraj-spec/PROBABLE/pull/84#issuecomment-7569311519) · [Revisión posterior de Claude](https://github.com/kriveraj-spec/PROBABLE/pull/84#issuecomment-7577613630) · [LAB-34](https://github.com/kriveraj-spec/PROBABLE/pull/93).

## Reproducción con los 16 activos

Desde la rama del PR 84 se puede pasar el parquet de SPY y el ZIP directamente, o usar la carpeta de datos. El comando admite las rutas absolutas de Windows. El ejemplo supone ambos archivos en el directorio actual.

```powershell
uv run --locked python -m herramientas.senales_negociacion --claude16 spy_15m_sip_20160101_20250101.parquet sip_15m_15activos_2016_2024.zip
```

El modo de comparación comprueba los 16 símbolos y contrasta las compras y los turnos de cada año con los valores publicados por Claude. Revisar `contraste_claude.csv` antes de interpretar el resto. `decisiones.csv` guarda la acción base, la alternativa, el activo y la diferencia económica en cada turno; `resumen.csv` guarda el resultado, el control y su contraste. Al momento de esta corrida solo el histórico local de SPY estaba disponible. El ZIP indicado por Claude en PROYECTO queda pendiente para el resultado nuevo de los 16.
