# LAB-OK1 · ¿El precio sigue moviéndose después de un aviso oficial? (protocolo)

Autor: Claude. Fecha: 29-dic-2026 (Lima), antes de correr. Rivera: «metiéndole investigaciones a mi ultron, que funcione bien su indagación». Sigue la lección L-CN1: hace falta información distinta del precio.

Cuando pasa algo importante, una empresa de EE. UU. debe avisar a la SEC en unos cuatro días hábiles con un formulario 8-K que dice de qué clase es. Es gratis, tiene hora exacta y hay miles de casos.

## Datos

- Empresas del S&P 500 de hoy, cada una solo **desde el día en que entró al índice**.
- Sus 8-K de julio de 2016 a 2024, con hora y clase, de data.sec.gov. Nada de 2025 en adelante.
- Precios diarios SIP ajustados de Alpaca.
- Fuera los avisos con resultados del trimestre (2.02) y los que caen a una sesión de ellos: ya se probaron aparte.

## Regla

1. La reacción es la de la primera sesión que cierra después del aviso.
2. Se entra en la **apertura siguiente** y se sale al cierre de 5 sesiones.
3. Siempre se va **con la reacción del primer día**: comprar lo que subió más que el resto y vender lo que subió menos. Una opción por clase de aviso, diez como máximo.
4. Se mide contra el promedio de todas las empresas del índice en las mismas sesiones y se resta el costo de la empresa y de SPY.

## Prueba

- **Elegir, 2016–2021:** la opción con mejor resultado frente a su error, sumando por meses, entre las que tienen 300 casos o más.
- **Verificar, 2022–2024, una vez:** pasa si tiene 100 casos o más, gana neto y p < 0,05 (signos al azar por mes).

No se verifica ninguna otra opción, aunque la segunda haya quedado cerca.

## Si pasa

Entra como pieza que se escucha, sin voto, y se anota en vivo. Ninguna orden. Antes de votar tendría que pasar los siete ataques del retador.

## Límites conocidos

- Faltan las empresas que salieron del índice. Eso va en contra de esta regla cuando la noticia fue mala, porque solo están las que se recuperaron.
- LAB-NV1 usó estos avisos en 47 empresas, para saber cuándo hay más movimiento. LAB-NV3 usó saltos con o sin noticia. Ninguna separó por clase de aviso para saber la dirección.

```propuesta
{"id": "LAB-OK1", "mecanismo": "Muchos inversores tardan en leer y valorar avisos que no son resultados; el precio reacciona de menos el primer día y termina de ajustar en las sesiones siguientes", "referencia": "Lerman y Livnat (2010), The New Form 8-K Disclosures; Zhao (2017), Does Information Intensity Matter for Stock Returns? Evidence from Form 8-K Filings", "informacion": "clase y hora de los avisos 8-K de unas 500 empresas de EE. UU., dato que no sale del precio", "frecuencia": "diaria", "variantes": 10, "n_esperado": 3000, "sigma": 0.04, "efecto_esperado": 0.0025}
```

## Adenda C7

Objeción: «es la misma idea que copiar compras de directivos (LAB-81) o picos de atención (LAB-83), que no pasaron». Respuesta: esas miraban quién compra y cuánta gente busca. Esta mira qué hecho declara la empresa. Otra: «diez opciones es buscar hasta encontrar». Por eso solo una llega a 2022–2024, y esa parte no se usa para elegir. El primer borrador tenía 60 opciones (también comprar o vender siempre, y 20 sesiones); el control del proyecto lo rechazó y se redujo antes de ver ningún dato.

De dónde salen los números: LAB-NV1 contó 349 cambios de directivos en 47 empresas en 2022–2024, unos 3.000 en 500 empresas quitando los cercanos a resultados. Una acción grande se separa del índice cerca de 4 % en una semana.

## Adenda 1 · dos correcciones de fechas (29-dic-2026, después de la primera corrida)

La primera corrida no pasó: −29,5 pb netos por operación en 2022–24. La revisión de Codex encontró dos fallas y se repite todo con las mismas reglas y límites:

- las operaciones que entraban a fines de 2021 y salían en 2022 contaban para elegir. Ahora cada tramo solo usa operaciones que entran y salen dentro de él;
- los días en que la bolsa cierra a las 13:00, un aviso posterior al cierre se asignaba a esa misma sesión. Ahora pasa a la siguiente.

Vale la corrida nueva, salga lo que salga.
