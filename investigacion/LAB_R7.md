# LAB-R7 · dos ideas más de Quantpedia, en años que sus autores no miraron (protocolo)

Autor: Claude. Fecha: 2026-12-26. Rivera (26-dic): «haz lo mejor que creas». Mismo método que [LAB-R4](LAB_R4.md). Pre-registro: este archivo y `herramientas/labr7.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr7`).

Tras el error de LAB-R5, cada regla se copió del artículo preguntando sobre qué serie se calcula cada cosa.

## Las dos pruebas

| id | regla, como la escribe el autor | años del autor | años que deciden |
|---|---|---|---|
| F1 ciclo de los sectores en el mes | Al cierre de cada mes se ordenan los sectores por su rendimiento de 252 días. Tres mejores menos tres peores el día 1; al revés los días 2 y 3; otra vez a favor del cierre D−10 al cierre D−5, donde D es el último día del mes. El resto, efectivo | nueve fondos de sectores, dic 1998–2026 | 10 industrias, 1927–nov 1998 |
| F2 tres caídas en tendencia alcista | Si el precio está sobre su media de 200 días y cayó tres días seguidos, comprar al cierre y vender al cierre siguiente | SPY y cinco fondos más, 2006–2025 | mercado de EE. UU., 1927–2005 |

El artículo de F1 prueba dos versiones: contra SPY y contra las tres peores. Se toma la segunda, la de mayor ganancia. El de F2 recomienda tres caídas.

Leídas y no probadas: el día después de elecciones (la regla vende diferencias entre fondos que no existían antes, no la bolsa), aerolíneas en feriados (no hay datos de aerolíneas solas antes de 2015), impulso doble en materias primas (el autor usó todos los años de esos fondos), rotación entre Nasdaq y bitcoin (sin años nuevos) y tendencia en velas de un minuto (ya falló en LAB-72).

## Prueba

- F1 no necesita dinero neto: resultado del mes − 31 pb de costo (tres entradas y salidas en dos patas, al doble de SPY, más préstamo).
- F2: resultado del día − costo − lo que da el mercado un día cualquiera de esos años.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las dos.
- **Además hace falta:** exceso positivo en las dos mitades y neto positivo. **Barra dura:** p < 0,05/49 = 0,0010.
- Descriptivo: cada parte de F1 por separado, antes de costos.
- 2025–2026 sigue sellado.

## Límites conocidos

- Antes de los años setenta el índice diario arrastraba precios viejos: una caída tendía a seguir al día siguiente. Eso juega en contra de F2. Por eso se miran las dos mitades.
- El arrastre de precios también puede inflar el día 1 de F1. Las partes se muestran por separado para verlo.
- Se cobra el costo de hoy, no el de la época.

## Comprobado antes con precios inventados

En 8 historias al azar, F1 da −32,0 ± 1,8 pb por mes y F2 −1,6 ± 1,3 pb por día: lo que cuestan. Un ciclo plantado en F1 se detecta.

## Adopción

Pasar Holm da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores y menos confianza en la fuente.

## Adenda C7

Objeción: «LAB-1 y LAB-15 ya probaron comprar caídas». Respuesta: LAB-1 usó 2016–2024 y LAB-15 otras reglas y mercados; esta es la receta publicada en 79 años. Objeción: «LAB-5 y LAB-71 ya probaron el cambio de mes». Respuesta: miraban la dirección del mercado; F1 mira qué sectores ganan a otros.
