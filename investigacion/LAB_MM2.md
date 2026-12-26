# LAB-MM2 · tres señales semanales en muchas criptos (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «claro osea solo donde estñe segura pero igual pruebe y pruebe ps» y «sigue todos los hijos». LAB-MM1 dejó dos lecciones: a plazos cortos lo que hay antes de costos es del tamaño del costo, y con 3 monedas no se distingue la suerte. Aquí se busca donde el movimiento semanal (cerca de 10 %) es mucho mayor que el costo, y se comparan 50 criptos entre sí en vez de adivinar si sube el mercado. Pre-registro: este archivo, `herramientas/labmm2.py` y sus pruebas se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labmm2`).

Un **perpetuo** es un contrato que sigue el precio de la cripto sin vencer. Cada pocas horas un lado le paga al otro la **financiación**: si hay muchos comprados, pagan los comprados.

## Las tres pruebas (regla fija, una sola versión de cada una)

| id | causa | regla | fuente |
|---|---|---|---|
| C1 fuerza relativa | La atención llega por oleadas y tarda en repartirse entre monedas | Comprar el quinto que más subió en 21 días y vender el quinto que menos | Liu, Tsyvinski y Wu (2022) |
| C2 financiación barata contra cara | Quien paga mucho por estar comprado suele ser quien compra de más con dinero prestado | Comprar el quinto que menos financiación pagó en 7 días y vender el que más pagó. Cuenta el precio y la financiación | Prima de acarreo; Schmeling, Schrimpf y Todorov (2023) para cripto |
| C3 cobrar la financiación | Los que quieren estar comprados con deuda pagan por ello | En BTC y ETH, contado comprado y perpetuo vendido mientras la financiación de 7 días, por año, supere a la letra del Tesoro. No depende de si sube o baja | Schmeling, Schrimpf y Todorov (2023) |

- **Cuándo:** se decide con el cierre UTC del domingo y se mantiene una semana.
- **Cuáles (C1 y C2):** las 50 de más volumen en los 30 días anteriores, con datos todos esos días. Mínimo 25. Sin monedas atadas al dólar ni índices.
- **Sin sesgo de supervivencia:** el archivo conserva los contratos retirados. Si uno se retira a media semana, sale al último precio.

## Prueba

- Resultado semanal sobre el capital, neto de costos. En C1 y C2 las dos patas suman 1 de capital, sin apalancar.
- Costo por lado: perpetuo 10 pb; en C3, 19 pb entre las dos patas. Solo se paga lo que cambia.
- C3 usa 1,5 de capital por cada 1 de contado y se mide **por encima de la letra del Tesoro**. Fuera, vale 0.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes, Holm al 5 % sobre las tres, y 2020–2021 > 0. 2025–2026 sigue sellado.
- Menos del 90 % de las posiciones con precio y financiación: «faltan datos», p = 1.
- Descriptivo, no decide: costo doble, sin el mejor 10 %, peor semana, por año, aporte de comprados, vendidos y financiación, y relación entre C1 y C2.

## Qué tamaño se puede ver

Con 156 semanas y una dispersión supuesta de 300 pb, C1 y C2 detectan unos 60 pb por semana 4 de cada 5 veces. C3, con 20 pb supuestos, unos 4 pb. Los dos supuestos son míos, anteriores a la corrida.

## Adopción

- Pasa Holm: seguimiento en vivo **sin órdenes** con el umbral escrito antes, y pieza del consejo.
- No pasa: memoria de errores y lección. No se prueban variantes con estos años.
- **Aunque pase, hoy Rivera no podría operarla en Alpaca:** no ofrece perpetuos ni ventas en corto de cripto. Haría falta otra bolsa, y eso es decisión suya.

## Adenda C7

Objeción: «C1 repite M3 de LAB-MM1». Respuesta: M3 decidía si estar comprado en BTC, ETH y LTC. C1 compara monedas entre sí y va cubierta. Aun así usa la misma idea de fondo y cuenta como prueba nueva.

Objeción: «C3 no puede perder». Respuesta: en estos datos casi no puede, y por eso el riesgo que importa no se ve aquí: que la bolsa quiebre (FTX, 2022), congele retiros o liquide la pata vendida en una subida brusca. Pasar significaría «paga más que la letra», no «es seguro».

Objeción: «El diseño tiene solo dos años y fueron de euforia». Respuesta: cierto. Los perpetuos empezaron a tener muchas monedas en 2020. Por eso manda 2022–2024, que incluye una caída grande.

Objeción: «Vender monedas pequeñas puede ser imposible o carísimo en un pánico». Respuesta: cierto; se limita a las 50 de más volumen y se informa el resultado con costo doble y la peor semana.

## Fe de errata (25-dic-2026, después de la primera corrida)

La revisión de Codex en el PR 253 encontró que a una posición con algunos días sin dato de financiación se le sumaban solo los días presentes y contaba como completa. Ahora una semana con un hueco cuenta como dato faltante, salvo el día en que el contrato se retira. El arreglo se escribió antes de mirar los resultados. Se repite la corrida con las mismas reglas. Primera corrida, neto semanal y p de 2022–2024: C1 −24,5 (0,83); C2 +26,5 (0,21); C3 +0,7 (0,35). La segunda corrida dio las mismas cifras: el arreglo no cambió ningún resultado.
