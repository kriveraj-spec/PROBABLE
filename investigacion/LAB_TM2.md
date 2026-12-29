# LAB-TM2 · que el dinero no esté quieto (protocolo)

Autor: Claude. Fecha: 2026-12-29. Pedido de Rivera: «que no esté quieto el dinero nunca, si es que salió de algo o expiró algo, entonces que lo vuelva a meter, no sé si en ese mercado, o busca otra empresa». El primer día la cuenta de todos los mercados tenía puesto cerca del 30 % del dinero. Este archivo, el código y sus pruebas se suben a GitHub antes de la primera corrida.

- **Qué se decide:** adónde va el dinero que ninguna operación usa. Las entradas del gráfico son las de LAB-TM1, sin tocar nada.
- **Casos:** (1) la regla actual; (2) lo libre en SPY; (3) lo libre en los 10 fondos o empresas que más suben, un décimo cada uno, y a SPY lo que no encuentre lugar; (4) solo SPY con el 95 % del dinero, como referencia.
- **«Los que más suben»:** los que cumplen la lectura «tendencia» a plazo largo, ordenados por cuántos movimientos normales le sacan a su media de 260 velas. Se eligen una vez al día con velas cerradas el día anterior.
- **Movimientos:** solo con la bolsa abierta, cuando falta o sobra más de 1 % del capital. Un 5 % queda en efectivo para las coins de noche. Sin deuda.
- **Datos y costos:** los de LAB-TM1, 2022 a 2024. 2025–2026 sigue sellado. Sin reinvertir: la ganancia se mide sobre el dinero inicial.

**Se elige «los 10 que más suben»** solo si cada mes le gana a SPY con p < 0,05 (signos al azar por mes), en las dos mitades, y su peor caída no pasa de 1,25 veces la de SPY. **Si no, lo libre va a SPY.**

No se busca una señal nueva: LAB-TM1 ya dijo que el gráfico no acierta el momento. Poner el dinero libre en SPY sube con el mercado y también cae con él. El tamaño aprendido y las señales del cerebro no entran, porque no hay historia de ellos.

## Adenda C7

Objeción: «Elegir lo que más sube ya falló en LAB-TR1». Respuesta: cierto; por eso SPY gana el empate y hace falta p < 0,05 para lo otro.

Objeción: «En 2022–2024 SPY subió, así que llenarlo con SPY se verá bien». Respuesta: cierto. 2022 sí cayó y se muestra por año. No es una ventaja, es estar en el mercado, y así se le dice a Rivera.
