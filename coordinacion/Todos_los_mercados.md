# PROBABLE en todos los mercados

Pedido de Rivera (28 de diciembre de 2026): que PROBABLE esté en todos los mercados de Alpaca, también coins y memecoins; que entre seguido, con varias operaciones a la vez en cada uno y con el cerebro que tiene ahora. **Todo es dinero simulado**, en una cuenta paper aparte. La cuenta de siempre no cambia, así se comparan.

## Qué hace

Cada media hora, las 24 horas, mira todos los activos. La bolsa solo se opera cuando está abierta; las coins, siempre.

| mercado | parte del dinero |
|---|---:|
| Fondos de EE. UU. | 25 % |
| Empresas | 15 % |
| Otros países | 15 % |
| Coins | 15 % |
| Materias primas y mineras | 12 % |
| Bonos | 8 % |
| Monedas | 5 % |
| Memecoins | 5 % |

- **Siempre adentro:** el 35 % del dinero se queda comprado, repartido en todos los mercados.
- **Metiéndole:** el resto entra y sale según el gráfico, con hasta 24 operaciones a la vez por activo.
- **Nada quieto:** el dinero que ninguna operación usa se pone en SPY en la misma pasada y se vende cuando otra entrada lo pide. Solo con la bolsa abierta. Queda un 5 % en efectivo para entrar a coins de noche ([LAB-TM2](../investigacion/LAB_TM2_resultados.md)).
- **Cada operación** anota antes de entrar su porqué, su objetivo, su freno y cuánto puede durar.
- **El cerebro actual opina:** si una señal suya ganó su voto, entra por ella. Si se inclina en contra de un activo, las entradas del gráfico van a la mitad.
- **Coins y memecoins:** cada entrada por gráfico es de US$ 12, elegido por Rivera el 29-dic-2026. Entrar y salir cuesta 0,5 % solo en comisión. La parte siempre comprada no cambia, y lo que se libera va a SPY con la bolsa abierta.
- **Aprende:** pone más en lo que viene ganando en ese mercado y menos en lo que pierde. Lo que pierde mucho sigue practicando con el monto mínimo.
- **Cuida la plata:** no usa deuda, no entra si el objetivo no cubre 3 veces el costo, no entra con datos viejos, y si pierde 2 % en el día deja de abrir hasta el siguiente.
- **Control:** una moneda al aire hace lo mismo sin mandar órdenes. Si una razón no le gana a la moneda, no sabe nada.

## Qué esperar

La misma regla, probada con 2022–2024 en 63 activos, **no ganó** ([LAB-TM1](../investigacion/LAB_TM1_resultados.md)). De cada US$100 puestos en una operación:

| mercado | resultado medio tras costos |
|---|---:|
| Empresas | +US$0,27 |
| Fondos de EE. UU. | +US$0,04 |
| Materias primas y mineras | +US$0,03 |
| Otros países | +US$0,02 |
| Bonos | −US$0,03 |
| Monedas | −US$0,05 |
| Memecoins | −US$0,67 |
| Coins | −US$0,75 |

- En coins se pierde casi lo mismo entrando al azar: es el costo. Alpaca cobra 0,25 % al comprar y 0,25 % al vender, más la diferencia entre los dos precios.
- En conjunto quedó un poco por debajo de entrar al azar en los mismos activos (p 0,77), así que el gráfico solo no acertó el momento.
- Con el dinero libre en SPY, la cuenta entera habría dejado −21,6 % en 2022–2024; solo SPY, +27,5 %. Las entradas del gráfico en coins se comieron 48,5 % del dinero inicial, casi todo costo ([LAB-TM2](../investigacion/LAB_TM2_resultados.md)).
- No se pudo probar lo que opina el cerebro ni el tamaño que aprende de sus operaciones. Eso se ve en vivo.
- Con estas reglas no se propone dinero real. La cuenta sirve para practicar y aprender.

## La competencia con la cuenta de siempre

- Cada cuenta decide por su lado, aunque coincidan en mercados. El marcador las muestra juntas, contadas desde la misma hora y contra SPY.
- La cuenta de siempre también tiene todo el dinero puesto: lo que sus libros no usan va a VOO, un fondo que sigue el mismo índice que SPY, en un libro aparte (`herramientas/paper_relleno.py`). Sus demás reglas no cambian.
- Con casi todo el dinero puesto, si el mercado cae, las dos caen con él.

## Qué tiene que hacer Rivera (una sola vez)

1. Entrar a [Alpaca](https://app.alpaca.markets), tocar el número de la cuenta paper arriba a la izquierda y elegir **Open New Paper Account**.
2. Con la cuenta nueva elegida, generar sus claves (**API Keys → Generate**).
3. Guardarlas en [los secretos de GitHub](https://github.com/kriveraj-spec/PROBABLE/settings/secrets/actions) con estos nombres exactos: `ALPACA_MERCADOS_API_KEY` y `ALPACA_MERCADOS_SECRET_KEY`. Nunca en el chat.

Sin esas claves no manda ninguna orden. Si por error se guardan las de la cuenta de siempre, se da cuenta y no opera.

## Ver cómo va y apagarlo

- Marcador: `coordinacion/Mercados.md` en la rama `mercados`, al día en cada pasada.
- Apagar: crear el archivo `coordinacion/APAGAR_MERCADOS` en main. No abre ni cierra nada más; lo comprado se queda en la cuenta simulada.
- Si algo se ve raro: el laboratorio tiene la opción `revisar_mercados`, que solo lee. Dice qué contestó Alpaca a cada orden, a qué precio se llenó y si lo que hizo en vivo es lo que manda la regla.
- Lo que falta: conectar el modelo que dibuja el gráfico (PR 295) cuando esté en main.
