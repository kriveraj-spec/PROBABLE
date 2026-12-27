# LAB-RG1 · Cuánto se puede mover cada uno de los 79 activos (protocolo)

Autor: Claude. Fecha: 26-dic-2026 (Lima), antes de correr. Rivera: «sigue con todo». PROBABLE mira 79 activos y solo tiene rango medido en 8. En los otros 71 contesta «no tengo su rango medido» cuando se le pregunta cuánto se puede perder, que es lo único que sabe medir bien. No busca dirección.

## Regla

- **Activos:** los 79 de `probable.dias.UNIVERSO`, cierres diarios ajustados de Alpaca, 2016–2024. 2025–2026 sellado para estudios.
- **Rango del 90 %** a 1, 2 y 5 sesiones, desde el cierre: volatilidad reciente del activo por cuantiles de cuántas volatilidades se movió antes. Solo usa errores ya cerrados, los últimos 750.
- **9 versiones:** la volatilidad pesa con vida media de 10, 20 o 40 sesiones; los cuantiles son los del activo, los de todos o la mitad de cada uno.
- **Elección con 2017–2021:** la de menor puntaje medio (pérdida de cuantiles al 5 % y al 95 %, en volatilidades). **Prueba en 2022–2024, una vez.**
- **Vara:** los cuantiles de lo que se movió el activo en las últimas 750 sesiones, sin mirar si hoy está nervioso.

## Pasa un plazo si

1. entre el 88 y el 92 % de los casos queda dentro, juntando los activos; y
2. mejora el puntaje de la vara con p < 0,05 (permutación por mes, unilateral, promedio diario entre activos).

Un activo se usa en ese plazo solo si además quedó dentro al menos el 87 % y no se pasó más del 8 % por ningún lado.

## Adopción

Los que pasan entran a la respuesta de «cuánto puedo perder» y a la decisión de trader. Los 8 fondos con pronóstico propio siguen con el suyo. Cada noche se anota el rango y después se califica. No abre operaciones ni cambia tamaños.

## Límites conocidos

- Elegir activos con la misma prueba que los juzga favorece un poco a los que tuvieron suerte. Por eso se califican en vivo.
- En días de resultados una empresa falla más (LAB-24). El rango no lo sabe y se avisa.
- Las sesiones a 2 y 5 días se superponen, y los activos se mueven juntos: por eso la p va por mes.

```propuesta
{"id": "LAB-RG1", "mecanismo": "La volatilidad se agrupa: después de días nerviosos suelen venir días nerviosos, y eso dice cuánto puede moverse un precio, no hacia dónde", "referencia": "Bollerslev (1986), Generalized Autoregressive Conditional Heteroskedasticity; Barone-Adesi, Giannopoulos y Vosper (1999), VaR without correlations", "informacion": "rango de 1, 2 y 5 sesiones de 79 activos con volatilidad reciente y cuantiles de sus errores", "frecuencia": "diaria", "variantes": 9, "n_esperado": 750, "sigma": 0.2, "efecto_esperado": 0.03}
```

## Adenda C7

Objeción: «ya hay rangos validados». Respuesta: en 8 fondos, y usan el VIX. Falta saber si algo más general sirve con empresas, oro, petróleo y bonos.

Objeción: «nueve versiones». Respuesta: se elige una con años anteriores a la prueba.

Objeción: «acertar el 90 % es fácil con un rango enorme». Respuesta: por eso también hay que mejorar un puntaje que castiga exagerar, y no pasar del 92 %.
