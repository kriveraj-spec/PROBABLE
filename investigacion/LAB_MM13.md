# LAB-MM13 · ¿rebotan en enero los demás fondos cerrados? (protocolo)

Autor: Claude. Fecha: 2026-12-29. En diciembre mucha gente vende lo que perdió para pagar menos impuestos, y en enero esa presión se acaba. LAB-MM9 lo vio en los fondos cerrados de bonos municipales. Si la causa es esa, debe verse también en los fondos cerrados de acciones, bonos de empresas y otros, que también están en manos de personas. Pre-registro: este archivo, `herramientas/labmm13.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

**La vara es mejor que la de LAB-MM9.** Estos fondos publican cada día cuánto vale lo que tienen dentro. Se mide cuánto sube el precio respecto de ese valor, así que lo que hagan las acciones o los bonos no cuenta. Los repartos se suman a los dos números, así que tampoco cuentan.

- **Fondos:** los no municipales de LAB-MM11, con precio y valor en Yahoo. Sale del enero el que tuvo un salto de más de 25 % en un día entre precio y valor en las 250 sesiones anteriores.
- **Operación simulada:** comprar todos por partes iguales al cierre de la penúltima sesión de diciembre.
- **Salidas, las mismas de LAB-MM9:** P1 al cierre de la 4.ª sesión de enero y P2 al cierre de la última.
- **Costo:** 30 pb por enero. Es un supuesto.
- **Años:** 17 eneros, de 2008 a 2024. 2025 en adelante sigue sellado.
- **Pasa cada una si** (las reglas de LAB-MM9): p < 0,05 con Holm sobre las dos, ganancia neta en total, en 2008–2015, en 2016–2024 y en 2020–2024, y más que el promedio de la misma ventana en los otros once meses.
- **Datos completos:** los 17 eneros, con 30 fondos o más cada uno.

## Ataques, escritos antes de ver nada

Solo se corren en la salida que pase.

| ataque | qué podría explicar el resultado | qué se pide |
|---|---|---|
| A1 costo doble | 30 pb son pocos | ganar, p < 0,05 |
| A2 entrar una sesión después | El último precio del año es raro | ganar |
| A3 sin el mejor enero | Todo vendría de un año, por ejemplo 2009 | ganar, p < 0,05 |
| A4 en dinero | Acercarse al valor no es lo que cobra una cuenta. Se usa el rendimiento real del grupo menos la mezcla de SPY, HYG e IEF que se movió como él en las 250 sesiones anteriores | ganar, p < 0,05 |

## Lectura

- **Pasa y aguanta** (una salida con los cuatro ataques): si queda tiempo, se anota la lista de enero de 2027 antes del cierre del 30 de diciembre, sin órdenes. No cuenta como señal aparte de LAB-MM3 y LAB-MM9, porque la causa es la misma.
- **Pasa, pero no aguanta:** se anota el ataque que lo tumbó.
- **No:** se anota la lección. No se prueban otras salidas ni subgrupos con estos años.

## Qué no puede probar

- **Son los mismos eneros de LAB-MM3 y LAB-MM9**, aunque con otros fondos. Tampoco es del todo ciego: en LAB-MM11, quitar enero y las crisis bajó la ganancia de comprar los más baratos de +19,6 a +13,4 pb por mes. Esa prueba comparaba fondos entre sí, y aquí se mide el grupo entero.
- **Faltan los fondos que desaparecieron.**
- **Potencia:** con 17 eneros y una dispersión supuesta de 180 pb, el error es de 44 pb y se vería una ganancia neta de 122 pb unas 4 de cada 5 veces.

## Corrección después de la primera corrida (29-dic-2026)

La primera corrida se subió con un error que encontró la revisión de Codex. Decía que un reparto baja precio y valor a la vez y «no cuenta», pero eso solo es cierto si el fondo cuesta lo mismo que vale. Con precio 9 y valor 10, repartir 1 deja 8 y 9, y la relación baja 123 pb sin que nadie pierda. Ahora se suman los repartos a los dos lados. Es lo que el protocolo prometía medir; fondos, salidas, costos y exigencias no cambian.

Se corrige **con el resultado ya visto**, así que la primera tabla queda escrita: P1 +78 pb (p 0,004) y P2 +125 (p 0,016), y con costo doble +48 (p 0,078) y +95 (p 0,056). Vale la segunda. A4 no usaba esa relación y no debe cambiar. **Si la corrección hace pasar un ataque que antes falló, no se cuenta como aguante:** un cambio hecho después de mirar no puede mejorar el veredicto.

## Lo que se dejó de lado hoy

Se iba a probar si rebotan las acciones que sacan del S&P 500. Alpaca solo tiene desde 2016 los precios de las que ya no cotizan. Suponiendo unas 90 salidas que no fueron compras de la empresa y una dispersión de 25 % en tres meses, solo se vería una ganancia de más de 7 %. Es demasiado pedir, y no se corre.

## Adenda C7

Objeción: «Buscar enero en un activo más es repetir hasta acertar». Respuesta: es una sola familia, con las salidas y las exigencias ya fijadas en LAB-MM9, y si falla también cuenta contra la causa.

Objeción: «El valor del fondo puede llegar tarde y fingir un acercamiento». Respuesta: el atraso es de un día y afecta igual a la entrada y a la salida; A4 no usa ese valor.
