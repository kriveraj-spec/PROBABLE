# LAB-SR1 · la rotación de sectores, en doce países que no son EE. UU. (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «sigue… pruebe y pruebe». Pre-registro: este archivo y `herramientas/labsr1.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labsr1`).

## De dónde sale

En [LAB-R5](LAB_R5_resultados.md), tener cada mes las 3 de 10 industrias con mejor año le ganó al mercado de EE. UU. por 23,6 pb al mes en 2010–2024, con p 0,10. Es una pista: 180 meses no alcanzan para decidir. Ajustarla con esos mismos años sería engañarse. Aquí se juzga la misma regla en otros países.

## La prueba (una sola versión)

- **Países:** Reino Unido, Japón, Alemania, Francia, Canadá, Australia, Suiza, Italia, España, Países Bajos, Suecia y Hong Kong. Se eligen por tamaño, antes de mirar datos.
- **Regla:** cada mes, tener por igual los 3 sectores que más subieron en los 12 meses anteriores. Un sector cuenta si tiene 5 empresas o más; un país, si tiene 6 sectores o más.
- **Vara:** todos los sectores del mismo país por igual. En LAB-R5 esa vara dio +28,9 pb.
- **Costo:** 20 pb por la parte de la cartera que se cambia, unas cuatro veces lo cobrado en EE. UU.
- **Decide:** el promedio de los países en cada mes, 1995–2024. p por permutación de signos por mes, unilateral.
- **Pasa si** p < 0,05, exceso positivo en 1995–2009 y en 2010–2024, neto positivo, y al menos 8 de los 12 países a favor.
- **Barra dura:** p < 0,05/46 = 0,0011.
- 2025–2026 sigue sellado: el lector descarta esos meses al abrir el archivo.

## Límites conocidos

- Los sectores se mueven juntos entre países (la tecnología ganó en casi todos después de 2010). La segunda mitad no es independiente de lo visto en EE. UU.; la primera lo es más. Por eso se piden las dos.
- El impulso de industrias se publicó en 1999. Una ventaja que solo aparezca antes de 2010 no sirve hoy.
- Son carteras de papel con todas las empresas del sector, no fondos que se puedan comprar.
- Los datos son de Jensen, Kelly y Pedersen, con licencia CC BY-NC 4.0: sirven para investigar y no para vender. No se guardan en el repositorio.

## Comprobado antes con precios inventados

En 12 historias al azar da −3,7 ± 0,5 pb por mes, que es su costo. Un impulso plantado se detecta.

## Adopción

Pasar da vigilancia **sin órdenes** con fondos de sectores de EE. UU. Pasar además la barra dura permite proponerle a Rivera un libro paper. Si no pasa, la pista de LAB-R5 se cierra: memoria de errores y lección.

## Adenda C7

Objeción: «LAB-4 ya probó fuerza relativa». Respuesta: comparaba pocos fondos de EE. UU. en pocos años. Objeción: «es buscar hasta que algo pase». Respuesta: es una sola prueba, con la regla ya fijada en LAB-R5, y cuenta en la barra dura.

## Revisión después de ver el resultado (25-dic)

LAB-SR1 pasa por poco (p 0,045). Antes de creerlo, `herramientas/labsr1b.py` lo ataca: costo doble, otros plazos, 2 o 4 sectores, sin tecnología, sin el país que más aporta, por años y contra EE. UU. Se escribió **después** de ver el resultado, así que solo describe: no cambia el veredicto y no se elige ninguna de esas versiones.

Resultado del ataque: [no aguanta](LAB_SR1_robustez.md). También se vio que los datos por sector empiezan en julio de 1999. Por eso la primera mitad va de julio de 2000 a 2009 y no desde 1995, y Países Bajos queda fuera: no junta 6 sectores con 5 empresas y un año de historia a la vez. El informe dice «9 de 12» a favor; son 9 de 11 con datos.
