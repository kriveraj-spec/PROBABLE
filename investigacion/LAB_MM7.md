# LAB-MM7 · ¿las acciones que suben de noche siguen subiendo de noche? (protocolo)

Autor: Claude. Fecha: 2026-12-27. Lou, Polk y Skouras (*A tug of war: Overnight versus intraday expected returns*, Journal of Financial Economics, 2019) separan la noche (del cierre a la apertura siguiente) del día (de la apertura al cierre). Con datos de 1993 a 2013, las acciones que más subieron de noche en un mes siguieron ganando de noche el mes siguiente: 3,47 % por mes más que las que menos, unos 16 pb por noche. De día pasó lo contrario: −3,24 % por mes. Su explicación es que en cada horario opera gente distinta. Los autores avisan de que los costos harían mucho menos atractivo operarlo. Pre-registro: este archivo, `herramientas/labmm7.py` y sus pruebas se suben a GitHub antes de la primera corrida.

Como quedó dicho en L-MM6, se miran primero los años posteriores al artículo.

- **Acciones:** las 134 empresas que PROBABLE ya usaba en tres listas anteriores (`dias.EMPRESAS`, `practica.NUEVAS` y `labpr3.MOVIDAS`). La tercera incluye varias que ya no cotizan. No se añade ni se quita ninguna.
- **Orden:** al terminar cada mes se suma lo que cada acción ganó de noche en ese mes. Necesita al menos 15 noches con precio. Las 20 más altas son «nocturnas» y las 20 más bajas, «diurnas».
- **Datos:** velas diarias SIP de Alpaca, ajustadas por dividendos y divisiones, de febrero de 2016 a 2024. 2025–2026 sigue sellado.
- **Costo:** 8 pb por operación. Son dos lados, entrar y salir, a 2 pb cada vez, suponiendo subastas de apertura y cierre en acciones muy negociadas.

| prueba | qué hace cada sesión |
|---|---|
| P1 noche | del cierre a la apertura siguiente: compra las nocturnas y vende las diurnas |
| P2 día | de la apertura al cierre: compra las diurnas y vende las nocturnas |

- **Pasa cada una si:** p por permutación de signos por mes con Holm al 5 % sobre las dos, ganancia neta y las dos mitades positivas (2016–2019 y 2020–2024).
- **Lectura:** «sirve para seguir» si pasa alguna. «Existe, pero no paga el costo» si ninguna pasa y alguna gana antes de costos con p < 0,025 y las dos mitades positivas. «No» en otro caso.
- **Datos completos:** SPY tiene que tener vela en cada sesión del calendario y tiene que haber al menos 100 acciones ordenables cada mes. Si una acción elegida no tiene precio una noche, cuenta cero y se informa cuántas veces pasó. Tras un hueco de más de 10 sesiones, la acción sale para siempre, porque el símbolo puede haber pasado a otra empresa.
- **Controles, no deciden:** 2022–2024 por separado; y las nocturnas compradas de noche contra SPY de noche, para quien no puede vender en corto.

## Qué tamaño se puede ver

Son unas 2.240 sesiones. Con una dispersión supuesta de 70 pb, el error es de 1,5 pb: se ven efectos de unos 4 pb netos, 12 antes de costos, 4 de cada 5 veces.

## Qué cambia

- **Sirve para seguir:** antes de creerlo, un ataque aparte (LAB-MM7B) con el precio de las 9:45 en vez del primero del día, porque la primera operación del día puede ser rara. Solo si aguanta se propone seguirlo en vivo sin órdenes.
- **Otro resultado:** se anota la lección. No se prueban otros cortes ni otras ventanas con estos años.

## Adenda C7

Objeción: «Un precio de apertura raro infla la noche y desinfla el día de la misma acción». Respuesta: cierto, y puede inflar las dos pruebas. Por eso pasar no basta y hay un ataque previsto.

Objeción: «Las empresas de dos de las listas se eligieron sabiendo que llegaron a hoy». Respuesta: cierto. Se compran y se venden acciones de la misma lista, así que el sesgo se compensa en gran parte, no del todo.

Objeción: «Vender en corto cada noche cuesta un préstamo». Respuesta: no se descuenta. Son acciones fáciles de prestar, pero en una cuenta pequeña no se puede vender en corto. El segundo control mira solo la compra.
