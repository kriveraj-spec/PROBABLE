# LAB-CM4 · ¿«comprar los más fuertes del día» aguanta en 2016–2021? (protocolo)

Autor: Claude. Fecha: 2026-12-23. Pedido de Rivera: que PROBABLE contraste qué razón gana y la siga usando. Escrito y subido antes de bajar las velas de 5 minutos de 2016–2021.

## De dónde sale

En LAB-CM1 (2022–2024) ninguna cuenta ganó dinero después de costos. Entre decenas de razones miradas a la vez, la mejor fue «fuerza al alza»: +13,0 pb netos por operación (media de 753 sesiones), t 3,3 sin corregir. Una razón elegida por ser la mejor suele verse mejor de lo que es, así que esos años ya no sirven para juzgarla.

## La regla (sin cambios respecto de LAB-CM1)

Cuenta `fuerza` de `probable/cuentas.py`, con una sola diferencia: solo compra. Cada 30 minutos mira la carrera del día de los 14 activos frente a SPY. Compra los que van entre los 2 primeros y suben. Sale cuando dejan de estar entre los 4 primeros, si el gráfico la desmiente (su stop) o al cierre. Máximo 3 posiciones de un tercio. Decide al cierre de una vela y ejecuta en la apertura de la siguiente. Los mismos costos.

## Prueba

Velas SIP de 5 minutos, febrero de 2016 a diciembre de 2021. Una sola variante.

- **H1:** el neto medio por sesión de la cuenta es mayor que 0.
- **H2:** elegir suma: el resultado antes de costos de cada compra supera a la media de los 14 activos en las mismas horas. Hace falta porque los 14 se escogieron hoy sabiendo que NVDA, AMD o TSLA subieron mucho; comprar cualquiera de ellos habría ganado.
- **Pasa solo si se cumplen las dos al 5 %** (bootstrap por bloques de 5 sesiones, unilateral, semilla 231226). Por año y frente a SPY es descriptivo.
- Si pasa, entra como cuenta propia en simulación y como candidata a pieza del cerebro. Si no pasa, el cerebro deja de tratarla como su mejor razón demostrada. En ningún caso autoriza dinero ni órdenes.

## Adenda C7

Objeción: «la eligieron por ser la mejor de muchas». Respuesta: por eso se juzga en otros años, con una sola variante y sin ajustar nada.

Objeción: «sesgo de supervivencia de los 14 activos». Respuesta: lo mide H2, que exige ganarle a la media de los mismos 14.

```propuesta
{"id": "LAB-CM4", "mecanismo": "Los compradores grandes reparten sus órdenes durante la sesión, así que lo que va más fuerte que el mercado seguiría comprándose hasta el cierre", "referencia": "Gao, Han, Li y Zhou 2018 (Market intraday momentum, J. Financial Economics)", "informacion": "fuerza relativa intradía de 14 activos frente a SPY en velas de 5 minutos, 2016-2021", "frecuencia": "intradía", "variantes": 1, "n_esperado": 1490, "sigma": 0.009, "efecto_esperado": 0.0007}
```
