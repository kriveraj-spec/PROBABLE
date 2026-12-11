# LAB-39 · ¿El mercado sube de noche y no de día? (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-39`). Fecha: 2026-12-11.

## Por qué

Rivera quiere que PROBABLE sepa **cuándo sube y cuándo baja**. Las señales de dirección probadas hasta hoy buscaban *qué días* sube (LAB-1 a LAB-34) y ninguna sobrevivió. Esta pregunta es otra: *en qué tramo del día* sube. La literatura encuentra que casi toda la subida de las acciones de EE. UU. ocurrió entre el cierre y la apertura, mientras que la sesión aportó casi nada o restó (Cliff, Cooper y Gulen 2008; Kelly y Clark 2011; Lou, Polk y Skouras 2019, «tug of war»). El mecanismo propuesto es que el riesgo de mantener posiciones de noche, cuando no se puede operar, se paga con un premio, y que el flujo de la sesión (institucionales que operan de día) empuja en contra.

## Diseño fijo

- **Datos:** barras SIP de 15 minutos de 15 activos: los 16 de LAB-38 menos CPER, por sus huecos.
- **Precios:**
  - **Cierre:** el cierre de la última barra de la sesión regular (15:45–16:00 NY, o la última barra en días de cierre anticipado).
  - **Apertura:** la apertura de la barra de 9:30. Ambos son precios de operaciones reales.
- **Noche:** rendimiento de cierre de t − 1 a apertura de t. **Día:** de apertura de t a cierre de t.
- **Regla N (comprar de noche):** comprar al cierre y vender a la apertura, todos los días.
  - **Costo de ida y vuelta:** 2 × (medio spread medido de `intradia.MEDIO_SPREAD`, o 2 pb si falta, + 1 pb de deslizamiento).
  - Alpaca no cobra comisión.
- **Periodos:** 2016–2021 solo descriptivo, porque la regla no tiene parámetros. La prueba es 2022–2024. El bloque 2025+ sigue sellado.
- **Métrica principal:** rendimiento neto diario medio de una cartera igual peso de los 8 ETF de acciones (SPY, QQQ, IWM, DIA, XLE, XLF, XLK, XLV) siguiendo N, en 2022–2024.
- **H1:** esa media es mayor que 0. Bootstrap por bloques circulares de 20 sesiones, 4000 réplicas, semilla 39, unilateral, p < 0,05.
- **H2 (secundaria, también pre-registrada):** el rendimiento bruto medio de la noche supera al del día en la misma cartera, con la misma prueba sobre la diferencia diaria. H2 responde «¿cuándo sube?» aunque los costos impidan operarla.
- **Adopción:**
  - Si H1 pasa, se agrega un libro paper «noche» que compra al cierre (MOC) y vende a la apertura (OPG), con su control al azar, y la ficha dice «de noche suele subir».
  - Si solo pasa H2, se informa en la ficha como contexto, sin operar.
- **Descriptivo:**
  - cada activo por separado;
  - acierto del signo de noche y de día;
  - 2016–2021;
  - cada año.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría».

Respuesta: es cierto. Con 4 pb diarios, σ 0,8 % y unas 750 sesiones, t ≈ 1,4, así que la potencia es de alrededor del 40 %. Se acepta y se fija cómo leerlo:
- si H1 o H2 no pasan, el resultado es «no demostrado», no «no existe»;
- no se alarga la muestra hacia 2025+ ni se cambia el umbral después de ver datos;
- la noche tiene menos varianza que la sesión completa, así que el σ real de la regla N debería ser menor que 0,8 % (se informará);
- si queda cerca del umbral, el siguiente paso es la vigilancia en vivo, no otra prueba sobre los mismos años.

```propuesta
{"id": "LAB-39", "mecanismo": "El premio por cargar acciones de noche, cuando no se puede operar ni cubrir, se cobra entre el cierre y la apertura; durante la sesión el flujo institucional empuja en contra, así que la subida se concentra de noche", "referencia": "Cliff, Cooper y Gulen 2008 (Return differences between trading and non-trading hours); Kelly y Clark 2011 (Returns in trading versus non-trading hours, J. Economics and Finance); Lou, Polk y Skouras 2019 (A tug of war: Overnight versus intraday expected returns, JFE)", "informacion": "barras SIP de 15 minutos (aperturas y cierres de la sesión) de 15 activos", "frecuencia": "diaria (noche frente a día)", "variantes": 1, "n_esperado": 750, "sigma": 0.008, "efecto_esperado": 0.0004}
```
