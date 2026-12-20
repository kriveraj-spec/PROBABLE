# LAB-75 · más flujos obligados: el «roll» de los índices de materias primas y el rebalanceo en otros pares (protocolo)

Autor: Claude. Fecha: 2026-12-20. Bucle de mejora tras el pedido de Rivera del 20-dic: desarrollar PROBABLE «como si le metiera palta para realmente ganar algo». Las tres señales que pasaron (víspera de la Fed, subastas del Tesoro, rebalanceo de fin de mes) tienen la misma raíz: alguien está **obligado** a comprar o vender en una fecha conocida (L68). Aquí se buscan dos flujos obligados más. Pre-registro: este archivo y `herramientas/lab75.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab75`).

## Reglas

- **T1 · roll del petróleo (USO).** Los fondos que siguen el índice S&P GSCI cambian el contrato de futuros que vence por el siguiente entre el 5.º y el 9.º día hábil de cada mes: venden el contrato cercano. USO tiene el contrato cercano, así que esos días debería rendir menos (Mou, 2011, «Limits to Arbitrage and Commodity Index Investment: Front-Running the Goldman Roll»). Operación: corto USO desde el cierre del 4.º día de bolsa del mes hasta el cierre del 9.º (5 sesiones). Días hábiles = sesiones del NYSE.
- **T2 · roll del gas natural (UNG).** Igual que T1 con UNG.
- **T3 · rebalanceo de fin de mes en otros pares.** La regla de LAB-74 (señal 6 sesiones antes del fin de mes, ir contra la diferencia acciones − bonos del mes en las 5 sesiones finales) en QQQ−TLT, IWM−TLT, EFA−TLT y SPY−IEF, juntos con el mismo peso. Si pasa, da más operaciones por mes con la misma causa.
- Costo: ida y vuelta de cada pata (`lab39.costo`). Barras diarias SIP ajustadas 2016–2024; 2025–2026 sellado.

## Prueba

- **Juicio 2022–2024, una sola vez:** por cada T, media neta por ventana > 0 (para T1/T2, ganancia del corto), bootstrap por ventanas (semilla 75, 20.000 réplicas), p unilateral. Holm sobre las 3 pruebas con α 0,05. Además la media 2016–2021 debe tener el mismo signo.
- **Descriptivo (no decide), cuenta simulada:** qué habría hecho la cuenta «PROBABLE real» en dólares con la base en SPY (defensa 50/200) + el rebalanceo SPY−TLT, en dos tamaños:
  1. US$ 12.000 con margen y cortos (como la cuenta paper).
  2. US$ 100 sin margen ni cortos (una cuenta real chica: en EE. UU. el margen exige al menos US$ 2.000 de patrimonio): cuando la señal favorece a TLT pasa 25 % de SPY a TLT; cuando favorece a SPY no puede apalancarse y no hace nada.
  Además: freno por racha (tras 2 meses seguidos perdiendo, salta la señal siguiente) y tamaño por Kelly fraccionado (¼ de Kelly estimado solo con 2016–2021). Se compara con SPY comprado y mantenido.

## Adopción

Si T1 o T2 pasan: señal validada, vigilancia en vivo y libro paper (solo cuenta con cortos; en cuenta chica no se puede vender en corto). Si T3 pasa: los pares se suman a `paper_rebalanceo`. Lo que no pase, a la memoria de errores.

## Adenda C7

Objeción: «USO cambió su forma de renovar contratos en 2020 (reparte entre varios meses)». Respuesta: sí, por eso juzga 2022–2024; si el efecto murió con ese cambio, no pasa y se registra.

Objeción: «T3 está muy correlacionado con SPY−TLT, que ya pasó». Respuesta: sí; un pase solo significa más operaciones de la misma causa, no una señal independiente. Se dice así en el resultado.

Objeción: «La cuenta simulada usa 2016–2021, donde se diseñó LAB-74». Respuesta: es descriptiva y retrospectiva; no decide nada. El ¼ de Kelly se estima solo con 2016–2021 y se aplica a 2022–2024.
