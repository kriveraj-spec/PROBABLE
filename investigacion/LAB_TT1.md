# LAB-TT1 · ¿Cuánto tarda una operación en llegar a su objetivo? (protocolo)

Escrito el 29 de diciembre de 2026, antes de correr nada con precios reales. Rivera (29-dic, 10:30 de Lima): «probable debe considerar masomentos tmb el tiempo estimado para lelgar a los estiamdos o no?».

## Qué se sabe antes de empezar

- La cuenta de todos los mercados (`probable/mercados.py`) pone objetivo a 1,5 movimientos normales, freno a 1 y un plazo. No dice cuánto suele tardar ni qué tan probable es llegar.
- LAB-TM1: esas operaciones no ganaron en 2022–2024 (−13,7 pb), y no se deben buscar otros cortes con esos años.
- LAB-PL1 y LAB-PV1: las probabilidades de tocar un precio se cumplen, pero salen de la distancia y de lo agitado que está el activo. No dieron ventaja.

Lo esperado: el tiempo y la probabilidad se podrán decir bien, y elegir con ellos no ganará.

## La estimación

Antes de abrir, se buscan operaciones iguales **ya cerradas** antes de ese trimestre: misma lectura y plazo, mismo ánimo del activo (más tranquilo, normal o más agitado que lo suyo; cortes en 0,8 y 1,2 veces) y mismo mercado. Si esa clase junta menos de 120 días distintos, se usa la inmediata más general. De ahí salen la probabilidad de cerrar por objetivo, freno, plazo o porque el gráfico dejó de darle la razón, las velas que tardaron y lo que se espera ganar tras costos. Código: `probable/tiempos.py`. Las reglas de la cuenta no se tocan.

## Examen

Velas SIP de 30 minutos desde 2016 en bolsa y desde 2021 en coins; 2025 en adelante sigue sellado.

- **H1, ¿se cumple?** Sin valor p. Se ordenan las operaciones en cinco grupos por lo dicho. Se cumple si lo dicho y lo pasado no se separan más de 5 puntos en ninguno, para objetivo y freno, y si entre el 45 % y el 55 % cierra (y llega) antes de la mitad del tiempo dicha. Se mira en bolsa 2018–2021, bolsa 2022–2024 y coins 2022–2024.
- **H2, ¿la clase dice algo?** Error de Brier de los cuatro finales, frente al promedio de esa lectura y plazo. Bolsa 2018–2021.
- **H3, ¿sirve para elegir?** Se toman solo las que esperan ganar más de cero tras costos. Deben ganar tras costos **y** más que 20 copias iguales entradas al azar en el mismo activo, y superarlas en las dos mitades. Vale la peor p. Bolsa 2018–2021, años que LAB-TM1 no miró.

Holm sobre H2 y H3 al 5 %. Cada día vale una observación; bootstrap en bloques de 20 días, semilla 81231.

## Ensayo previo con precios inventados

- 16 mundos sin nada que leer: H2 y H3 no pasaron en ninguno. En ellos lo dicho y lo pasado se separaron hasta 4,8 puntos en el peor grupo; por eso el margen de H1 es 5 y no 3, como se escribió primero.
- Regalando 60 pb a una de las ocho clases de operación, H3 pasó en 2 de 4 mundos; con 30 pb, en ninguno. Solo una ventaja grande se notaría.

## Adopción

Si H1 se cumple, la tabla (`calibraciones/tiempos.json`, solo porcentajes y tiempos) queda lista para que cada operación diga cuánto suele tardar y qué tan probable es llegar. Ponerlo en la cuenta en vivo va en otro PR, con el sí de Rivera. Elegir operaciones con esto solo se propone si H3 pasa, y primero en simulación aparte.

## Propuesta

El revisor C7 no puso objeciones.

```propuesta
{"id": "LAB-TT1", "mecanismo": "El tiempo hasta un precio depende de la distancia y de la agitación, que se repite de un día al siguiente; por eso se puede decir de antemano. Si alguna clase de operación llegara más al objetivo de lo que paga su costo, sería porque quien vende apurado o compra tarde empuja el precio en ese contexto", "referencia": "Redner 2001 (A Guide to First-Passage Processes); Lopez de Prado 2018 (Advances in Financial Machine Learning, triple barrera)", "informacion": "velas SIP de 30 minutos de la cuenta de todos los mercados: cómo y cuándo cierra cada operación según lectura, plazo, ánimo y mercado", "frecuencia": "30 minutos", "variantes": 2, "n_esperado": 1000, "sigma": 0.01, "efecto_esperado": 0.001}
```
