# LAB-27 · La reacción al reporte de resultados predice las semanas siguientes (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-27`). Fecha: 2026-12-09.

## Por qué

Rivera quiere que el agente diga **qué abrir y cuándo**. En las 26 hipótesis anteriores, unas 500 variantes que solo miran el precio no lograron predecir la dirección. Esta usa información nueva: el evento del reporte de resultados y la reacción del mercado a él. La deriva posterior al anuncio es de las anomalías más replicadas. Tras una reacción fuerte, el precio tiende a seguir en esa dirección durante semanas, porque la información se incorpora poco a poco. Además produce señales concretas y fechadas: abrir esta acción después de su reporte y mantenerla unas 4 semanas.

## Diseño fijo

- **Universo:** 60 empresas estadounidenses grandes, fijado antes de mirar resultados:

  AAPL MSFT AMZN GOOGL META JNJ XOM JPM WFC PG CVX VZ PFE KO HD MRK PEP INTC CSCO DIS BAC ORCL CMCSA V MA UNH WMT C IBM MO AMGN MCD MMM GILD BMY ABBV QCOM SLB UPS NKE CVS LLY MDT HON BA COST TXN USB NVDA T ADBE CRM NFLX TMO ABT LOW SBUX GS CAT DE.

  Se descarta la empresa cuyo CIK no se pueda verificar en EDGAR. El sesgo de supervivencia del universo se reconoce, y por eso la métrica principal es largo frente a corto.
- **Datos:**
  - Cierres diarios ajustados de Alpaca (SIP), 2016–2024, y SPY como mercado.
  - Fechas de reporte: 8-K con ítem 2.02 de EDGAR. El bloque 2025+ sigue sellado.
- **Reacción (EAR):** rendimiento de la acción menos el de SPY desde el cierre previo a la fecha del 8-K hasta el cierre de la sesión siguiente a esa fecha. Con eso se cubren anuncios antes de la apertura y después del cierre.
- **Posición:**
  - Si EAR > +3 %, se compra al cierre de esa segunda sesión y se mantiene 20 sesiones, cubierta con SPY.
  - Si EAR < −3 %, posición vendida, igual cubierta.
  - Costo: 4 pb por evento (dos lados y la cobertura).
- **Métrica principal:** CAR neto, el rendimiento acumulado en exceso de SPY en las 20 sesiones posteriores, firmado por el signo de la señal, promediado en los eventos de 2022–2024.
- **H1:** el CAR neto firmado medio es mayor que 0. Bootstrap por conglomerados trimestrales de calendario (4000 réplicas, semilla 20261209), unilateral, p < 0,05.
- **Condición de adopción:** si H1 pasa, la ficha muestra la alerta «abrir / evitar» tras cada reporte con reacción fuerte y una cuenta simulada en vivo la sigue. Antes de cualquier otro uso, se valida en vivo.
- **Descriptivo:**
  - Lo mismo en 2016–2021.
  - El lado comprado y el vendido por separado.
  - El CAR por día, de 1 a 20.
  - El número de eventos.

## Adenda C7

```propuesta
{"id": "LAB-27", "mecanismo": "Los inversores tardan en incorporar por completo la información de un reporte; tras una reacción fuerte el precio sigue en la misma dirección durante semanas (deriva posterior al anuncio)", "referencia": "Bernard y Thomas 1989 (deriva posterior al anuncio); Brandt, Kishore, Santa-Clara y Venkatachalam 2008 (rendimiento del anuncio como medida de sorpresa); Chan, Jegadeesh y Lakonishok 1996", "informacion": "fechas de reporte 8-K ítem 2.02 (EDGAR) y reacción del precio de 60 empresas grandes frente a SPY", "frecuencia": "eventos (trimestral por empresa)", "variantes": 1, "n_esperado": 300, "sigma": 0.06, "efecto_esperado": 0.01}
```
