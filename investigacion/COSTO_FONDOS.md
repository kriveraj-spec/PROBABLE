# ¿Cuánto cuesta de verdad comprar y vender los fondos cerrados? (protocolo)

Autor: Claude. Fecha: 2026-12-30. LAB-MM9 a LAB-MM13 cobran 15 pb por cada compra o venta. Es un supuesto, y en LAB-MM11 y LAB-MM13 el costo decidió: no aguantaron el doble. Aquí se mide. **No es una prueba de ganar dinero y no calcula rendimientos.** Este archivo y el programa se suben antes de medir.

- **Qué se mide:** la mitad de la distancia entre la mejor compra y la mejor venta, en pb del precio medio. Es lo que paga por lado quien compra al precio de venta. Por fondo y fecha se toma la mediana de 15:50 a 15:52 de Nueva York.
- **Fondos:** los municipales de LAB-MM10, el 20 % más barato que esa regla habría comprado, y los no municipales de LAB-MM11.
- **Fechas:** la primera sesión de febrero, mayo, agosto y noviembre desde 2016, que es cuando opera la regla mensual, y la penúltima de cada diciembre, que es cuando entra la de enero. Se evitan julio y enero por las sesiones cortas y para no repetir.
- **Datos:** cotizaciones históricas de Alpaca (SIP). Se quitan las cruzadas (compra por encima de venta) y las de más de 10 % de distancia.
- **2025–2026:** solo se mira la distancia entre compra y venta, no precios ni rendimientos. El sello sigue.

## Qué cambia, decidido antes de medir

La cifra que manda es la **media** de 2016–2024, porque la regla compra todos los fondos por igual.

- **Los veredictos ya dados no se tocan.** No se vuelve a juzgar LAB-MM10, MM11 ni MM13 con el costo nuevo sobre los mismos años.
- **Si la media de los más baratos pasa de 15:** el informe del seguimiento mensual (`fondos_baratos`) mostrará también el resultado con el costo medido, y con ese se decide a los 12 meses.
- **Si es 15 o menos:** el supuesto era prudente y el seguimiento sigue igual.
- **Las pruebas nuevas** con estos fondos usan la media medida, redondeada hacia arriba, y su doble como ataque.

## Corrección después de la primera medición (30-dic-2026)

La revisión de Codex encontró dos fallas del programa frente a este protocolo: faltaban diciembre de 2024 y de 2025, y se quitaban las cotizaciones con compra y venta iguales, que valen cero. Se corrige y se mide otra vez. La primera dio 10,3 pb en los municipales, 11,6 en los más baratos y 11,6 en los demás (2016–2024). Vale la segunda.

## Qué no mide

- **La subasta del cierre**, donde se puede pagar menos o más que esa distancia.
- **El tamaño.** Una cuenta pequeña suele caber en la primera cotización; una grande, no.
- **2009–2015**, porque Alpaca empieza en 2016. Entonces pudo costar más.
