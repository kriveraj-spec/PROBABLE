# LAB-84 · las señales con fecha juntas en una cuenta simulada (protocolo, descriptivo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic): «sigue con el desarrollo… innovaciones, desarrollo, mucho más en todo». Las señales que pasaron (víspera de la Fed, subastas largas, rebalanceo de fin de mes SPY−TLT y en 4 pares) se probaron cada una sola. El libro paper «PROBABLE real» ya las suma, pero nunca se midió qué hace la suma: cuánto aporta cada una, cuándo se solapan o se contradicen y qué tamaño conviene.

**No es una prueba de hipótesis.** Las señales se adoptaron mirando 2022–24, así que ese tramo no es independiente y nada de aquí cambia el criterio pre-registrado para proponer dinero real (Probable_real.md). Sirve para decidir con números qué revisar en vivo. No toca órdenes ni el libro paper.

## Cuenta

- US$ 12.000; base en SPY (mitad si la media de 50 sesiones cae bajo la de 200, con cierres hasta ayer).
- Rebalanceo SPY−TLT y en QQQ/IWM/EFA−TLT y SPY−IEF (LAB-74/75): del cierre 6 sesiones antes del fin de mes al último día, contra quien haya ganado en el mes.
- Víspera de la Fed (LAB-44/62): índices de 14:00 de la víspera a 13:45 del anuncio, velas de 15 min.
- Subastas largas (LAB-50/62): TLT corto las 5 sesiones que terminan en la subasta.
- Cada evento se anota completo el día de salida; costos `lab39.costo`.

## Variantes de tamaño

1. Tamaños del libro paper: rebalanceo 25 %, cada par 12,5 %, Fed 50 %, subastas 12,5 % del capital por pata.
2. Igual riesgo: cada señal con el tamaño que iguala su desvío diario en 2016–21 al del rebalanceo SPY−TLT (tope 100 %). Se fija solo con 2016–21.

## Qué se informa

- Final, rendimiento anual, caída máxima, Sharpe y meses que le gana a SPY, en 2016–21 y 2022–24, sumando las señales una a una.
- Aporte de cada señal por año.
- Solapes en TLT: días en que la subasta vende TLT mientras el rebalanceo lo compra, y exposición neta máxima.
- Correlación diaria entre señales.
