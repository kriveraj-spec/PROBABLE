# LAB-MM4 · ¿el rebote de enero se repite en otros países? (protocolo)

Autor: Claude. Fecha: 2026-12-26. El rebote de enero pasó en Estados Unidos (LAB-MM3 y LAB-MM3B), pero esos 31 eneros ya se miraron. Otros países dan una prueba más independiente. Si la causa es vender perdedoras para pagar menos impuestos, el rebote debe seguir al año de impuestos de cada país. Pre-registro: este archivo, `herramientas/labmm4.py` y sus pruebas se suben a GitHub antes de la primera corrida.

| prueba | por qué ahí |
|---|---|
| P1 Europa, enero | En casi toda Europa el año de impuestos termina en diciembre. En el Reino Unido termina el 5 de abril, lo que debería debilitarlo |
| P2 Japón, enero | Las personas pagan por año calendario |
| P3 Asia-Pacífico sin Japón, julio | Australia pesa mucho en esa región y su año de impuestos termina el 30 de junio |

- **Regla, igual a la de LAB-MM3B con empresas grandes:** comprar las grandes con peor año, vender el mercado de la región en la proporción en que se movieron juntas en 250 sesiones, desde la última sesión del mes anterior hasta la cuarta del mes, con 40 pb de costo.
- **Datos:** carteras diarias de Kenneth French por región, en dólares, 1990–2024. El archivo diario parte en dos tamaños y tres grupos de rendimiento: aquí «perdedoras» es el 30 % peor, no el 20 %. 2025–2026 sigue sellado.
- **Días sin bolsa:** se quitan el 1 de enero y, en Japón, del 31 de diciembre al 3 de enero.
- **Pasa cada una si:** p por permutación de signos con Holm al 5 % sobre las tres, ganancia neta y las dos mitades positivas (1992–2008 y 2009–2024).
- **Lectura del conjunto:** «se repite» si las tres son positivas y al menos una pasa; «no de forma clara» si dos o tres son positivas sin cumplir lo anterior; «no se repite» en otro caso.
- **Controles, no deciden:** Europa y Japón en julio, y Asia-Pacífico en enero. Si la causa son los impuestos, deberían dar cerca de cero.

## Qué tamaño se puede ver

Con 33 años y una dispersión supuesta de 300 pb, el error es de unos 52 pb: se ven efectos de unos 150 pb 4 de cada 5 veces. Un resultado chico y positivo no quedará claro.

## Qué cambia

- **Se repite:** más confianza en la causa. Se propone seguir también Australia en julio de 2027, sin órdenes.
- **No se repite:** se anota como duda junto al seguimiento de enero de 2027, que sigue igual. La lista ya anotada no se toca.
- No se prueban variantes con estos años.

## Adenda C7

Objeción: «Los eneros de Europa y Japón son los mismos eneros de Estados Unidos». Respuesta: cierto, no son del todo independientes. P3 usa otro mes y es la prueba más limpia.

Objeción: «Hong Kong y Singapur no cobran impuesto por ganancias». Respuesta: cierto, y diluyen P3. Si aun así sale, pesa más.

Objeción: «Los precios están en dólares». Respuesta: las dos patas están en las mismas monedas y se compensan casi todo; en Europa y Asia queda algo de ruido porque mezclan varias.

Objeción: «El rebote en Australia ya está publicado (Brown y otros, 1983)». Respuesta: sus datos son anteriores a 1990. Estos años son posteriores.

## Adición (26-dic-2026, después de ver los resultados)

Ninguna prueba pasó. Queda una duda que abrió mi propio diseño: fuera de Estados Unidos «perdedoras» es el 30 % peor y en LAB-MM3B era el 20 %. Se añade un control descriptivo con la cesta del 30 % en Estados Unidos. Si allí el rebote sigue siendo grande, la diferencia no viene de la cesta. No cambia ningún veredicto.

**Resultado del control:** +75 pb (error 39). La cesta amplia achica el efecto en Estados Unidos, pero no lo borra.

## Corrección (26-dic-2026, revisión de Codex)

El código trataba un rendimiento que falta como un día sin bolsa y corría la ventana al día siguiente. Ahora el hueco se conserva y la ventana que lo usa queda como «faltan datos». El informe cuenta los huecos. Las reglas no cambian; se repite la corrida para comprobar las cifras.

**Resultado:** no falta ningún rendimiento en las cuatro regiones y todas las cifras quedan iguales.
