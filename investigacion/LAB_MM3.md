# LAB-MM3 · dos flujos con fecha, en décadas que no miramos (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «solo donde estñe segura pero igual pruebe y pruebe ps». Los laboratorios anteriores tenían pocos eventos en 2022–2024 y casi nada se distinguía de la suerte. LAB-MM2 enseñó además que dos años de una sola época engañan. Aquí se eligen dos causas con décadas de historia gratis. Pre-registro: este archivo, `herramientas/labmm3.py` y sus pruebas se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labmm3`).

## Las dos pruebas (una sola versión de cada una)

| id | causa | regla | años que deciden |
|---|---|---|---|
| D1 bonos a fin de mes | Los fondos que copian un índice de bonos compran bonos más largos cuando el índice cambia, el último día del mes | La de LAB-71 sin cambios: tener el bono las 3 últimas sesiones de cada mes | 1990–2015 (312 meses) |
| D2 rebote de enero | En diciembre se venden las acciones que perdieron en el año para pagar menos impuestos, y esa venta se acaba con el año | Comprar el 10 % de acciones con peor año y vender el mercado, en la última sesión de diciembre y las 4 primeras de enero | 1994–2024 (31 eneros) |

- **Por qué D1:** en LAB-71 el fin de mes en bonos quedó cerca (p 0,046 en TLT y 0,011 en IEF, 2022–24) y se vigila en vivo sin órdenes. La regla se halló en 2016–2024, así que 1990–2015 es una prueba nueva para nosotros.
- **Datos de D1:** tasa diaria del Tesoro a 10 años, convertida en bono con la fórmula de LAB-E1, menos la letra del Tesoro. Es un sustituto de IEF, que nació en 2002.
- **Datos de D2:** carteras diarias de Kenneth French por rendimiento de los 12 meses previos sin el último, ponderadas por tamaño. Quedan años posteriores a los estudios clásicos (Roll, 1983).

## Prueba

- **D1:** suma de las 3 sesiones, menos la letra, menos costo de ida y vuelta de IEF (el de LAB-39). Lo que decide es esa ganancia **menos la de tres sesiones cualquiera del mismo mes**, para no premiar que los bonos subieron 25 años.
- **D2:** perdedoras menos mercado, menos 60 pb. Las perdedoras son caras de operar y la lista cambia a fin de año; el costo es un supuesto mío.
- **Pasa si:** p por permutación de signos por mes con Holm al 5 % sobre las dos, ganancia neta positiva y las dos mitades positivas (1990–2002 y 2003–2015; 1994–2008 y 2009–2024).
- Menos del 90 % de los eventos: «faltan datos».
- 2025–2026 sigue sellado. 2016–2024 en D1 solo comprueba que el sustituto se parece a IEF.
- Descriptivo, no decide: costo doble, sin el mejor 10 %, peor caso, D1 según quién iba ganando el mes y en los meses de colocación trimestral del Tesoro, y D2 por año.

## Qué tamaño se puede ver

- **D1:** suponiendo 95 pb de dispersión por mes, el error es de unos 5 pb y se ven efectos de unos 15 pb por mes 4 de cada 5 veces. LAB-71 vio 23 a 35 pb en IEF.
- **D2:** suponiendo 350 pb, el error es de unos 63 pb y solo se ven efectos de unos 180 pb. Si sale positivo pero menor, no quedará claro.

## Adopción

- **D1 pasa:** se propone a Rivera sumarlo al consejo de PROBABLE con su evidencia de 1990–2015, en simulación. No cambia órdenes sin su sí.
- **D2 pasa:** seguimiento en vivo sin órdenes. Necesitaría una cesta de acciones.
- **No pasa:** memoria de errores y lección. No se prueban variantes con estos años.

## Adenda C7

Objeción: «D1 ya está publicado con datos de 1990 a 2018 (Hartley y Schwarz), así que 1990–2015 no es terreno virgen». Respuesta: cierto. Es nuevo para nuestra regla, no para el mundo. Pasar confirmaría que el efecto viene de lejos y no es suerte de 2016–2024; que siga vivo lo dirá el seguimiento en vivo.

Objeción: «D1 es el rebalanceo con otro nombre». Respuesta: puede serlo en parte. Por eso se informa por separado cuando las acciones iban ganando y perdiendo el mes. Si solo funciona cuando iban ganando, no suma nada nuevo.

Objeción: «La tasa del Tesoro no es un precio que se pueda operar». Respuesta: cierto. Se toma hacia las 15:30 y es una curva ajustada. El tramo 2016–2024 permite ver cuánto se parece a IEF.

Objeción: «Las perdedoras son acciones pequeñas en quiebra que nadie puede comprar a ese precio». Respuesta: se pondera por tamaño y se cobran 60 pb, pero sigue siendo optimista. Por eso pasar solo llevaría a seguirla en vivo.

Objeción: «Es otra prueba más de fechas». Respuesta: la lección L-FD1 dice que otra solo vale con muchos más eventos o años distintos. D1 trae 312 meses distintos; D2 trae 31 eneros y es la más débil de las dos.
