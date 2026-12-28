# LAB-TM1 · muchas operaciones a la vez en todos los mercados (protocolo)

Autor: Claude. Fecha: 2026-12-28. Pedido de Rivera: «quiero que esté en todo lado, en todos los mercados o memecoins o coins», «que siga metiéndole», «no te quedes por una operación en cada vaina». Las reglas ya están escritas en `probable/mercados.py`. Esta prueba dice qué esperar de ellas; no elige parámetros. Pre-registro: este archivo, el código y sus pruebas se suben a GitHub antes de la primera corrida.

- **Mercados:** 44 fondos y empresas de bolsa (EE. UU., empresas, países, materias primas, bonos y monedas) y todas las coins y memecoins que Alpaca deja operar hoy contra dólares.
- **Lecturas:** tendencia, ruptura, rebote y retroceso, con velas de 30 minutos, a plazo corto (13 velas) y largo (65). Hasta 3 operaciones abiertas por lectura y plazo: 24 por activo.
- **Salidas:** objetivo a 1,5 movimientos normales del plazo, freno a 1, vencimiento a 2 plazos, o cuando la lectura se rompe. Solo se entra si el objetivo cubre 3 veces el costo de entrar y salir.
- **Precio:** se decide con la vela cerrada. En cripto se compra a la apertura de la siguiente. En bolsa, al cierre de la siguiente, porque el dato gratis llega 15 minutos tarde.
- **Costo:** la mitad de la diferencia entre compra y venta, medida por activo antes de mirar ganancias, más 0,25 % por lado de comisión en cripto y 0,5 pb en bolsa.
- **Datos:** Alpaca, entradas de 2022 a 2024. Las velas de 2021 solo sirven para arrancar. 2025–2026 sigue sellado.
- **Comparación:** cada operación contra 20 copias con el mismo activo, la misma duración y el mismo costo, entradas en otra fecha al azar del mismo tramo. Así no se premia que el mercado haya subido.

**Pasa si:** la ganancia media por operación es positiva tras costos, supera a las copias con p < 0,05 (signos al azar por mes) y las dos mitades (hasta junio de 2023 y después) superan a las copias. Cada mes se promedia por mercado y se pesa con la parte del dinero de cada uno. Hacen falta al menos 30 meses y los ocho mercados.

**No entra en la prueba:** lo que opina el cerebro de cada activo, sus señales con fecha y el tamaño que aprende de sus operaciones. No hay historia de lo que habría opinado. Eso se mide en vivo.

## Qué cambia

- **Pase o no pase**, la cuenta aparte de Rivera puede correr en paper: la pidió para practicar y aprender. El resultado va escrito en su guía, para que nadie espere más de lo que la historia mostró.
- **Si no pasa,** no se propone dinero real con estas reglas ni se buscan otros cortes con estos años.
- **Si pasa,** antes de creerlo hace falta un ataque con costo doble y sin la mejor coin.

## Adenda C7

Objeción: «Tendencia, ruptura y rebote ya fallaron en LAB-CM1, LAB-66 y LAB-MM1». Respuesta: cierto, y lo más probable es que vuelva a no pasar. Lo nuevo es verlas juntas, en ocho mercados y con el costo medido de cada activo.

Objeción: «Las coins de hoy son las que sobrevivieron». Respuesta: cierto. Las copias usan las mismas coins, así que la comparación se salva; la ganancia media queda inflada.

Objeción: «Las operaciones se pisan entre sí». Respuesta: por eso la p se calcula por meses y no por operación.
