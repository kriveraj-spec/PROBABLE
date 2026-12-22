# LAB-83 · picos de visitas a Wikipedia por empresa (protocolo)

Autor: Claude. Fecha: 2026-12-22. Tercera fuente fuera del precio del plan de Rivera («sigue con la tercera fuente fuera del precio… todo en simulación con datos gratis»). Las dos primeras no pasaron: compras de directivos (L74) y demanda en las subastas del Tesoro (L75). Esta mide la atención del público, con muchos más eventos. Pre-registro: este archivo y `herramientas/lab83.py` quedan en la rama del PR antes de la corrida (`laboratorio.yml`, opción `lab83`).

```propuesta
{"id": "LAB-83", "mecanismo": "atención de inversores minoristas: un pico de visitas a la página de una empresa trae compras por atención que empujan el precio unos días y luego se revierten", "referencia": "Da, Engelberg y Gao (2011); Moat et al. (2013); Barber y Odean (2008)", "informacion": "visitas diarias a Wikipedia por empresa del S&P 500: dato que no sale del precio", "frecuencia": "eventos", "variantes": 4, "n_esperado": 10000, "sigma": 0.04, "efecto_esperado": 0.0015}
```

## Datos

- Empresas: la lista **actual** del S&P 500 en Wikipedia (sesgo de supervivencia: las que salieron del índice no están; se dice en el resultado).
- Visitas diarias de usuarios (sin bots) a cada artículo, API pública de Wikimedia, nov-2015 a dic-2024. Nada de 2025+.
- Precios: barras diarias SIP ajustadas de Alpaca.

## Regla

- **Pico** = día con log(visitas) − log(mediana de las 20 anteriores) ≥ log 3 (el triple de lo normal), con mediana ≥ 200 visitas diarias.
- Entrada en la apertura de la **segunda** sesión después del día del pico (el dato del día se cierra a medianoche UTC y puede publicarse tarde). Salida al cierre de 5 o de 20 sesiones.
- Exceso = rendimiento de la acción menos el promedio de 20 otras acciones de la lista en la misma ventana (semilla fija). Costo `lab39.costo`.
- Dirección: comprar o vender tras el pico. 4 variantes (2 plazos × 2 direcciones).

## Prueba

- **Elección (2016–2021):** la variante con mayor neto.
- **Verificación (2022–2024, una vez):** neto > 0 con p < 0,05 por permutación de signos por mes (`lab76.permutacion`). Se informa el acierto (le gana a las otras acciones) y año por año.

## Adopción

- Pasa: lector diario en sombra de los picos de atención (sin órdenes) y candidata en la liga.
- No pasa: memoria de errores y la fuente queda disponible para el experimentador de la mente.

## Adenda C7

- Objeción: «la lista actual tiene sesgo de supervivencia». Respuesta: favorece comprar (las que quedaron subieron); si gana «comprar» se tomará con cautela y se informará el sesgo. Afecta por igual a la acción y a sus controles, que salen de la misma lista.
- Objeción: «4 variantes». Respuesta: el filtro C7 ya corrige por 4 y la verificación es una sola.

## Adenda de ejecución (22-dic, antes de cualquier veredicto)

La primera corrida (51193562356) no es válida: Wikimedia respondió 429 (demasiadas peticiones) a 493 de los 502 pedidos y el estudio corrió con 61 picos de 9 empresas. No cuenta como verificación. Se corrige solo la descarga (pausa de 1 s, reintentos con espera y error si faltan más del 10 % de las empresas); la regla, los plazos, la dirección y los tramos no cambian.
