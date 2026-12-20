# LAB-74 · rebalanceo de fin de mes de los fondos de pensiones (protocolo)

Autor: Claude. Fecha: 2026-12-20. Bucle de mejora tras «¿cómo haríamos para ganar más?» (19-dic): lo único que funciona son eventos con fecha conocida, y LAB-71 mostró que el fin de mes mueve a los bonos (TLT +13/+17 pb/día, casi pasa). Aquí se prueba la causa más citada con dirección condicional: los fondos con pesos fijos (60/40, pensiones) rebalancean a fin de mes. Si en el mes las acciones le ganaron mucho a los bonos, venden acciones y compran bonos en los últimos días, y al revés (Harvey, Mazzoleni y Melone, 2025, «The Unintended Consequences of Rebalancing»). Pre-registro: este archivo y `herramientas/lab74.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab74`).

## Regla

- Señal al cierre de la sesión que está 6 antes del último día de bolsa del mes (el calendario se conoce de antemano): diferencia de rendimiento SPY − TLT desde el cierre del mes anterior hasta ese día.
- Operación en las 5 sesiones finales (hasta el cierre del último día): ir contra esa diferencia, largo TLT y corto SPY si las acciones iban ganando, al revés si iban perdiendo. Mismo dinero en las dos patas.
- Costo: ida y vuelta de SPY más el de TLT (`lab39.costo`). Barras diarias SIP ajustadas 2016–2024; 2025–2026 sellado.

## Prueba

- **H1 (juicio 2022–2024, una vez):** media neta por mes > 0, bootstrap por meses (semilla 74), unilateral p < 0,05; además la media de 2016–2021 > 0.
- **Descriptivo:** solo fines de trimestre; solo meses con diferencia grande (tercio alto según 2016–2021); correlación entre la diferencia del mes y la de los días finales.

## Adopción

Si pasa: señal validada (`calibraciones/senales_validadas.json`), pieza de eventos del cerebro y vigilancia en vivo junto a `fin_mes_vivo` (sin órdenes hasta después de la congelación). Si no: memoria de errores.

## Adenda C7

Objeción: «Solo 36 meses en 2022–2024: poca potencia». Respuesta: sí; por eso se pide además el mismo signo en 2016–2021 (72 meses) y un pase lleva solo a vigilancia en vivo.

Objeción: «Es lo mismo que el fin de mes de LAB-71». Respuesta: no; LAB-71 fue siempre largo TLT; aquí la dirección depende de lo que hicieron acciones y bonos en el mes, que es lo que predice la teoría del rebalanceo.

Objeción: «El rebalanceo ya es conocido y pudo desaparecer». Respuesta: es justo lo que mide 2022–2024.
