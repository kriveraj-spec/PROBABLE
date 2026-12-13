# SPY: ejecución simulada y tendencia intradía

El diario prospectivo conserva el pronóstico que efectivamente se registró. Cuando llegan las cuatro barras completas, califica ese precio y esos límites originales aunque el proveedor haya corregido una vela pasada. La primera apertura posterior al minuto de registro pertenece a la segunda barra de la ventana. Se utiliza como aproximación reproducible para simular la intervención y se marca con 15 minutos de demora. Los resultados previos conservan su criterio, indicado en el informe. La primera calificación completa se congela. Precios ejecutables, spread real, hora de recepción del proveedor y rentabilidad real siguen sin medirse.

Fuentes técnicas: [Alpaca, correcciones de barras](https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data), [QuantConnect, simulación de ejecución en renta variable](https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/trade-fills/supported-models/equity-model).

## Reproducción para revisión cruzada

    uv run --locked python -m herramientas.estres_spy datos/spy_15m_sip_20160101_20250101.parquet

El corte máximo es el cierre de 2021. Mantiene las decisiones originales y compara 0, 15 y 30 minutos de demora, con 5 y 10 pb de costo por lado. Publicar solo recuentos y agregados. Las seis variantes son escenarios de sensibilidad sobre las mismas ventanas. Se reportan todas.

En la misma muestra pública de diseño del [PR #66](https://github.com/kriveraj-spec/PROBABLE/pull/66), 13-dic-2019 a 16-ene-2020, quedaron 42 decisiones: 40 mantener y 2 reducir. Media por reducción frente a mantener, en pb:

| Demora | 5 pb/lado | 10 pb/lado |
|---:|---:|---:|
| 0 min | −3,40 | −8,40 |
| 15 min | −7,06 | −12,06 |
| 30 min | −13,31 | −18,30 |

Continuación del signo de la última hora: 16/42 frente a 25/42 de predecir siempre una subida. Seis escenarios siguen siendo 42 ventanas, no 252 observaciones independientes.

La segunda hipótesis adapta [Gao, Han, Li y Zhou, 2018](https://www.sciencedirect.com/science/article/pii/S0304405X18301351): usar el signo del retorno desde el cierre anterior hasta 10:00 NY para estimar el signo entre 15:30 y 16:00 en sesiones regulares. Solo requiere los cierres específicos observados, incluido el de la sesión inmediatamente anterior. Es un diagnóstico de dirección, sin replicar la regresión original ni estimar beneficios de una estrategia. 12/19 aciertos frente a 9/19 de anticipar siempre una subida. Los días con señal plana se separan y los empates finales no son aciertos direccionales. La muestra es exploratoria y ya conocida. Pendiente contraste en el parquet SIP y luego en un periodo independiente antes de cambiar decisiones.
