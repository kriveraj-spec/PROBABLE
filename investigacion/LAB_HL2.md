# LAB-HL2 · ¿siguen ganando las cuentas públicas que venían ganando? (protocolo)

Autor: Claude. Fecha: 2026-12-29. Pre-registro: este archivo y `herramientas/labhl2.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labhl2`).

Rivera preguntó por la plataforma donde se ven los movimientos de los traders conocidos y pidió integrar lo mejor de esos datos. Kolscan y parecidos no tienen historia gratis y muestran a los que ya ganaron. Hyperliquid, un mercado cripto público, sí la da.

## Cobertura, vista antes de escribir esto (sin mirar ganancias)

- 48.759 cuentas en la tabla pública. De 100 al azar, 32 dejan ver operaciones de antes de 2025. La tabla es la de hoy: no sirve para saber quién perdió y desapareció.
- 9.482 **bóvedas**: cuentas públicas a las que cualquiera puede sumarse. La lista **incluye las cerradas**: de 5.856 nacidas antes de 2025, 4.532 ya cerraron. Cada una trae su curva desde que nació, con un punto cada 14 días.

Por eso se prueba con bóvedas: es copiar a un trader público, sin retraso, pagando la comisión del dueño, y con los perdedores dentro.

## Reglas

En cada fecha, cada 28 días desde el 1 de diciembre de 2023, entran las bóvedas con al menos US$10.000 y tres puntos en las 12 semanas anteriores.

- **H1:** la décima parte que más ganó en esas 12 semanas.
- **H2:** la décima parte más pareja (promedio entre variación de sus tramos).

Se entra en el primer punto **posterior** a la fecha (hasta 14 días de espera), se queda cuatro a cinco semanas y se paga el 10 % de la ganancia. Una bóveda que cierra se queda con lo que tenía, no se borra. El rendimiento de cada tramo es lo ganado entre lo que había más lo que entró. Todo termina antes de 2025; 2025–2026 sigue sellado.

**Corrección tras la primera corrida (29-dic, la vio Codex en el PR 342):** una bóveda que cerraba entre la fecha y el primer punto posterior quedaba dentro con 0 %, como si se hubiera podido entrar. Ahora también se piden los US$10.000 en el punto de entrada, algo que se ve en ese momento. La primera corrida dio p 0,44 y 0,49; se repite con las mismas bóvedas y reglas.

## Prueba

- **Exceso** = elegidas − promedio de todas las demás de esa fecha.
- Cada fecha es una observación, porque las bóvedas se mueven juntas con el mercado. p con signos al azar, exacto, unilateral; Holm al 5 % sobre las dos. Además hace falta exceso positivo en las dos mitades y neto positivo.
- Se piden 3.500 bóvedas al azar de las creadas hasta octubre de 2024, por el límite de pedidos.

## Límites conocidos

- Son unas once o doce fechas de un solo año, alcista: solo se vería una ventaja grande y constante.
- La curva cada 14 días esconde caídas intermedias. Una bóveda casi vacía al cerrar puede dar tramos raros; por eso el mínimo de US$10.000 y el corte de cada tramo entre −100 % y +300 %.
- Son traders de futuros cripto, no de memecoins de Solana, ni los famosos de Kolscan.

## Adopción

Pasar da vigilancia **sin órdenes**. Si no pasa: memoria de errores; el seguidor diario puede mostrar cuentas públicas como información, sin voto.

## Adenda C7

Objeción: «LAB-T4 ya mostró que copiar a famosos no sirve». Respuesta: aquello era acciones, con semanas de retraso y una lista escrita sabiendo quién triunfó; aquí no hay retraso y están los que perdieron.
