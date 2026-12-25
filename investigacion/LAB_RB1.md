# LAB-RB1 · El rebalanceo de todos los días, no solo el de fin de mes (protocolo)

Autor: Claude. Fecha: 25-dic-2026, escrito antes de ver datos. Rivera (25-dic): «sigue con las cosas en lo q estaban y sigue» y «solo donde esté segura pero igual pruebe y pruebe».

## La idea

La señal de fin de mes (LAB-74) usa una sola clase de rebalanceo: el que se hace por calendario. Muchos fondos rebalancean **cuando su cartera se desvía**, cualquier día. Si las acciones subieron y pesan más de 60 %, tienen que vender acciones y comprar bonos. Harvey, Mazzoleni y Melone (2025, NBER w33554) lo miden en futuros de 1997 a 2023: una desviación típica de esta señal «de umbral» mueve unos 16 pb las acciones al día siguiente, y dicen que antes de 1997 no hay efecto. Si se sostiene con costos, da días de operación nuevos, fuera del fin de mes.

Primero se pensó medir si LAB-74 acierta más cuando la diferencia del mes es grande. Se descartó sin correr: con 1994–2015 la potencia no alcanza.

## Señal, fijada ahora

- Carteras simuladas 60 % acciones / 40 % bono a 10 años, una por umbral δ = 0 %, 0,1 %, …, 2,5 % (26). El peso se mueve con los cierres. Al cierre, si la desviación supera δ, esa cartera vuelve a 60 % para el día siguiente.
- **U** = promedio de las 26 desviaciones al cierre, antes de rebalancear.
- **Posición** en acciones menos bonos = −U / 1,5 %, con tope ±1. Se toma al cierre y dura hasta el cierre siguiente.
- **Costo:** la mitad del de ida y vuelta de `lab39.costo` (las dos patas) por cada unidad que cambia la posición.

## Datos

- 10-sep-1997 a 2015: mercado total de Kenneth French y bono a la par a 10 años con la curva del Tesoro (los de LAB-E1).
- 2016–2024: SPY e IEF de Alpaca. 2025 en adelante sigue sellado.
- **Límite:** casi todo es el mismo periodo del artículo, así que esto es una réplica con costos y no una prueba nueva. Lo único posterior a su muestra es del 18-mar-2023 a 2024 y se informa aparte.

## Hipótesis

- **H1:** la ganancia neta diaria es positiva todos los días.
- **H2 (la que daría algo nuevo):** también lo es sin las 5 últimas sesiones de cada mes ni la primera, donde ya actúa LAB-74. En esos días la posición es cero y se paga el costo de salir y volver.

p de una cola con bootstrap por bloques de 10 sesiones (20.000). **Pasa** la que tenga ganancia neta positiva en 1997–2015 y en 2016–2024, y p < 0,05 con Holm (2 pruebas) en **cada** tramo.

## Descriptivo, no decide

- Un día de retraso en la señal: usar el cierre del día supone calcularla minutos antes. Si con retraso desaparece, solo sirve operando al cierre.
- 18-mar-2023 a 2024; sin 2008, 2009 ni 2020; con costos dobles.
- Acierto (la posición tiene el signo del día siguiente) según |U|: menos de 0,25 %, de 0,25 a 0,5 %, de 0,5 a 1 % y más de 1 %, contra el acierto de ir siempre a favor de las acciones esos mismos días.

## Qué pasa después

- **Pasa H2:** se propone como vigilancia sin órdenes, con hora de cálculo a las 15:45. No entra al consejo ni a ningún libro sin el sí de Rivera.
- **No pasa:** queda en la memoria de errores y no se retocan umbrales.

## Adenda C7

```propuesta
{"id": "LAB-RB1", "mecanismo": "Los fondos con pesos fijos venden lo que subió y compran lo que bajó cuando su cartera se desvía del objetivo; ese flujo previsible empuja el precio al día siguiente", "referencia": "Harvey, Mazzoleni y Melone 2025 (The Unintended Consequences of Rebalancing, NBER w33554)", "informacion": "desviación diaria de carteras 60/40 simuladas con 26 umbrales", "frecuencia": "diaria", "variantes": 2, "n_esperado": 4600, "sigma": 0.0055, "efecto_esperado": 0.0003}
```

El efecto esperado (3 pb al día) es menor que los cerca de 4 pb que rinde la estrategia del artículo (10,2 % al año), por costos y porque el efecto pudo encogerse al publicarse.
