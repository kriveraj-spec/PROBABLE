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
- **Cada operación** anota antes de entrar su porqué, su objetivo, su freno y cuánto puede durar.
- **El cerebro actual opina:** si una señal suya ganó su voto, entra por ella. Si se inclina en contra de un activo, las entradas del gráfico van a la mitad.
- **Aprende:** pone más en lo que viene ganando en ese mercado y menos en lo que pierde.
- **Cuida la plata:** no usa deuda, no entra si el objetivo no cubre 3 veces el costo, no entra con datos viejos, y si pierde 2 % en el día deja de abrir hasta el siguiente.
- **Control:** una moneda al aire hace lo mismo sin mandar órdenes. Si una razón no le gana a la moneda, no sabe nada.

_La prueba con 2022–2024 (LAB-TM1) está corriendo; aquí irá su resultado._

## Qué tiene que hacer Rivera (una sola vez)

1. Entrar a [Alpaca](https://app.alpaca.markets), tocar el número de la cuenta paper arriba a la izquierda y elegir **Open New Paper Account**.
2. Con la cuenta nueva elegida, generar sus claves (**API Keys → Generate**).
3. Guardarlas en [los secretos de GitHub](https://github.com/kriveraj-spec/PROBABLE/settings/secrets/actions) con estos nombres exactos: `ALPACA_MERCADOS_API_KEY` y `ALPACA_MERCADOS_SECRET_KEY`. Nunca en el chat.

Sin esas claves no manda ninguna orden. Si por error se guardan las de la cuenta de siempre, se da cuenta y no opera.

## Ver cómo va y apagarlo

- Marcador: `coordinacion/Mercados.md` en la rama `mercados`, al día en cada pasada.
- Apagar: crear el archivo `coordinacion/APAGAR_MERCADOS` en main. No abre ni cierra nada más; lo comprado se queda en la cuenta simulada.
- Lo que falta: conectar el modelo que dibuja el gráfico (PR 295) cuando esté en main.
