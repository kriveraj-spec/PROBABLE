# LAB-41 · resultados

Generado por `herramientas/lab41.py` con el protocolo de la etiqueta `LAB-41`.

Decisiones: entrenamiento 73135, validación 37243, prueba 55745. Umbral de confianza |p − 0,5| ≥ 0.1634 (10 % más seguro en validación).

- AUC en todas las decisiones: validación 0.5066, prueba 0.5028.
- **H1 (neto > 0):** -1.90 pb por fecha, IC 90 % -5.79 a +1.97, p 0.7917, 376 fechas.
- **H1b (mejor que comprar siempre en las mismas ventanas):** +0.90 pb por fecha, p 0.2687.
- **Veredicto: no pasa.**
- Control al azar con la misma proporción de compras: -0.83 pb bruto por operación.

## Operaciones elegidas

| Grupo | Operaciones | Acierto | Subió | Compras | Bruto (pb) | Neto (pb) |
|---|---|---|---|---|---|---|
| Validación 2020–21 | 3725 | 52.2 % | 51.8 % | 91 % | +0.95 | -2.99 |
| Prueba 2022–24 | 4014 | 52.3 % | 52.4 % | 90 % | +0.47 | -3.44 |
| 2022 | 2473 | 52.3 % | 50.7 % | 91 % | +0.32 | -3.63 |
| 2023 | 878 | 53.2 % | 58.3 % | 82 % | +1.05 | -2.87 |
| 2024 | 663 | 51.4 % | 50.7 % | 94 % | +0.28 | -3.52 |

## Prueba por franja de decisión

| Grupo | Operaciones | Acierto | Subió | Compras | Bruto (pb) | Neto (pb) |
|---|---|---|---|---|---|---|
| franja 1 | 287 | 58.5 % | 50.2 % | 86 % | +7.64 | +3.88 |
| franja 5 | 720 | 52.4 % | 51.1 % | 90 % | -2.26 | -6.16 |
| franja 9 | 850 | 50.9 % | 50.7 % | 89 % | -1.69 | -5.57 |
| franja 13 | 908 | 51.7 % | 55.2 % | 87 % | +1.65 | -2.29 |
| franja 17 | 1249 | 52.4 % | 52.8 % | 92 % | +1.01 | -2.95 |

## Prueba por activo

| Grupo | Operaciones | Acierto | Subió | Compras | Bruto (pb) | Neto (pb) |
|---|---|---|---|---|---|---|
| AAPL | 327 | 54.4 % | 51.4 % | 92 % | +1.32 | -4.68 |
| DIA | 294 | 53.7 % | 54.1 % | 91 % | -0.37 | -2.97 |
| FCX | 156 | 44.2 % | 46.8 % | 74 % | -4.85 | -10.85 |
| GLD | 103 | 50.5 % | 48.5 % | 98 % | -4.00 | -6.66 |
| IWM | 317 | 49.5 % | 53.3 % | 91 % | -2.58 | -5.22 |
| MSFT | 310 | 56.8 % | 56.8 % | 90 % | +7.93 | +1.93 |
| NVDA | 253 | 51.8 % | 53.8 % | 83 % | +1.01 | -4.99 |
| QQQ | 433 | 53.3 % | 51.3 % | 90 % | -0.98 | -3.54 |
| SCCO | 228 | 50.9 % | 49.6 % | 92 % | +1.61 | -4.39 |
| SPY | 397 | 50.1 % | 52.4 % | 89 % | -2.24 | -4.60 |
| TLT | 125 | 49.6 % | 46.4 % | 94 % | -5.45 | -8.27 |
| XLE | 125 | 52.0 % | 52.0 % | 89 % | +5.27 | +1.81 |
| XLF | 230 | 50.4 % | 52.6 % | 90 % | -4.26 | -9.40 |
| XLK | 444 | 55.4 % | 53.4 % | 90 % | +3.76 | +0.66 |
| XLV | 272 | 53.3 % | 54.4 % | 90 % | +4.12 | +1.16 |

## Rasgos más útiles en validación (caída de AUC al permutar)

| Rasgo | Caída de AUC |
|---|---|
| spy_ap | +0.0048 |
| gap | +0.0046 |
| activo_id | +0.0035 |
| r5d | +0.0015 |
| zdia | +0.0014 |
| r4 | +0.0008 |
| franja | +0.0007 |
| rel_spy | +0.0006 |
## Lectura

- **Veredicto: no pasa.** Con 18 rasgos de 15 activos el modelo casi no distingue subidas de bajadas a 2 horas: AUC 0,507 en validación y 0,503 en prueba (0,5 es una moneda).
- **Su «confianza alta» es la deriva alcista.** El 90 % de sus operaciones seguras son compras. Acierta el 52,3 %, lo mismo que la tasa de subidas de esas ventanas (52,4 %). Frente a comprar siempre aporta +0,9 pb (p 0,27), y después de costos pierde 3,4 pb por operación.
- **Lo que más usa:** el movimiento de SPY desde la apertura, el salto de la noche y la identidad del activo. Ninguno mueve el AUC más de 0,005.
- **La franja de las 10:00 (franja 1) gana +3,9 pb netos en prueba.** Es una de 5 franjas, no estaba pre-registrada como hipótesis y tiene 287 operaciones. No se adopta. Queda anotada como posible pregunta futura, solo con datos en vivo.
- **Conclusión para dirección:** abstenerse no ayuda si el modelo no sabe nada en ningún subconjunto. Con precios públicos de 15 minutos, la dirección a 2 horas de activos líquidos no se puede predecir mejor que con la deriva. Esto ya se confirmó con reglas (LAB-34), redes (LAB-11) y ahora con predicción selectiva y rasgos de todo el mercado.
