# LAB-MM11 · ¿vuelven a su valor los demás fondos cerrados? (protocolo)

Autor: Claude. Fecha: 2026-12-28. LAB-MM10 encontró que los fondos cerrados de bonos municipales más baratos de lo normal le ganan a su grupo el mes siguiente. Si la causa es que el precio se aleja del valor publicado y luego vuelve, debe verse también en los fondos cerrados que tienen acciones, bonos de empresas, préstamos u otros países. Son otros fondos, no usados antes, aunque en los mismos años. Pre-registro: este archivo, `herramientas/labmm11.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

**La regla es la de LAB-MM10, sin cambiar un número:** al cierre de cada mes se mide la distancia entre precio y valor contra lo normal de ese fondo en 250 sesiones; se compra el 20 % más barato al cierre de la sesión siguiente y se vende un mes después. Costo de 15 pb por lado operado. De 2009 a 2024; 2025 en adelante sigue sellado.

- **Fondos:** los de NYSE y AMEX en el archivo de FINRA de junio de 2021 que no son municipales y cuyo valor diario publica Yahoo. Se quita el símbolo cuyo valor no cuadra con el precio (relación fuera de 0,5 a 2).
- **Dato malo:** un mes no usa el fondo cuya distancia saltó más de 25 % en un día en la ventana, porque suele ser una división de acciones ajustada en un solo lado.
- **Una sola prueba:** comprar baratos contra la media del grupo. No se prueba vender los caros, porque no está al alcance de una cuenta pequeña.
- **Pasa si:** p < 0,05 por permutación de signos por mes, con ganancia neta en total, hasta junio de 2017 y desde julio de 2017.
- **Datos completos:** todos los meses, con 40 fondos o más.

## Ataques, escritos antes de ver nada

Solo se corren si pasa. Cada uno pide lo mismo que la prueba principal, y aguanta solo si cumple los seis.

| ataque | qué podría explicar el resultado |
|---|---|
| A1 costo doble | 15 pb por lado son pocos |
| A2 sin eneros ni crisis | Todo vendría de enero, de 2009 o de febrero a abril de 2020 |
| A3 entrar una semana después | El precio de cierre era viejo y rebota solo |
| A4 sin valores raros | Errores de Yahoo en el valor |
| A5 descontando lo que se mueve con SPY | Los baratos serían solo los más arriesgados. Se resta SPY por lo que la diferencia se movió con él en los 12 meses anteriores |
| A6 solo contra fondos de riesgo parecido | Este grupo mezcla acciones y bonos. Se parte en dos según cuánto se mueve el valor, y se compara dentro de cada mitad |

## Lectura

- **Pasa y aguanta:** se propone sumar estos fondos al seguimiento mensual sin órdenes, en una lista aparte. No va al consejo hasta tener meses nuevos.
- **Pasa, pero no aguanta:** se anota el ataque que lo tumbó.
- **Existe, pero no paga el costo:** solo gana antes de costos, con las mismas exigencias.
- **No:** el resultado de LAB-MM10 pierde fuerza, porque su causa debería verse aquí, y así se anota en su seguimiento.
- En ningún caso se prueban otros umbrales, plazos ni subgrupos con estos años.

## Qué no puede probar

- **Los meses son los mismos de LAB-MM10.** Un mes de pánico golpea a todos los fondos cerrados a la vez, así que no es una confirmación del todo independiente.
- **Faltan los fondos que desaparecieron.** Igual que en LAB-MM10, no se puede medir cuánto cambia.
- **Potencia:** unos 190 meses. Con una dispersión supuesta de 180 pb al mes, el error es de 13 pb y se vería una ganancia neta de 37 pb unas 4 de cada 5 veces.

## Antes de correr

Un sondeo cuenta fondos, meses y saltos raros, sin rendimientos. Si obliga a corregir la lectura, se sube antes de la corrida.

**Hecho el 28 de diciembre, sin mirar rendimientos.** De 208 nombres, 74 tienen precio y valor. Tres correcciones: se quitan los fideicomisos de regalías (CRT y PRT), que no son fondos y cuyo «valor» es de otro producto; se quitan VGM y VTN, que son municipales con el nombre cortado; y el mínimo por mes baja de 60 a 40 fondos, porque en 2009 solo había 43 con historia suficiente. Con 40 fondos se compran 8.

## Adenda C7

Objeción: «Es buscar otra vez donde ya funcionó». Respuesta: sí, a propósito. Una causa real debe repetirse en activos parecidos, y si no se repite el resultado anterior pierde fuerza. La regla no se toca y la respuesta negativa también cambia algo.

Objeción: «Mezclar fondos de acciones y de bonos ensucia la comparación». Respuesta: cierto; por eso cada fondo se mide contra su propia historia y A6 compara solo entre parecidos.
