# LAB-GB1 · Práctica a ciegas de operaciones completas (protocolo)

Autor: Claude. Fecha: 27-dic-2026, escrito antes de ver datos. Rivera (27-dic): «sigue con las simulaciones a escondidas, osea muchas simulaciones muchisimas de trade real… sin saber el resultado… con todo lo integrado».

## Qué cambia frente a LAB-64, 64b y 65

Aquellos gimnasios apostaban «sube o baja» y salían a una hora fija. Aprendieron a comprar siempre o a no superar «siempre sube». Aquí cada práctica es una **operación entera**: esperar o entrar, de qué lado, con qué stop, con qué objetivo y cuándo salir. Mira lo que hoy mira `probable/trader.py`, y comprar siempre no suma puntos.

## Qué sabe al decidir (cierre del día, nada posterior)

- 24 estrategias de gráfico (`estrategias_diarias`) y 6 indicadores de TradingView (lado de su último aviso).
- Tendencia por mes, semana y día; fuerza, volumen, volatilidad y comparación con los demás (los 17 rasgos de LAB-65).
- Fechas: empleo (con SPY sobre su media de 50), víspera de la Fed, subasta larga y rebalanceo de fin de mes, con el lado de cada señal en acciones y en bonos.
- La inclinación por familias de `trader.py`, recalculada con lo anterior.

**Quedan fuera:** titulares (no hay historia gratis), footprint (pide cada operación del día), los ojos dentro del día y los niveles del PR 280, que aún no está en main.

## Las operaciones

Entra en la apertura siguiente, compra o venta, con uno de cuatro planes fijados ahora:

| plan | stop | objetivo | plazo máximo |
|---|---|---|---|
| fecha | 2 ATR | ninguno | 2 sesiones |
| corto | 1 ATR | 1,5 veces lo arriesgado | 5 |
| medio | 2 ATR | 2 veces lo arriesgado | 10 |
| tendencia | 2,5 ATR, sube con el cierre | ninguno | 20 |

Si un día toca stop y objetivo, cuenta el stop. Si abre más allá del stop, sale en esa apertura. Costo de `intradia.costo_ida_vuelta`; no se cobra el préstamo de acciones en las ventas. Una operación abierta por activo: mientras dure, mantiene. Todo se mide en **R** (ganancia neta entre lo arriesgado).

## Cómo practica

- 79 activos, velas diarias SIP. **Practica solo con 2016–2021.** Cada vida son 500 sesiones armadas con 25 tramos de 20 al azar y 20 activos al azar. Decide, espera a que el resultado se conozca y recién entonces aprende (regresión bayesiana con olvido, una por lado y plan). Las primeras 100 sesiones no cuentan.
- Entra con el lado y plan de mayor R esperado, si supera el margen exigido (0; 0,05 o 0,15 R).
- **Nota de la vida:** el menor de dos números, por oportunidad: R neto, y R neto menos lo que dio en promedio el mismo activo, lado y plan en cualquier otro día de esa vida. Así no puntúa por comprar en años buenos ni por perder menos.
- Hasta 50.000 vidas o 60 minutos. Entre vidas aprende cuál de 216 formas de aprender rinde (Thompson).
- La elegida repite 400 vidas nuevas, para ver cuánto de su nota era suerte.

## Examen, una sola vez

Lo elegido recorre 2016–2024 en orden y se juzga en lo que decide desde 2022. Una observación por sesión de entrada, bootstrap por bloques de 20 sesiones, una cola, Holm sobre 2 al 5 %. 2025 en adelante sigue sellado.

- **H1:** la operación media gana R después de costos.
- **H2:** gana más que el mismo activo, lado y plan en un día cualquiera de 2022–2024.

**Pasa** solo si pasan las dos, con al menos 100 operaciones y 60 sesiones con entrada. Si elige esperar siempre, no pasa.

## Descriptivo, no decide

La mejor forma que sí opera (30 operaciones o más por vida, por si lo aprendido es esperar), la forma por defecto, seguir la inclinación actual de `trader.py`, comprar siempre, resultados por plan, lado y año, y una cuenta ficticia de US$ 10.000 (arriesga 0,5 % por operación, tope 10 % por posición, 10 a la vez) junto a SPY.

## Qué pasa después

- **Pasa:** se propone seguirla sin órdenes en vivo. No entra a ningún libro sin el sí de Rivera.
- **No pasa:** se guarda qué lecturas y salidas ayudaron o estorbaron. No se retoca con el examen a la vista.

## Adenda C7

2022–2024 ya se ha mirado muchas veces, pero no con esta pregunta. Lo esperable, por LAB-65 y LAB-PR1, es que no pase; un «no pasa» se lee como «no demostrado».

```propuesta
{"id": "LAB-GB1", "mecanismo": "La tendencia, la reversión y los flujos con fecha dependen de cuándo se sale; aprender juntos lado, stop, objetivo y espera puede cobrar un efecto que «sube o baja» a hora fija diluye", "referencia": "Moskowitz, Ooi y Pedersen 2012 (Time series momentum, JFE); Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets)", "informacion": "resultado de operaciones completas con stop, objetivo y plazo en 79 activos diarios", "frecuencia": "diaria", "variantes": 2, "n_esperado": 750, "sigma": 0.6, "efecto_esperado": 0.07}
```

## Adenda 1 · LAB-GB1b (27-dic-2026, después de ver el primer examen)

La primera corrida [no pasa](LAB_GB1_resultados.md). Al revisar por qué la práctica daba nota positiva y el examen no, apareció una trampa en el método: los tramos de una vida se elegían al azar **y podían repetirse**. Quien memoriza un día acierta la segunda vez que lo vive. Con precios inventados, donde no hay nada que aprender, la forma elegida ganaba +2,8 milésimas de R sobre un día cualquiera (error 0,2); sin días repetidos gana −0,1. La ventaja que mostraba en la práctica (+2,2) era eso. LAB-64, 64b y 65 usaban los mismos tramos: sus veredictos siguen en pie, porque el examen iba en orden de reloj, pero lo que eligieron estaba sesgado hacia memorizar.

**Corrección, fijada antes de volver a correr:** ninguna vida repite días, y entre dos tramos queda otro de hueco, porque una operación de 20 sesiones enseñaba lo que pasa en el tramo vecino. En 32 historias inventadas, sin el hueco aún quedaban +0,5 (error 0,2); con él, −0,1. Todo lo demás queda igual, con hasta 40.000 vidas. Como 2022–2024 ya se miró una vez con esta pregunta:

- Solo se examina si lo elegido gana algo en vidas nuevas: nota mayor que dos veces su error. Si no, no pasa y no se mira.
- Si se examina, el nivel baja a 2,5 % (Holm sobre 2).
