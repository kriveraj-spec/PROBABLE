# LAB-EX1 · examen final del cerebro entero

Pre-registro del 23-dic-2026, escrito y subido antes de calcular nada. Rivera (23-dic): «cuando tengas esta baina me
haces un analisis, y simulaciones, miles de simulaciones probando y poniendo a prueba td esto y como vamos al final me
dices». Código: `herramientas/labex1.py`, opción `labex1` del flujo Laboratorio. Solo simulación.

## Qué puede y qué no puede decir

- Las señales se eligieron mirando 2016–2024 y las simulaciones salen de esos mismos años. **Repetir la historia miles
  de veces no prueba que una ventaja exista**: mide cuánto puede variar el resultado si existe. Por eso cada escenario
  se corre con tres supuestos de ventaja (abajo) y se informa el central, no el mejor.
- 2025 en adelante sigue sellado. La prueba de verdad es el marcador en vivo del consejo.

## El cerebro que se examina

US$ 12.000 ficticios. Base en SPY al 100 %, 50 % si la media de 50 sesiones cae bajo la de 200 (cierres hasta el día
anterior: «defensa»). Encima, lo que decide `probable/consejo.py`: rebalanceo de fin de mes (manda la versión que más
pesa, SPY−TLT o los 4 pares), víspera de la Fed y empleo con su filtro, con el tamaño del consejo. Los pesos aprenden
dentro de cada camino con la misma regla del consejo (cuenta lo vivido desde 5 casos). Costos de `lab39.costo`, una
ida y vuelta por pata; cambiar la base cuesta media ida y vuelta por lo que se mueve. No se cobra interés por margen ni
préstamo de títulos (se declara como faltante).

## Contra qué

1. Solo SPY comprado.
2. **La moneda**: las mismas operaciones, tamaños y costos, con el sentido echado a la suerte.
3. El cerebro sin una pieza cada vez: sin defensa, sin rebalanceo, sin Fed, sin empleo, sin aprender (pesos fijos).
4. Qué pasaría si se le hiciera caso a lo que hoy no vota: con subastas; todas las señales por igual a 25 %; los
   tamaños del libro «PROBABLE real» (25 % rebalanceo, 12,5 % por par, 50 % Fed, 12,5 % subastas).
5. Piezas de otros hilos, si dejan su neto diario en `calibraciones/examen/*.json`: se suman con 25 % del capital y se
   comparan con el cerebro solo en los meses que cubren.

Ojos, footprint y rango de 2 h no votan dirección: su aporte a esta cuenta es **cero por construcción**. Se dirá así y
se citará lo que midió su propio laboratorio, sin sumarlo.

## Caminos

- Bloques de meses enteros (activos y señales alineados), largo geométrico de media 3 meses, 12 meses de calentamiento
  que no cuentan. Horizontes: 12 y 36 meses. **10.000 caminos por combinación**, semilla 20261223, los mismos caminos
  para todas las variantes.
- Escenarios (9): *general* (2016–2024); *subida* (2017, 2019, 2021, 2023, 2024); *bajada* (2018, 2022); *crisis*
  (oct–dic 2018, feb–mar 2020, ene–oct 2022); *mercado flojo* (general con la deriva de SPY recortada a 5 % anual);
  *costos dobles*; *demora* (el rebalanceo entra una sesión tarde; Fed y empleo, si llegan tarde, no se operan);
  *datos faltantes* (cada señal se pierde con 20 % de probabilidad); *todo mal* (flojo + costos dobles + demora +
  faltantes). En subida, bajada y crisis se informa sobre todo el año.
- Supuestos de ventaja (3): *medida* (tal como salió en 2016–2024); **encogida, el central** (la media de cada señal
  se baja al peso que le da el consejo, tras previa escéptica y dudas; si salió menor, se deja); *cero* (media bruta
  cero sobre el índice: solo quedan los costos).

Son 27 combinaciones × 10.000 = 270.000 caminos, cada uno con todas las variantes.

## Qué se informa

Mediana y rango 5–95 % del dinero final, caída máxima, % de operaciones ganadas, probabilidad de terminar con
pérdida, de terminar por debajo de solo SPY y de la moneda. Con la historia real 2016–21 y 2022–24: lo mismo, y para el
aporte de las señales un p por 10.000 repartos de sentido a la suerte.

## Veredicto (fijado ahora)

El cerebro **aprueba** si, con ventaja encogida, a 36 meses, se cumplen las cuatro:

1. la mediana de su diferencia con solo SPY es mayor que cero en *general*;
2. también en *costos dobles*;
3. su caída máxima mediana es menor que la de solo SPY en *general*;
4. le gana a la moneda en al menos 60 % de los caminos de *general*.

Con ventaja encogida las señales ganan en promedio porque así se supuso; aprobar significa «si la ventaja es la que
creemos, el diseño la cobra después de costos y sin más riesgo», no «la ventaja está probada». Una pieza **aporta** si
quitarla baja la media final en *general* y en *costos dobles* con ventaja encogida y, además, su media en la historia
real es positiva en los dos tramos. No se cambian pesos, tamaños ni piezas mirando este resultado: lo que falle se
propone aparte y con su propio pre-registro.

## Adenda (23-dic-2026, noche, antes de la segunda corrida)

Se repite el examen con las piezas que faltaban: 22 cuentas simuladas (2022–2024, rama del PR 255) y los indicadores de
TradingView (2016–2024). El veredicto del cerebro no cambia: usa los mismos caminos y la misma semilla; esto solo llena
la tabla de piezas de otros hilos. Reglas para leerla, fijadas ahora:

- Las cuentas ya reprobaron sus propias pruebas (LAB-CM1 a CM5), así que nada de aquí las hace votar.
- Con 22 cuentas en los mismos tres años, alguna saldrá mejor por suerte. La vara son las cuentas que operan **al azar**
  (`cuentas_azar*`): una pieza solo es una pista si suma más que todas ellas y más que el cerebro solo.
