# LAB-MM12 · ¿rinden más los bonos que muchos fondos están obligados a vender? (protocolo)

Autor: Claude. Fecha: 2026-12-28. Cuando rebajan la nota de una empresa por debajo de «grado de inversión», muchos fondos y aseguradoras tienen que vender sus bonos por regla, no por precio. Esos bonos se llaman ángeles caídos. La idea es vieja y conocida: si la venta es obligada, el precio cae de más y luego se recupera. El fondo ANGL los compra desde abril de 2012, así que sus precios son de dinero real y no de un índice reconstruido. Pre-registro: este archivo, `herramientas/labmm12.py` y sus pruebas se suben a GitHub antes de calcular ningún rendimiento.

ANGL no puede compararse con HYG (el fondo grande de bonos de alto riesgo) sin más, porque sus bonos son de mejor calidad y más largos. Por eso se descuenta el riesgo.

- **Regla:** al cierre de cada mes se compra ANGL y se resta una mezcla de HYG e IEF (bonos del Tesoro de 7 a 10 años). Las cantidades salen de cómo se movió ANGL con los dos en las 52 semanas anteriores, sin usar el día de entrada. Se mantiene un mes.
- **Costo:** 5 pb por mes por reajustar y por la diferencia de comisiones. Es un supuesto.
- **Años:** de 2013, cuando hay 52 semanas de historia, a 2024. 2025 en adelante sigue sellado.
- **Una sola prueba. Pasa si:** p < 0,05 por permutación de signos por mes, con ganancia neta en total, hasta 2018 y desde 2019.
- **Datos completos:** todos los meses desde el primero, y 135 o más.

## Ataques, escritos antes de ver nada

Solo se corren si pasa. Aguanta si cumple los cinco.

| ataque | qué podría explicar el resultado | qué se pide |
|---|---|---|
| A1 costo doble | 5 pb son pocos | lo mismo que la principal |
| A2 sin la ola de 2020 | Todo vendría de Ford, Occidental y las demás rebajas de marzo a diciembre de 2020 | lo mismo |
| A3 contra JNK | HYG tendría algo particular | lo mismo |
| A4 cambiar HYG por ANGL | Descontar el riesgo exige vender en corto; una cuenta pequeña solo puede elegir uno u otro | lo mismo |
| A5 FALN en vez de ANGL | Suerte de un solo fondo. FALN sigue otro índice de los mismos bonos desde 2016 | ganancia mayor que cero, porque tiene pocos años |

## Lectura

- **Pasa y aguanta:** se propone un seguimiento mensual sin órdenes. No va al consejo hasta tener meses nuevos.
- **Pasa, pero no aguanta:** se anota el ataque que lo tumbó.
- **No:** se anota la lección. No se prueban otras mezclas, plazos ni fondos de ángeles caídos con estos años.

## Qué no puede probar

- **Potencia baja.** Son unos 140 meses. Con una dispersión supuesta de 80 pb al mes, el error es de 7 pb y se vería una ganancia neta de 19 pb unas 4 de cada 5 veces. Una ventaja real de 10 pb al mes se escaparía casi siempre, y «no» querría decir «no demostrado».
- **ANGL cambió de índice en 2020**, a uno parecido. No se corrige.
- **No mide el rebote de cada bono**, sino el de la canasta entera, que también guarda bonos caídos hace años.

## Antes de correr

Un sondeo cuenta fechas, huecos y saltos, sin rendimientos.

## Adenda C7

Objeción: «Es solo cobrar más riesgo de crédito». Respuesta: por eso se resta HYG según el movimiento conjunto, y no se mide contra cero.

Objeción: «La idea ya la conocen todos». Respuesta: sí, y por eso solo se usan años en que ANGL ya existía. Si dejó de pagar, saldrá aquí.
