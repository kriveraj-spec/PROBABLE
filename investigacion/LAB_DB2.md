# LAB-DB2 · ¿Mirar de lo grande a lo chico mejora el dibujo? (protocolo)

Escrito el 28 de diciembre de 2026, antes de ver ningún resultado con precios reales de esta mirada y antes de conocer el resultado de LAB-DB1. Pedido de Rivera (28-dic, 7:46 de Lima), que contó cómo lee un gráfico: primero en días, con la tendencia y sus altos y bajos «como una serpiente»; cerca de hoy, qué figura sigue «o que anteriormente se parece del mismo grafico»; luego «lo cortito viendo si efectivamente en 15mnts ha ido subiendo o bajando»; y practicar «sin ver lo q sigue», desde hace un mes o desde 2023.

## Qué es nuevo

LAB-DB1 mira todo a la vez y compara con gráficos de cualquier activo, hasta una semana. Aquí se sigue el orden de Rivera, se compara solo con **el mismo gráfico** y se añade el plazo de **un mes**.

## Cómo mira

1. **La serpiente (`grande`).** Altos y bajos confirmados al cierre: un giro cuenta cuando el precio ya se alejó tres movimientos diarios normales de ese extremo, nunca antes. De ahí salen el tramo actual, los cuatro anteriores, si altos y bajos suben o bajan, la distancia al último alto y bajo, y el canal de 60 sesiones.
2. **El mismo gráfico (`mismo`).** Los 15 tramos pasados del mismo activo más parecidos en sus últimas 60 sesiones, con la tendencia para el mismo lado, ya terminados y separados al menos 10 sesiones entre sí.
3. **Lo corto (`completo`).** Lo anterior más las velas de 15 minutos: qué hicieron hoy, ayer y en la semana, y si van con la tendencia o en contra.
4. `mezcla` junta las tres.

Cada mirada solo puede empujar el dibujo de dos maneras, en rumbo y en tamaño, sobre lo que ya decía la base `riesgo` (agitación y volumen). Es a propósito: a un mes hay pocos casos que no se solapen, y una red con más libertad memorizaba.

## La práctica a ciegas

79 activos, velas SIP, 2016–2024; 2025 en adelante sigue sellado. Aprende en 2016–2019, elige miradas y frenos en 2020–2021, vuelve a aprender hasta 2021 y luego se para en **cada cierre de 2022–2024** sin ver lo que sigue: dibuja una semana y un mes, se destapa lo que pasó, mide el parecido, busca qué falló y se corrige cuando ese resultado ya se conoce. Se hace una sola vez. El informe muestra ocho prácticas sorteadas con la semilla, salgan bien o mal.

## Pruebas

- **H1:** a una semana, la mejor mirada se sorprende menos que la mejor base que no mira el gráfico.
- **H2:** lo mismo a un mes.
- **H3:** a una semana, sumar lo corto mejora a mirar solo lo grande.
- **H4:** a un mes, seguir el rumbo del dibujo gana más que comprar siempre **y** más que repartir al azar los mismos «sube» y «baja». Vale la peor de las dos p.

Error, margen de 0,2 % y Holm sobre 4 al 5 %, como en LAB-DB1. Cada sesión vale una observación. Bootstrap circular, semilla 81228, en bloques de 10 sesiones a una semana y de 42 a un mes. No se cambia nada después de mirar.

## Ensayo previo con precios inventados

- Sin nada que leer (6 mundos): ninguna de las 24 pruebas pasó. La doble exigencia de H4 nació aquí: ganarle solo a comprar siempre salía por suerte en un mundo que caía.
- Con una tendencia escondida que sí continúa, de 0,1 movimientos normales por día (4 mundos de 12 activos): la mirada bajó el error en los cuatro (0,13 % a 0,49 % a un mes), pero solo pasó alguna prueba en dos. Un patrón de ese tamaño puede quedar sin demostrar: «no pasa» se leerá como «no demostrado».

## Adopción (sin órdenes, en un PR que revisa Rivera)

Lo que pase se suma a la práctica diaria del dibujante como lectura del gráfico, sin voto en el consejo. Si no pasa, el plazo de un mes puede dibujarse como práctica, diciendo que sale de lo que suele ocurrir.

## Adenda C7

Objeción: «es seguir tendencia otra vez, y ya falló». Respuesta: es posible que falle. Lo distinto es que se califica la forma del recorrido y no solo ganar dinero, y que el mismo examen separa qué aporta cada paso de la mirada.

Objeción: «potencia insuficiente a un mes». Respuesta: cierta en parte, y está medida arriba. No hay gasto ni operación detrás.

```propuesta
{"id": "LAB-DB2", "mecanismo": "Las tendencias en días continúan mientras los inversores ajustan sus carteras poco a poco; si es así, los altos y bajos previos y lo que siguió a tramos parecidos del mismo activo dirían algo de la forma de la semana y del mes siguientes", "referencia": "Moskowitz, Ooi y Pedersen 2012 (Time series momentum, J. Financial Economics); Lo, Mamaysky y Wang 2000 (Foundations of Technical Analysis, J. Finance)", "informacion": "velas SIP de 79 activos: altos y bajos diarios, tramos parecidos del mismo activo y confirmación en 15 minutos", "frecuencia": "diaria", "variantes": 4, "n_esperado": 740, "sigma": 0.1, "efecto_esperado": 0.01}
```
