# LAB-R4 · tres ideas de blogs, en años que sus autores no miraron (protocolo)

Autor: Claude. Fecha: 2026-12-25. Rivera (25-dic): «sigue… pruebe y pruebe». Salen de los blogs que ya lee el lector de redes (Quantpedia y QuantRocket). Pre-registro: este archivo y `herramientas/labr4.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr4`).

## Qué cambia frente a LAB-R1 y R2

Los autores publican una regla después de ver sus datos. Probarla en esos mismos años no dice nada nuevo. Aquí decide un periodo que el autor **no miró**; el suyo se muestra aparte y no decide.

## Las tres pruebas (una sola versión de cada una)

| id | regla | años del autor | años que deciden |
|---|---|---|---|
| B1 mes de resultados | Tener el mercado en el primer mes del trimestre si el primer mes del trimestre anterior subió, y en el segundo mes si el mes anterior subió. El tercero, nada. Motivo: las empresas informan casi todo en los dos primeros meses y el mercado tarda en digerirlo | SPY 1993–2026 | mercado de EE. UU. 1935–1992 (desde 1935 hay informes obligatorios a la SEC) |
| B2 correlaciones que se aceleran | Si la correlación media de 20 días entre industrias supera 1,19 veces la de 60 días, vender el mercado el día siguiente. 1,19 es el mejor umbral que publica el autor | nueve fondos de sectores, desde diciembre de 1998 | 10 industrias, 1927–noviembre de 1998 |
| B3 vender el hueco a la baja | La acción abre más de una desviación diaria (90 días) bajo el mínimo de ayer y ayer cerró sobre su media de 20 días: vender en la apertura y recomprar al cierre | acciones de EE. UU. 2014–2020 | 48 acciones líquidas, 2022–2024 |

El autor de B3 no define la ventana de la desviación ni la salida: se fijan 90 días y el cierre antes de ver resultados. También dice que entrar 5 o 10 minutos después mejora; aquí se entra en la apertura.

Leídas y no probadas: vencimiento del petróleo (Quantpedia usó todos los años que hay y LAB-75 ya probó el cambio de contrato de USO), efecto almuerzo en SPY (el autor usó 2010–2024) y caídas en tres días seguidos (el autor usó 2006–2025).

## Prueba

- Resultado − costo − lo que da el mismo activo en promedio en esos años. En B3, el mismo tramo del día sin señal. Los cortos pagan préstamo del 1 % anual.
- p por permutación de signos por mes, unilateral, Holm al 5 % sobre las tres.
- **Además hace falta:** B1 y B2, exceso positivo en las dos mitades y neto positivo. B2, exceso positivo también si se entra un día después: antes de 1998 el índice diario arrastraba precios viejos y parecía predecible sin serlo. B3, exceso positivo también en 2016–2021.
- **Barra dura:** p < 0,05/42 = 0,0012.
- Descriptivo: si la señal de B2 avisa de más movimiento en los 5 días siguientes, sin decir hacia dónde.
- 2025–2026 sigue sellado.

## Límites conocidos

- B1 y B2 usan el mercado de antes de 1998, cuando operar costaba mucho más. Se cobra el costo de hoy porque la pregunta es si el efecto existe. Si pasa, faltaría verlo en vivo.
- B1 tiene unos 300 meses con posición y cada mes se mueve cerca de 5 %: solo vería un exceso de medio punto por mes o más.
- B3 usa empresas que siguen existiendo hoy, lo que perjudica a quien vende.

## Comprobado antes con precios inventados

En 12 historias al azar, B1 da −8 ± 5 pb por mes y B2 −2,3 ± 0,3 pb por día, que es su costo: la prueba no regala ganancia. Un efecto plantado en B2 se detecta.

## Adopción

Pasar Holm da vigilancia **sin órdenes**. Pasar además la barra dura y seguir positivo en los años del autor permite proponerle a Rivera un libro paper. Si no pasa: memoria de errores, lección y menos confianza en la fuente.

## Adenda C7

Objeción: «LAB-4 y LAB-70 ya probaron calendario e impulso». Respuesta: ninguna condicionaba el mes por su lugar en la temporada de resultados. Objeción: «LAB-R1 probó Oops, que también usa huecos». Respuesta: Oops compra el hueco cuando se cierra; esta vende el que no se cierra.
