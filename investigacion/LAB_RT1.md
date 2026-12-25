# LAB-RT1 · El retador: la mente intenta romper sus propias señales

Pre-registro del 25-dic-2026, subido antes de calcular. Rivera (24-dic): «pruébalo, rétalo, innova». Código:
`probable/retador.py` y `herramientas/labrt1.py`, opción `labrt1` del flujo Laboratorio.

**A quién ataca:** a las señales que hoy votan en el consejo y se pueden medir con cierres diarios (rebalanceo de fin de
mes, rebalanceo en pares y empleo) y a las ideas propias que confirmó la memoria larga (LAB-ML1). La víspera de la Fed
entra a las 14:00 y sale a las 13:45: con cierres diarios no se puede juzgar y queda fuera, sin veredicto.

**Datos:** 1994–2015 con los sustitutos de LAB-ML1; 2016–2024 con los ETF y acciones reales. 2025+ sellado. EFA no tiene
sustituto: antes de 2016 los pares son QQQ, IWM y SPY. El filtro de tendencia y el lado del rebalanceo se deciden con el
cierre de la sesión **anterior** a la entrada, como en vivo. Costos de las dos patas incluidos siempre.

## Los siete ataques (fijos)

1. **Años viejos:** en 1994–2015 gana neto y su media supera a la misma regla en días cualquiera (p < 0,05; 20.000 sorteos).
2. **Costos dobles:** sigue ganando en 1994–2015 y en 2016–2024.
3. **Sin su suerte:** sin su mejor 5 % de casos, todavía gana (1994–2024).
4. **Fecha corrida:** en su fecha gana más que la misma regla corrida 8 sesiones antes y 8 después.
5. **Todas las épocas:** gana en al menos 5 de 6 épocas (94–98, 99–03, 04–08, 09–13, 14–18, 19–24).
6. **Sin las crisis:** sin 2008, 2009 ni 2020, todavía gana.
7. **Sin muletas:** la que cambia de lado gana en los dos lados; la que usa filtro gana también sin el filtro.

Resistencia = ataques que aguanta de 7.

## Qué cambia (solo puede quitar peso)

- Una señal del consejo que falle el ataque 1 recibe una duda nueva escrita en su pieza. Con la regla del consejo ya
  fijada, cada duda le quita la mitad del peso. Las dos piezas del rebalanceo se juzgan por separado.
- Una idea propia con resistencia menor que 4 se retira del libro ficticio de la mente.
- Pasar los ataques **no** sube el peso de nada.
- El resultado queda en `calibraciones/labrt1.json`; la mente lo cuenta cuando le preguntan.

Debilidades: LAB-E1 ya había mirado el empleo en 1994–2015, así que ahí el ataque 1 no es nuevo. Los siete ataques no son
independientes entre sí. El bono viejo es a 10 años y TLT es de 20 o más: sus movimientos son más chicos.

## Adenda 1 (25-dic-2026, antes de la segunda corrida)

LAB-ML1 se repitió con la regla corregida. Ahora confirma solo la señal de empleo (DIA y SPY contra TLT). SBUX y CVX ya no
llegan. La búsqueda en 1994–2015, que antes no daba nada, deja pasar dos fechas de 17: el empleo, ya conocido, y una nueva:
**ir contra el movimiento de 5 sesiones de TLT tres sesiones antes del pago de cupones del Tesoro (15 de febrero, mayo, agosto
y noviembre), solo si TLT está bajo su media de 50, dos sesiones**. Hay motivos para desconfiar: 37 casos viejos y 19
recientes, p 0,0029 contra un umbral de 0,0031, y es la tercera vez que se corre esa búsqueda.

Se vuelve a correr el retador con la lista de hoy: las señales del consejo, las confirmadas y las dos halladas.

- Mismos siete ataques, umbrales y semilla. Para una idea que va contra el movimiento previo, «sin muletas» exige ganar
  comprando, vendiendo y también sin el filtro. El lado se decide un cierre antes de entrar.
- A las halladas se les hace además la prueba de eco de LAB-ML1, sin días de la Fed ni del empleo.
- La idea de los cupones entra **solo a la sombra** (se anota y se califica, sin dinero ficticio) si es señal propia y aguanta
  4 ataques o más. Si no, se descarta. Es más estricto que el protocolo de LAB-ML1, por ser la tercera corrida.
- El resto de consecuencias no cambia.
