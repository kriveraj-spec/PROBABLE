# LAB-40 · Cuando el precio rompe el rango de 2 horas, ¿revierte o sigue? (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-40`). Fecha: 2026-12-11.

## Por qué

Rivera quiere que PROBABLE sepa **cuándo sube y cuándo baja**. Las reglas fijas de dirección fallan (LAB-1 a LAB-39). El rango de 2 horas, en cambio, está validado (cobertura de 89–90 %; LAB-38 lo mejoró). Esta prueba usa el rango como *condición*: solo pregunta por la dirección cuando el precio acaba de hacer algo raro, salir del rango del 90 %. Si el movimiento vino de alguien que necesitaba liquidez, quien la provee cobra una reversión (Grossman y Miller 1988; Nagel 2012). Si vino de información nueva que se incorpora despacio, sigue. Es una pregunta de dirección condicionada que el agente puede usar en vivo, porque ya calcula ese rango.

## Diseño fijo

- **Datos y rango:**
  - 15 activos con barras SIP de 15 minutos (los de LAB-38).
  - Rango vigente en vivo: `intradia.tabla(..., en_curso=True)` con la σ realizada de `lab25.realizada`.
  - Cuantiles 5 % y 95 % de z calibrados en 2016–2021.
- **Evento:**
  - La ventana de 2 horas que empieza en la barra t termina fuera del rango, con r < q05·s o r > q95·s.
  - Se conoce al cierre de la barra t + 8.
  - Por activo y día se toma solo la **primera** ruptura, para no contar la misma varias veces.
  - Debe caber otra ventana completa de 2 horas en la misma sesión.
- **Regla R (revertir):**
  - Al cierre de la barra en que se confirma la ruptura, apostar contra ella durante las 2 horas siguientes: rendimiento firmado = −signo(r de la ruptura) × r siguiente.
  - Neto: se resta el costo de ida y vuelta, 2 × (medio spread medido o 2 pb, + 1 pb).
- **Periodos:** 2016–2021 solo descriptivo. La prueba es 2022–2024. 2025+ sigue sellado.
- **Agregado:** media por fecha de los rendimientos netos firmados de todos los eventos de ese día; quedan las fechas con al menos un evento.
- **H1:** la media diaria neta de R es mayor que 0 en 2022–2024. Bootstrap por bloques circulares de 20 fechas, 4000 réplicas, semilla 40, unilateral, p < 0,05.
- **H2 (informativa, también pre-registrada):** la media bruta firmada es distinta de 0 (bilateral, p < 0,05). Si es negativa, el precio *sigue* tras la ruptura. Sirve para la ficha aunque no pague costos. No decide adopción.
- **Adopción:**
  - Si H1 pasa, la ficha dirá «rompió el rango: suele revertir en las 2 horas siguientes».
  - En un PR aparte, un libro paper que lo opere, con su control al azar.
  - Solo simulación.
- **Descriptivo:**
  - por activo;
  - rupturas al alza frente a la baja;
  - por año;
  - por tramo del día;
  - acierto del signo.

## Adenda C7

Si el revisor objeta, la respuesta se agrega aquí antes de etiquetar.

```propuesta
{"id": "LAB-40", "mecanismo": "Una ruptura del rango de 2 horas causada por demanda de liquidez se corrige cuando entran proveedores de liquidez, que cobran la reversión; si la causa es información lenta, el precio sigue", "referencia": "Grossman y Miller 1988 (Liquidity and market structure, J. Finance); Nagel 2012 (Evaporating liquidity, RFS); Heston, Korajczyk y Sadka 2010 (Intraday patterns in the cross-section of stock returns)", "informacion": "barras SIP de 15 minutos de 15 activos y el rango de 2 horas validado (LAB-38)", "frecuencia": "intradía (2 horas tras la ruptura)", "variantes": 1, "n_esperado": 700, "sigma": 0.003, "efecto_esperado": 0.0004}
```
