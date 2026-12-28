# LAB-MM10 · ¿se acercan a su valor los fondos cerrados más baratos de lo normal? (protocolo)

Autor: Claude. Fecha: 2026-12-28. Un fondo cerrado tiene dos números que se publican cada día: el precio al que se negocia y lo que valen los bonos que tiene dentro. El precio suele andar por debajo o por encima, y esa distancia tiende a volver a lo normal. Patro, Piccotti y Wu (*Journal of Financial Research*, junio de 2017) compran los fondos con mejor retorno esperado según esa distancia y venden los peores. Reportan 18 % al año, según su resumen. De ahí no salen los años que usaron ni si descontaron costos. Pre-registro: este archivo, `herramientas/labmm10.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

La regla es más simple que la del artículo, que usa un modelo con parámetros por fondo. Aquí no hay parámetros que ajustar.

- **Fondos:** los de bonos municipales de LAB-MM9 que tienen precio y valor en Yahoo.
- **Señal:** al cierre de cada mes, distancia entre precio y valor, comparada con la media y la dispersión de ese fondo en las 250 sesiones anteriores.
- **Entrada y salida:** al cierre de la sesión siguiente, para conocer el valor publicado y no comprar al mismo precio que dio la señal. Se sale un mes después.
- **Grupos:** el 20 % más barato y el 20 % más caro, con el mismo peso.
- **Costo:** 15 pb por cada lado que se opera de verdad al cambiar la lista, y 5 % anual de préstamo sobre lo vendido en corto. Son supuestos.
- **Años:** 2009 a 2024. 2025 en adelante sigue sellado.

| prueba | qué hace cada mes |
|---|---|
| P1 | compra el 20 % más barato y se compara con la media de todo el grupo |
| P2 | compra el 20 % más barato y vende el 20 % más caro |

- **Pasa cada una si:** p por permutación de signos por mes con Holm al 5 % sobre las dos, ganancia neta y las dos mitades positivas (hasta junio de 2017 y desde julio de 2017). La segunda mitad es posterior al artículo.
- **Lectura:** «sirve para seguir» si pasa alguna. «Existe, pero no paga el costo» si ninguna pasa y alguna gana antes de costos con p < 0,025 y las dos mitades positivas. «No» en otro caso.
- **Datos completos:** todos los meses, con 30 fondos o más en cada uno.

## Qué no puede probar

- **P1 no es dinero contra cero.** Mide si elegir ayuda dentro del grupo. Una cuenta pequeña que compre esos fondos también gana o pierde con los bonos.
- **Faltan los fondos que desaparecieron**, porque Yahoo ya no los tiene. Cuando un fondo se fusiona o se liquida suele pagar cerca de su valor, y eso favorece a los baratos. La falta más bien resta ganancia, pero no hay forma de medirlo aquí.
- **Vender en corto estos fondos es difícil.** P2 dice si el efecto existe por los dos lados; la que se podría usar es P1.
- **Potencia:** son unos 190 meses. Con una dispersión supuesta de 100 pb al mes en P1 el error es de 7 pb, y vería una ganancia neta de 21 pb unas 4 de cada 5 veces.

## Antes de correr

Un sondeo cuenta fondos, meses, valores que faltan y saltos raros. No calcula rendimientos. Si obliga a corregir la lectura, se sube antes de la corrida.

## Qué cambia

- **Sirve para seguir:** un ataque aparte (LAB-MM10B) con costo doble, sin los eneros y sin los meses de crisis de 2009 y marzo de 2020. Solo si aguanta se propone seguirlo en vivo, sin órdenes.
- **Otro resultado:** se anota la lección. No se prueban otras distancias, plazos ni grupos con estos años.

## Adenda C7

Objeción: «El precio de cierre de un fondo poco negociado puede ser viejo y el rebote sería falso». Respuesta: por eso se entra una sesión después de la señal y no al precio que la dio.

Objeción: «Es el mismo dato de LAB-MM9». Respuesta: son los mismos fondos con otra causa. LAB-MM9 mira solo enero contra MUB; aquí se comparan fondos entre sí todos los meses. Si enero trae toda la ganancia, el ataque lo dirá.
