# LAB-MC3 · el rebote de las coins que cayeron mucho en el día (protocolo)

Autor: Claude. Fecha: 2026-12-29. Escrito y subido antes de bajar los datos.

## De dónde sale

En LAB-MC2, de unas 70 lecturas en 25 coins, una llamó la atención: comprar la coin que está muy por debajo de su precio medio del día y ya giró hacia arriba. A las dos horas subió 157 pb (2021–2022) y 111 (2023–2024) aparte de BTC, antes de unos 85 de costo, en 384 casos. Está escogida entre decenas, así que esos números no prueban nada. Aquí se prueba donde nadie la miró.

## La regla, sin cambios

- **Señal:** «rebote desde 2.0 del VWAP», al alza, tal como está en `probable/miles.py`. Solo la primera vez del día en cada coin.
- **Compra** en la apertura de la vela de 5 minutos siguiente y **vende** dos horas después.
- **Costo:** 85 pb entrar y salir, la mediana medida en Alpaca para 25 coins.

## Dónde

| tramo | fechas | coins |
|---|---|---|
| años no vistos | 2018–2020 | todas |
| coins no vistas | 2021–2024 | todas menos las 25 de LAB-MC2 |

Entran todos los pares contra USDT que Binance tuvo alguna vez, **también los retirados**, sin monedas estables ni apalancadas. Una coin cuenta en un mes solo si el mes anterior negoció US$ 60 millones o más.

## La prueba

Cada sesión con señal vale lo mismo, tenga una coin o veinte, porque cuando el mercado cae, caen todas juntas. En cada tramo:

- **H1:** gana dinero tras costos.
- **H2:** gana aparte de lo que se movió BTC, tras costos.
- **H3:** supera a comprar la misma coin a la misma hora en las 20 sesiones vecinas.

Bootstrap por bloques de 5 sesiones, unilateral, 20.000 sorteos. **Pasa solo si cumple las tres al 5 % en los dos tramos.** Se anota la p mayor. Lo demás es descriptivo. Si no pasa, no se prueban otros umbrales, plazos ni horas. 2025 en adelante sigue sellado.

## Lo que ya se sabe que está torcido

- El segundo tramo comparte fechas con los datos que dieron la pista, y las coins se mueven juntas. El que decide de verdad es el primero.
- En 2018–2020 comprar y vender coins chicas costaba más que hoy, sobre todo en plena caída. El resultado saldrá mejor de lo que habría sido.
- Muchas de estas coins no están en Alpaca. Si pasa, solo se vigila en simulación con las que sí están.

La primera corrida se cayó a la mitad porque un archivo de Binance repite velas. Solo mostró cuántos casos había. Se quitan las repetidas y se corre de nuevo con las mismas reglas.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: puede ser. Con 300 sesiones con señal y movimientos de unos 400 pb se vería una ventaja de 57 pb o más; la esperada es de unos 40. «No pasa» querrá decir «no se demostró». Se corre porque son los únicos años limpios y no cuesta dinero.

```propuesta
{"id": "LAB-MC3", "mecanismo": "En una caída brusca se liquidan a la fuerza posiciones con préstamo y quien vende no mira el precio; cuando esas ventas se acaban, el precio debería recuperar una parte en horas", "referencia": "Nagel 2012 (Evaporating Liquidity, Review of Financial Studies); Brunnermeier y Pedersen 2009 (Market Liquidity and Funding Liquidity)", "informacion": "rebote intradía a dos horas de coins muy por debajo de su VWAP del día, con todas las coins de Binance también las retiradas, 2018–2020, y coins fuera de LAB-MC2, 2021–2024", "frecuencia": "intradía", "variantes": 1, "n_esperado": 300, "sigma": 0.04, "efecto_esperado": 0.004}
```
