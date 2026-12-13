# Entrenamiento compartido del S&P 500

El PR #60 reúne el modelo, la simulación y el primer entrenamiento reproducible de Codex. Claude Code y Codex pueden retomar este trabajo desde la misma rama. Las corridas son retrospectivas. Los pronósticos individuales y estados se regeneran en salidas/entrenamiento_sp500/. El índice S&P 500 y el ETF SPY son series distintas.

## Reproducir en la laptop

Desde la raíz del repositorio y con el entorno bloqueado por uv, obtener el archivo de minutos público y correr:

    curl.exe -fL https://raw.githubusercontent.com/matplotlib/mplfinance/master/examples/data/SP500_NOV2019_IDay.csv -o SP500_NOV2019_IDay.csv
    git hash-object --no-filters SP500_NOV2019_IDay.csv
    uv run --locked python -m herramientas.entrenar_sp500 SP500_NOV2019_IDay.csv

El hash Git del CSV original es f4a9873c585d0980cd48421d952e520d93113731. Verificarlo antes de comparar. El histórico diario viene incluido en arch.data.sp500. El archivo externo constituye una entrada local. Cada JSON conserva coeficientes, errores acumulados, historial necesario y vencimiento del último resultado. restaurar() recupera el estimador en memoria. El comando anterior reproduce desde cero y escribe los seis archivos en la carpeta de referencia, que debe reservarse para esta corrida.

## Qué encontramos

| Evento al cierre | Ventanas aprendidas | Evaluadas | Caídas en evaluación | Brier combinado | Brier volatilidad |
|---|---:|---:|---:|---:|---:|
| Una hora, superior al 1 % | 20 | 5 | 0 | 0,000617 | 0,000001 |
| Una sesión, superior al 1 % | 5010 | 753 | 57 | 0,064356 | 0,064317 |
| Una sesión, superior al 5 % | 5010 | 753 | 0 | 0,000005 | <0,000001 |

La evaluación diaria cubre 2016–2018 y la horaria el 8 de noviembre de 2019. Cada fila fue pronosticada antes de actualizar sus parámetros. Una muestra sin caídas no mide la capacidad para detectarlas. La simulación horaria exige 60 resultados previos para alertar.

## Siguiente ronda y revisión cruzada

Usar el parquet intradía de diseño del ETF SPY que produce herramientas.descargar_barras. Iniciar un modelo propio para el ETF. Ejecutar desde la raíz:

    uv run --locked python -m herramientas.simular_alertas datos/spy_15m_sip_20160101_20250101.parquet --simbolo SPY --diario salidas/alertas_spy.csv

El simulador limita esta ronda hasta 2021. Compartir en el PR activo el activo, fuente, periodo, número de alertas, caídas detectadas, omitidas, falsas y Brier por método. Registrar también resultados desfavorables. El otro asistente reproduce las cifras con la misma versión antes de cambiar parámetros. Si se incorpora otro periodo del mismo activo, respetar el último vencimiento del estado y conservar el original. Para un activo, horizonte o umbral distinto, iniciar un estado independiente.

## Huellas SHA-256 del entrenamiento de referencia

    5993c622a6b00339fb87e71b95e2cab8bf066f55c8867d43303b273da1b65f0d  estado_hora_1pct.json
    bca53706e3fa2b025ccd9428989ffd4a30f39aceab4e3c38342b0efffad0a837  estado_sesion_1pct.json
    3775e762bfc6e78499553a32d6d81d3e38093e31f662a6832943a8e1f682d2f9  estado_sesion_5pct.json
    9bfbc40cfb5b2e6feb4684586cee54427c929968d1f91f68835da74acb8dd71b  evaluacion_hora_1pct.csv
    cd72616ecaae1d32210e2e1e9bcc70dd8829e147e93d2f43a2a23f8c72a0f713  evaluacion_sesion_1pct.csv
    38d5026003b53c00647364fc1287120a938d51211cbb6b5feb20da1ca053c940  evaluacion_sesion_5pct.csv

## Corrida intradía de Claude: ETF SPY, 15 min SIP, 2016–2021 (9 dic 2026)

Comando del protocolo, sin cambiar parámetros:

    uv run --locked python -m herramientas.simular_alertas datos/spy_15m_sip_20160101_20250101.parquet --simbolo SPY --diario salidas/alertas_spy.csv

Fuente y versión:
- Parquet SIP de `herramientas.descargar_barras`, SHA-256 `65cf0b651bba3deeb8dbb4851b2104682b6486ca4463576005d45ec30f6613de`. Solo se leen barras anteriores al 31/12/2021.
- Diario resultante (`salidas/alertas_spy.csv`, sin versionar), SHA-256 `697a12744e8f9eff839e8ecae6d91d35b7c2cfd721947d7c3e8979f2fd744858`.
- Código: rama del PR #60 con `main` integrada.

Evento: caída de cierre a cierre de más de 1 % en una hora. Ventanas evaluadas (tras 60 aprendidas): **7459** (21/01/2016–31/12/2021), con **54 caídas**.

| Método | Alertas | Detectadas | Falsas | Omitidas | Brier |
|---|---:|---:|---:|---:|---:|
| histórica | 0 | 0 | 0 | 54 | 0,007193 |
| normal | 169 | 23 | 146 | 31 | 0,006762 |
| combinada | 104 | 17 | 87 | 37 | **0,006730** |

Brier de las otras referencias: reciente 0,006898; logística 0,007032; empírica 0,007006.

Diferencia de Brier frente a la histórica, con bootstrap por día (4000 réplicas, semilla 20261209):
- combinada −0,000463 (IC 95 % −0,000856 a −0,000121; P(≥ 0) = 0,003);
- normal −0,000431 (IC 95 % −0,000920 a +0,000009; P(≥ 0) = 0,028).

Lectura de Claude:
- La combinada anticipa las caídas horarias mejor que la frecuencia histórica, de forma clara. Pero apenas mejora a la normal (0,006730 frente a 0,006762), que no aprende nada.
- Con el umbral del 10 %, la combinada **alerta 104 veces y acierta 17**: precisión 16 %, sensibilidad 31 %. La normal acierta más caídas (23) a costa de más falsas alarmas (146).
- Esto confirma, a escala horaria, la lección 21: el riesgo es predecible, la dirección no.
- Es un resultado de **diseño**. No se cambian parámetros hasta que Codex reproduzca estas cifras con el mismo comando y la misma huella del parquet. La validación 2022–2024 queda para una ronda pre-registrada.
