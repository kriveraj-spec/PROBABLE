# LAB-26 · La primera media hora predice la última (impulso intradía) (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-26`). Fecha: 2026-12-09.

## Por qué

Rivera quiere que el agente prediga mejor la **dirección** a corto plazo. Hasta ahora ninguna señal de dirección diaria ni horaria ha sobrevivido. Esta es una señal intradía documentada y distinta a todo lo probado: el rendimiento desde el cierre previo hasta las 10:00 predice el signo de la última media hora, de 15:30 a 16:00. El mecanismo propuesto es que los operadores que rebalancean al cierre y los que reaccionan tarde a la noticia de la mañana empujan en la misma dirección.

## Diseño fijo

- **Datos:** barras SIP de 15 minutos de SPY, sesión regular, 2016–2024. 2025+ sigue sellado.
- **Señal:** r1 = log(cierre de la barra de 9:45, que cierra a las 10:00 / cierre del día previo a las 16:00).
- **Resultado:** r2 = log(cierre de la barra de 15:45 / cierre de la barra de 15:15), es decir, de 15:30 a 16:00.
- **Regla:** entrar a las 15:30 en la dirección del signo de r1 y salir a las 16:00. Se abstiene si r1 = 0 o falta un dato. Costo de ida y vuelta: 2,4 pb (spread SIP medido más 1 pb de deslizamiento por lado).
- **Periodos:** 2016–2021 solo descriptivo, porque la regla no tiene parámetros que calibrar. La prueba es 2022–2024.
- **Métrica principal:** rendimiento neto medio por día de la regla en 2022–2024.
- **H1:** el rendimiento neto medio es mayor que 0. Bootstrap por bloques de 20 sesiones (4000 réplicas, semilla 20261209), unilateral, p < 0,05.
- **Condición de adopción:** si H1 pasa, la ficha de SPY muestra a las 15:30 la dirección sugerida y la cuenta simulada en vivo la sigue. Antes de usarla para nada más, se valida en vivo.
- **Descriptivo:** acierto del signo; correlación de r1 con r2; lo mismo antes de costos; resultados en 2016–2021; el mismo cálculo en QQQ, IWM y DIA.

## Adenda C7

```propuesta
{"id": "LAB-26", "mecanismo": "La información de la apertura se incorpora en dos tandas: al inicio y al cierre, cuando rebalancean fondos y coberturistas que siguen el movimiento del día; por eso el signo de la primera media hora (con la noche) anticipa el de la última", "referencia": "Gao, Han, Li y Zhou 2018 (Market intraday momentum, Journal of Financial Economics)", "informacion": "barras de 15 minutos de SPY (Alpaca SIP)", "frecuencia": "intradía", "variantes": 1, "n_esperado": 750, "sigma": 0.0025, "efecto_esperado": 0.0003}
```
