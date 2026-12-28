# LAB-MM9 · ¿rebotan en enero los fondos cerrados de bonos municipales? (protocolo)

Autor: Claude. Fecha: 2026-12-28. En Estados Unidos, quien vende con pérdida en diciembre paga menos impuestos. Esa venta empuja los precios hacia abajo y en enero se recuperan. Es la causa que LAB-MM3 supuso para el rebote de enero en acciones. Aquí se prueba en otro activo con la misma causa.

Un fondo cerrado es una canasta que cotiza como una acción y tiene un número fijo de participaciones, así que su precio puede quedar por debajo de lo que valen sus bonos. Los de bonos municipales los tienen sobre todo personas, que sí pagan esos impuestos. Starks, Yong y Zheng (*Journal of Finance*, 2006) hallaron el rebote en 1990–2000. Carrion y Zhang (*Journal of Financial Research*, 2024) lo repiten con 2001–2019: en enero estos fondos ganan alrededor de 2 % más que los bonos. En los ETF de los mismos bonos no lo encuentran. Pre-registro: este archivo, `herramientas/labmm9.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

- **Fondos:** los de nombre municipal o libre de impuestos que cotizan en NYSE o AMEX en el archivo de FINRA del 15 de junio de 2021. Todos pesan igual.
- **Referencia:** MUB, el ETF de todo el mercado de bonos municipales. Se compra el grupo y se le resta lo que hizo MUB.
- **Entrada:** cierre de la penúltima sesión de diciembre.
- **Años:** 17 eneros, de 2008 a 2024. MUB existe desde septiembre de 2007. El de 2025 queda sellado.
- **Costo:** 30 pb por enero, ida y vuelta. Es un supuesto: valen unos US$ 10 y suelen tener 1 o 2 centavos entre compra y venta.
- **Precios:** cierre ajustado por dividendos de Yahoo. El fondo que ya no está en Yahoo se busca en Alpaca, que empieza en 2016.

| prueba | salida |
|---|---|
| P1 | cierre de la 4.ª sesión de enero, la ventana que pasó en LAB-MM3 |
| P2 | cierre de la última sesión de enero, la de los artículos |

**Pasa cada una si** se cumple todo:

1. p por permutación de signos por año, con Holm al 5 % sobre las dos.
2. Ganancia neta en 2008–2024, en cada mitad (2008–2015 y 2016–2024) y en 2020–2024, que son posteriores a los dos artículos.
3. Enero gana más que el promedio de los otros once meses con la misma ventana. Si no, sería algo del grupo y no de enero.

**Datos completos:** los 17 eneros, con 30 fondos o más cada uno. El que deja de cotizar con la posición abierta vale su último precio.

## Qué no puede probar

- **No es una prueba nueva del todo:** 2008–2019 son años que el segundo artículo ya miró. Solo 2020–2024 son nuevos, y son cinco eneros. Por eso solo se pide que ganen.
- **Faltan fondos que desaparecieron antes de junio de 2021.** Casi siempre se fusionan con otro parecido. El punto 3 compara contra los mismos fondos, así que ese sesgo está en los dos lados.
- **Potencia:** con un efecto de 170 pb netos y una dispersión supuesta de 250 pb entre años, P2 lo vería cerca de 3 de cada 4 veces. P1 no tiene tamaño publicado.

## Antes de correr

Un sondeo cuenta fondos, fechas y precios que faltan, sin rendimientos. Si obliga a corregir la lista, se sube antes de la corrida.

## Qué cambia

- **Pasa alguna:** se anota el grupo antes del cierre del 30 de diciembre de 2026 y se sigue en enero de 2027 sin órdenes. Aparte, un ataque (LAB-MM9B) con costo doble y entrada un día después. No entra al consejo por ahora.
- **No pasa:** se anota la lección. No se prueban otras ventanas ni otros grupos con estos años.

## Adenda C7

Objeción: «Es el mismo rebote de enero que ya pasó». Respuesta: es la misma causa en otro activo. Si pasa, apoya la causa; no cuenta como una segunda señal independiente para sumar apuestas.

Objeción: «Los precios de cierre de fondos poco negociados pueden no ser operables». Respuesta: cierto. Por eso el costo es de 30 pb y el ataque lo dobla.
