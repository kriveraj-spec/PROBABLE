# LAB-85 · indicadores de TradingView con las reglas de una guía de robots (protocolo)

Autor: Claude. Fecha: 2026-12-23. Pedido de Rivera (23-dic): «integra lo que puedas nomás, solo eso tengo, y claro, pruébalo con todo lo de PROBABLE también». Lo que tiene es la guía «De TradingView a MetaTrader» (@nico66fx): un texto para convertir un indicador Pine en un robot, con sus reglas de operación. PROBABLE usa Alpaca y no MetaTrader, así que se prueban las reglas y los indicadores, no el robot. Pre-registro: este archivo, `probable/pine.py`, `probable/indicadores_tv.py`, `probable/reglas_tv.py` y `herramientas/lab85.py` se suben antes de la primera corrida con precios reales.

## Qué es nuevo y qué no

LAB-66 y 69 (stop móvil sobre rupturas de canal) y LAB-78 (24 estrategias diarias, Supertrend entre ellas, calificadas por acierto al día siguiente) ya fallaron y no se repiten. Aquí es nuevo: el Supertrend en 15 minutos (el ejemplo de la guía), cinco indicadores populares que no se habían probado, y las reglas de la guía como un paquete medido contra la misma señal sin ellas.

## Regla

- **Indicadores** (valores de fábrica, fórmulas de Pine): Supertrend, UT Bot Alerts, Chandelier Exit, Squeeze Momentum, WaveTrend y Hull Suite.
- **Plazos:** velas SIP de 15 minutos de sesión regular en los 16 activos del laboratorio, y velas diarias en los 79 de `dias.UNIVERSO`. 2016–2024; 2025+ sellado.
- **Reglas de la guía:** aviso con vela cerrada y entrada en la apertura siguiente; una operación a la vez, que el aviso contrario cierra y da vuelta; stop fijo desde la entrada en la línea del indicador o, si no tiene o queda del lado equivocado, en el extremo de 10 velas; tamaño que arriesga 0,5 % de la cuenta hasta el stop; 500 velas de arranque; sin rejilla ni martingala. Se añade un tope de 1 vez la cuenta, porque PROBABLE no apalanca.
- **Stop en la simulación:** se ejecuta a su precio, o en la apertura si la vela ya abrió pasada. Costo: ida y vuelta de la regla N (`lab39.costo`), según el tamaño. No se cobra el préstamo de los cortos (favorece a los indicadores).
- **Tres versiones de cada señal:** «guía» (stop y riesgo de 0,5 %), «solo stop» (1 vez la cuenta) y «sin reglas» (1 vez la cuenta, sale solo con el aviso contrario).
- Cartera: promedio diario de los activos con igual peso.

## Pruebas (2022–2024, una vez)

Bootstrap por bloques circulares (`lab39.bootstrap`), semilla 85, unilateral.

- **H1:** de los 12 candidatos (6 indicadores × 2 plazos) se elige el de mejor Sharpe con «guía» en 2016–2021. Pasa si en 2022–2024 su rendimiento diario neto es > 0 **y** lo que gana sobre «siempre comprado» (descontando su β de 2016–2021) es > 0, los dos con p < 0,05.
- **H2:** el stop mejora la señal: «solo stop» menos «sin reglas», cada serie dividida por su σ de 2016–2021, promedio de los 12.
- **H3:** el tamaño por riesgo la mejora: «guía» menos «solo stop», medido igual. H2 y H3 se corrigen juntas con Holm.
- **Descriptivo, no decide:** las 24 estrategias diarias de PROBABLE con las mismas tres versiones, y las señales de eventos (víspera de la Fed, subastas, rebalanceo SPY−TLT y 4 pares) con y sin el stop de 10 sesiones.

## Control antes de los precios reales

El motor se corrió con precios al azar sin tendencia (camino de 100 y 1.000 pasos por vela): las tres versiones dan un Sharpe cercano a 0 (de −0,14 a +0,16, error típico 0,05–0,06), como debe ser. Un primer ensayo con máximos y mínimos inventados sin camino sí regalaba ganancias al stop; la causa eran esos datos falsos, no el motor.

## Adopción

Nada de esto toca órdenes ni lo que corre en vivo. Si H1 pasa: candidato a la liga en sombra, con el sí de Rivera. Si H2 o H3 pasan: propuesta de prueba en sombra, no un cambio en los libros paper. Si no: memoria de errores. En todos los casos quedan las fórmulas de Pine y el comparador, para probar rápido el indicador que Rivera traiga.

```propuesta
{"id": "LAB-85",
 "mecanismo": "Los indicadores de tendencia con stop buscan cortar pérdidas y dejar correr ganancias; si hay impulso en el precio, el stop y el tamaño por riesgo deberían mejorar la misma señal",
 "referencia": "Guía De TradingView a MetaTrader (@nico66fx); Kaminski y Lo (2014), When do stop-loss rules stop losses?",
 "informacion": "Barras SIP de 15 min (16 activos) y diarias (79 activos) 2016–2024 con seis indicadores de TradingView y reglas de stop y riesgo",
 "frecuencia": "15 minutos y diaria",
 "variantes": 12,
 "n_esperado": 1510,
 "sigma": 1.0,
 "efecto_esperado": 0.03}
```

## Adenda C7

- «potencia insuficiente: con estos datos el efecto esperado no se detectaría»: cierto para H1. Con 12 candidatos solo se vería un Sharpe de alrededor de 1,4; un efecto típico (0,5) pasaría inadvertido. Se corre igual porque es un pedido directo de Rivera y porque quien vende estos indicadores promete efectos grandes, que sí se verían. Un «no pasa» se leerá como «no hay una ventaja grande», no como «es exactamente cero». H2 y H3 comparan la misma señal consigo misma y tienen más potencia.
- Objeción propia: «2022–2024 ya se miró muchas veces». Sí; por eso un pase solo lleva a la sombra.
- Objeción propia: «falta comparar con un TradingView real». Las fórmulas se comprobaron contra cálculos a mano y una segunda versión del Supertrend, no contra avisos exportados de TradingView. `herramientas.comparar_tv` lo hace en cuanto haya un archivo exportado.

## Corrección del 23-dic-2026, después del primer veredicto

La revisión de Codex en el PR 247 encontró un error en el tamaño: la distancia al stop se medía desde el cierre del aviso y no desde la apertura en que se entra. Con un salto de apertura se arriesgaba más o menos del 0,5 % que dice la regla. Se corrige en `reglas_tv.operar` y se repite la corrida completa, sin cambiar nada más: mismos candidatos, tramos, umbrales y elección con 2016–21.

- **Vale el primer veredicto** (corrida 51412417705, NO PASA): H1 +0,04 pb/día, p 0,4175; H2 Sharpe −0,07, p 0,82; H3 Sharpe −0,10, p 0,86. H2 no usa el tamaño, así que no debería cambiar.
- La repetición es descriptiva porque 2022–24 ya se vio. Si alguna cifra pasara el umbral ahora, no se contaría como un pase: haría falta un estudio nuevo con datos no vistos.

Resultado de la repetición (corrida 51422287099, sobre `f6e39a7`): se elige la misma señal y nada cambia de lado. H1 +0,03 pb/día (p 0,416) y +0,14 sobre «siempre comprado» (p 0,244); H2 idéntica; H3 Sharpe −0,11 (p 0,898). En las 24 estrategias diarias de PROBABLE el tamaño por riesgo resta 0,17 de Sharpe y no 0,06. Las tablas de [resultados](LAB85_resultados.md) y `calibraciones/examen/` son de esta corrida corregida.
