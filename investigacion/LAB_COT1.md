# LAB-COT1 · el índice COT de los comerciales, «smart money» (protocolo)

Autor: Claude. Fecha: 2026-12-27. Pedido de Rivera (27-dic): «Usa el smart money inteligence como indicador», y aclaró: «supuestamente es algo de COT». No se encontró un indicador de TradingView con ese nombre exacto. Se prueba lo que calculan los de esa familia (COT Index, Tims Smart Money COT-Index, OTC COT / smart money Index 2.0). Si Rivera trae el enlace o el código del suyo, se compara con esto. Pre-registro: este archivo, `probable/cot.py` y `herramientas/labcot1.py` se suben antes de la primera corrida con resultados.

## Qué es

La CFTC publica cada viernes cuántos contratos de futuros tenían el martes tres grupos: comerciales (productores, bancos y empresas que se cubren, el «dinero inteligente»), grandes especuladores y pequeños. El índice COT dice dónde está la posición neta de un grupo frente a su rango de las últimas semanas: 0 es lo más vendido y 100 lo más comprado. Esos indicadores leen 80 o más de los comerciales como alcista y 20 o menos como bajista.

## Qué es nuevo y qué no

[LAB-T3](LAB_T3_resultados.md) probó a los **especuladores** al revés, en SPY, TLT y oro, 156 semanas y 2016–2024: no pasó. Aquí es nuevo: el grupo es el de los **comerciales**, hay 13 mercados en 1993–2015 (años que PROBABLE no miró con este dato) y 21 ETF en 2016–2024, y se compara con un control que solo usa el precio. Los comerciales suelen vender cuando sube y comprar cuando baja, así que el índice podría ser solo «lo que cayó mucho» con otro nombre.

## Regla

- **Datos:** informe clásico (*legacy*, solo futuros) del portal de datos abiertos de la CFTC. 1993–2015: siete divisas contra el dólar (Reserva Federal, sin intereses), bolsa de EE. UU. (Kenneth French), bonos del Tesoro a 2 y 10 años (reconstruidos con la curva oficial) y petróleo, gas y combustible de calefacción (futuros de NYMEX que publica la EIA, sin contar el salto al cambiar de contrato). 2016–2024: SPY, QQQ, IWM, DIA, TLT, IEF, SHY, GLD, SLV, CPER, USO, UNG, CORN, SOYB, WEAT, FXE, FXB, FXY, FXA, FXC y FXF. 2025+ sellado.
- **Señal:** índice COT de los comerciales con ventana de 26, 52 o 156 semanas. 80 o más: comprado. 20 o menos: vendido. En medio: fuera. Se mantiene mientras siga en la zona.
- **Cuándo se sabe:** posición del martes, publicada el viernes a las 15:30 de Nueva York. Se decide al cierre de la primera sesión posterior y cuenta desde la siguiente. Antes de octubre de 2000 salía cada dos semanas: se espera una semana más. En los cierres del gobierno de 2013 y 2018–19 y en el ataque informático de 2023 se espera hasta que todo estuvo publicado. Una lectura con más de 21 días caduca.
- **Tamaño y costos:** cada mercado apunta a 10 % de volatilidad anual con su σ de 60 sesiones, sin pasar de 1 vez. Costo de ida y vuelta: 5 pb en 1993–2015 y la regla N (`lab39.costo`) en los ETF. La cartera es el promedio de los mercados. No se cobra el préstamo de los cortos (favorece a la regla).

## Pruebas

Bootstrap por bloques de 20 sesiones (`lab39.bootstrap`), semilla 101, unilateral.

- **H1, decide:** se elige la ventana con mejor Sharpe en 1993–2015. Pasa si ahí gana con p < 0,05 (Holm sobre las 3 ventanas) **y** la misma ventana gana en 2016–2024 con p < 0,05.
- **H2, dice si el informe aporta:** en 2016–2024 la regla elegida gana más, a igual volatilidad, que la misma regla hecha con el precio al revés (comprar cerca del mínimo de la ventana y vender cerca del máximo).
- **Descriptivo:** las tres ventanas en los dos tramos, los especuladores y los pequeños leídos al revés, «siempre comprado» y cada mercado por separado.

Antes de la corrida se hace un sondeo que solo cuenta informes y precios por mercado, sin calcular ningún rendimiento.

## Adopción

No toca órdenes ni lo que corre en vivo. Como Rivera pidió usarlo, la lectura semanal se suma a los indicadores de PROBABLE pase o no, siempre con su historial al lado. Solo si pasan H1 y H2 se propone como señal en sombra, con el sí de Rivera. No vota en el consejo sin eso.

```propuesta
{"id": "LAB-COT1",
 "mecanismo": "Los productores y empresas que se cubren pagan a los especuladores por asumir su riesgo, y conocen su mercado; en los extremos de su posición el precio debería moverse a su favor",
 "referencia": "Basu y Miffre (2013), Capturing the risk premium of commodity futures: the role of hedging pressure; en contra, Sanders, Irwin y Merrin (2009), Smart Money",
 "informacion": "Posiciones semanales de los comerciales (informe COT clásico) en 13 mercados 1993–2015 y 21 ETF 2016–2024",
 "frecuencia": "semanal",
 "variantes": 3,
 "n_esperado": 1196,
 "sigma": 1.0,
 "efecto_esperado": 0.069}
```

## Adenda C7

- «potencia insuficiente»: con 23 años y tres ventanas se ve un Sharpe de alrededor de 0,6 el 80 % de las veces; el efecto esperado (0,5) queda un poco por debajo. Se corre igual porque es un pedido directo de Rivera y los datos ya son los más largos que hay gratis. Un «no pasa» se lee como «no hay una ventaja grande».
