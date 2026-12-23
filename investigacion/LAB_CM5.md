# LAB-CM5 · «los más fuertes del día» con una sola compra por sesión (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera: «prosigue con todos los pendientes». Escrito y subido antes de bajar los datos.

## De dónde sale

LAB-CM4 mostró que comprar lo que va más fuerte que SPY durante el día elige bien (+6,2 pb por sesión antes de costos en 2016–2021), pero hacía 4,6 operaciones por sesión y el costo se comía todo. Aquí la misma razón se cobra con menos operaciones. Los 14 activos de antes ya se miraron, así que se juzga en otros.

## La regla (una sola variante)

- **Activos:** 31 de las mayores empresas del S&P 500 a fines de 2015, elegidas por su tamaño de entonces (lista en `herramientas/labcm5.py`). Se excluyen las de LAB-CM1 y las que cambiaron de símbolo. La lista se escribió de memoria, sin mirar rendimientos.
- **Decisión:** una hora después de abrir. Para cada acción, su movimiento desde la apertura menos beta por el de SPY, dividido por su ruido habitual en esa hora (beta y ruido de las 20 sesiones anteriores).
- **Compra:** las 4 más fuertes, si van mejor que SPY, un cuarto del capital en cada una, a la apertura de la vela siguiente. Venta media hora antes del cierre. Una ida y vuelta por posición, sin seguimiento.
- **Costo:** 5 pb ida y vuelta, algo más que la media supuesta en LAB-CM1 (4,3).

## Prueba

Velas SIP de 30 minutos, 2016–2024 completo (2025 en adelante sellado). Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226.

- **H1:** el neto medio por sesión es mayor que 0.
- **H2:** antes de costos, las elegidas superan a la media de las 31 en las mismas horas.
- **Pasa solo si se cumplen las dos al 5 %.** Otros costos, entrar 30 minutos más tarde y el detalle por año son descriptivos y no cambian el veredicto.
- Si pasa, se añade como cuenta simulada y candidata a pieza del cerebro. No autoriza dinero ni órdenes.

## Corrección del 23-dic, antes de ver resultados

Codex notó que el código quitaba de la lista a las acciones sin precio de salida, algo que no se sabe al decidir. Ahora se elige solo con lo conocido a esa hora: si falta la entrada, esa parte queda en efectivo; si falta la salida, se vende al último precio visto. La regla y las hipótesis no cambian. Vale la corrida hecha con el código corregido.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: un efecto neto de 3 pb por sesión queda cerca del límite; se informa el intervalo y no se buscarán variantes si falla por poco.

Objeción: «la entrada usa la apertura de la vela siguiente, sin demora». Respuesta: se informa aparte entrar 30 minutos más tarde.

```propuesta
{"id": "LAB-CM5", "mecanismo": "Los compradores grandes reparten sus órdenes durante la sesión, así que lo más fuerte de la primera hora seguiría comprándose hasta el cierre; una sola operación deja menos costo", "referencia": "Gao, Han, Li y Zhou 2018 (Market intraday momentum, J. Financial Economics)", "informacion": "fuerza relativa de la primera hora de 31 acciones grandes de 2015 frente a SPY, velas de 30 minutos", "frecuencia": "diaria", "variantes": 1, "n_esperado": 2240, "sigma": 0.0075, "efecto_esperado": 0.0004}
```
