# LAB-MM5 · ¿las acciones más arriesgadas ganan el viernes y pierden el lunes? (protocolo)

Autor: Claude. Fecha: 2026-12-27. Birru (*Day of the week and the cross-section of returns*, Journal of Financial Economics, 2018) encontró, con datos de julio de 1963 a diciembre de 2013, que las empresas pequeñas y las más especulativas les ganan a las demás el viernes y pierden contra ellas el lunes. En su tabla de tamaño son +21 pb el viernes y −8 pb el lunes. Su explicación es el ánimo de la gente. El plazo es de un día y se repite cada semana. Pre-registro: este archivo, `herramientas/labmm5.py` y sus pruebas se suben a GitHub antes de la primera corrida.

- **Regla:** al cierre anterior al último día de la semana, comprar las arriesgadas y vender las tranquilas. Al cierre de ese último día, darse la vuelta. Salir al cierre del lunes. El evento es la suma de los dos días.
- **Cobertura:** se vende la proporción en que se movieron juntas en las 250 sesiones anteriores.
- **Semanas válidas:** la última sesión es viernes (o sábado, antes de 1953) y la siguiente es lunes. Las demás no cuentan.
- **Datos:** carteras diarias de Kenneth French, ponderadas por valor. 2025–2026 sigue sellado.

| prueba | qué compra contra qué | años que el autor no miró | costo por semana |
|---|---|---|---:|
| P1 | pequeñas contra grandes | 2014–2024 | 10 pb |
| P2 | grandes con poca ganancia contra grandes con mucha | 2014–2024 | 20 pb |
| P3 | pequeñas contra grandes | 1928–1962 | 0, solo comprueba si ya existía |

El costo son ocho ejecuciones por semana: dos patas, entrar, darse la vuelta (doble) y salir. P1 supone fondos muy líquidos, a 1,25 pb cada una. P2 supone una cesta de acciones grandes, a 2,5 pb.

- **Pasa cada una si:** p por permutación de signos por mes con Holm al 5 % sobre las tres, promedio positivo después de costo y las dos mitades positivas (2014–2019 y 2020–2024; 1928–1945 y 1946–1962). Un dato que falta invalida la prueba.
- **Lectura:** «sirve» si pasa P1 o P2. «Existió, pero no paga hoy» si solo pasa P3. «No» en otro caso.
- **Controles, no deciden:** 1964–2013, para ver si reproduzco al autor; y el viernes y el lunes por separado, antes de costos.

## Qué tamaño se puede ver

Son unas 500 semanas desde 2014. Con una dispersión supuesta de 75 pb, el error es de unos 3,5 pb: se ven efectos de unos 9 pb netos 4 de cada 5 veces. El efecto publicado son unos 29 pb antes de costos.

## Qué cambia

- **Sirve:** se propone seguirlo en vivo sin órdenes, con fondos de verdad. No entra al consejo sin eso.
- **No sirve:** se anota la lección. No se prueban otras medidas de riesgo ni otros días con estos años.

## Adenda C7

Objeción: «Estos años ya se miraron en LAB-R1 y LAB-R2 (martes de rebote y lunes de caída)». Respuesta: esas reglas compraban el índice o acciones sueltas tras una caída. Esta compara dos grupos y no apuesta a que el mercado suba.

Objeción: «Las carteras de French no se pueden comprar». Respuesta: cierto. Las pequeñas de French se parecen a un fondo como IWM, pero no son iguales. Por eso pasar solo da derecho a seguirlo en vivo.

Objeción: «El cierre es a la vez señal y precio de entrada». Respuesta: el día de la semana se sabe de antemano y la cobertura usa sesiones anteriores a la entrada.

Objeción: «En las pequeñas de antes de 1963 el último precio podía ser viejo». Respuesta: cierto, puede inflar o retrasar movimientos. P3 no decide si sirve hoy.

## Primeros intentos (27-dic-2026)

Las dos primeras corridas se cortaron al leer el título de un archivo, antes de calcular nada: la fuente rotula «Monthly» una tabla diaria. Se corrige solo la lectura y se exige que las fechas sean diarias. Las reglas no cambian.

## Corrección (26-dic-2026, revisión de Codex)

El código solo pedía 40 semanas por año en promedio, así que una fila ausente en la fuente podía pasar sin aviso. Ahora compara cada semana con el calendario histórico de la bolsa de Nueva York, y una sola que falte invalida la prueba. Las reglas no cambian; se repite la corrida para comprobar las cifras.

**Resultado:** no falta ninguna semana (498 y 1.680, las que da el calendario) y todas las cifras quedan iguales.
