# LAB-MM6 · ¿cada sector tiene sus meses buenos y se repiten? (protocolo)

Autor: Claude. Fecha: 2026-12-27. Keloharju, Linnainmaa y Nyberg (*Return Seasonalities*, Journal of Finance, 2016) encontraron que los sectores que mejor lo hicieron en un mes del año, por ejemplo marzo, tienden a repetir en ese mismo mes. Con 17 sectores ganaron 70 pb por mes entre 1963 y 2011 (t 3,79). Pre-registro: este archivo, `herramientas/labmm6.py` y sus pruebas se suben a GitHub antes de la primera corrida.

- **Regla, la del artículo sin cambios:** al cierre de cada mes, promediar para cada uno de los 17 sectores lo que rindió en el mes que viene durante los 20 años anteriores. Comprar los 2 mejores y vender los 2 peores, a partes iguales, durante un mes.
- **Datos:** sectores diarios de Kenneth French, ponderados por valor, compuestos por mes. 2025–2026 sigue sellado.
- **Costo:** 20 pb por mes. Son dos lados, entrar y salir, a 5 pb cada vez, como si cada mes se cambiara todo.

| prueba | años que los autores no midieron | costo | pregunta |
|---|---|---:|---|
| P1 | 1947–1962 y 2012–2024 juntos | 0 | ¿existe fuera de los años del artículo? |
| P2 | 2012–2024 | 20 pb | ¿se puede cobrar hoy? |

1947 es el primer año con 20 años de historia. Los autores usaron esos años viejos para ordenar, no para medir ganancias.

- **Pasa P1 si:** p por permutación de signos con Holm al 5 % sobre las dos y ganancia positiva en los dos tramos.
- **Pasa P2 si:** lo mismo, con ganancia neta positiva en 2012–2017 y en 2018–2024.
- **Lectura:** «sirve» solo si pasan las dos (lección L-MM5: pedir años viejos y recientes). «Existe, pero no está probado que pague hoy» si solo pasa P1. «No» en otro caso.
- **Datos completos:** una sesión que falte frente al calendario de la bolsa de Nueva York, o un rendimiento sin dato, invalida la prueba.
- **Controles, no deciden:** 1963–2011, para ver si reproduzco a los autores; y la misma regla sin contar el año anterior, para separarla de «lo que subió el último año sigue subiendo».

## Qué tamaño se puede ver

La t publicada implica una dispersión de unos 450 pb por mes. Con 348 meses, el error de P1 es de unos 24 pb: ve efectos de unos 60 pb 4 de cada 5 veces, algo menos que el publicado. Con 156 meses, el error de P2 es de unos 36 pb: solo vería unos 90 pb. Si P2 no pasa por poco, no demuestra que no pague; solo que no se sabe.

## Qué cambia

- **Sirve:** se propone seguirlo en vivo sin órdenes, con fondos de sectores.
- **Otro resultado:** se anota la lección. No se prueban otro número de sectores ni otra cantidad de años.

## Adenda C7

Objeción: «LAB-SR1 y LAB-R7 ya probaron rotar sectores». Respuesta: SR1 compra los que más subieron en el año y R7 los rota dentro del mes. Aquí se ordena por el mismo mes de años pasados. El segundo control mide cuánto se parece a SR1.

Objeción: «El plazo de un mes es más largo que el que interesa». Respuesta: cierto. Es el más corto en que se publicó y 1 mes ya es un plazo que PROBABLE mira.

Objeción: «Juntar años viejos y recientes esconde que hoy no pague». Respuesta: por eso P2 mira solo los recientes, y hacen falta las dos.

## Corrección (27-dic-2026, revisión de Codex)

Si la fuente no trajera un mes entero, el programa se cortaba en vez de decir «faltan datos». Corregido. No se repite la corrida: no falta ninguna sesión de 1927–2024, así que el cambio no toca ninguna cifra.
