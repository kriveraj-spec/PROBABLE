# LAB-4 · resultados del diseño

Protocolo: [LAB4.md](LAB4.md), etiqueta `LAB-4`. Periodo: operaciones con salida antes del 2022-01-01. La validación y la prueba final no se abrieron.

## Veredicto

**Ninguna de las 12 variantes pasa.** El mejor p ajustado es 0,67 (R_L1_N3), lejos del umbral de 0,05. No se abre la validación.

| Variante | Meses | Neto mensual o por operación | Exceso | t | p ajustado |
|---|---|---|---|---|---|
| R_L1_N3 | 58 | 1,71 % | +0,42 % | 0,92 | 0,67 |
| R_L3_N3 | 58 | 1,60 % | +0,31 % | 0,85 | 0,71 |
| C_cambio_mes | 71 | 0,41 % (4 sesiones) | +0,17 % | 0,80 | 0,74 |
| R_L1_N1 | 58 | 1,53 % | +0,24 % | 0,41 | 0,89 |
| R_L12_N3 | 58 | 1,34 % | +0,04 % | 0,14 | 0,95 |
| C_vispera | 48 | 0,02 % | −0,04 % | −0,24 | 0,98 |
| T_L6 | 64 | 0,87 % | −0,54 % | −1,22 | 1,00 |
| T_L12 | 58 | 0,88 % | −0,55 % | −1,30 | 1,00 |
| R_L6_N1 | 58 | 0,19 % | −1,10 % | −2,05 | 1,00 |

(Tabla completa con las 12 variantes en `salidas/lab4_diseno.md`, local.)

## Observaciones

1. **Los costos ya no son el problema.** En baja frecuencia el costo de ida y vuelta (≈ 0,03 %) es pequeño frente al rendimiento mensual. Si no hay ventaja, es porque la señal no la tiene en esta muestra, no por los costos.
2. **La rotación sigue a la tecnología.** Las variantes de 6 y 12 meses eligieron XLK y QQQ en la mayoría de los meses: en 2017–2021 la "fuerza relativa" fue casi lo mismo que "apostar por tecnología". El exceso sobre el promedio de los 10 no fue significativo, y con N = 1 el resultado depende mucho de unos pocos meses.
3. **La tendencia (T) quedó por debajo del rendimiento medio mensual** de cada ETF. Salir a efectivo tras caídas de 6 a 12 meses hizo perder los rebotes (2016, 2019 y 2020). Es coherente con la literatura: la tendencia protege en crisis largas, no en caídas cortas con rebote rápido.
4. **El cambio de mes es el efecto más estable entre activos**: exceso positivo en 8 de 10 ETF (el mayor, XLE +0,62 %), pero con t = 0,80 no se distingue del azar. Es el candidato más razonable para una prueba futura con más datos (por ejemplo, datos diarios desde 1993, que no tienen barras de 15 minutos pero sí aperturas).
5. **La víspera de festivo no aparece** en estos ETF y años.

## Debilidades

- **Potencia baja:** 58 meses de rotación solo detectan ventajas de ≈ 1 % mensual. Un resultado nulo no descarta efectos pequeños.
- Los precios ajustados por dividendos usan factores conocidos al descargar. No afecta las señales (rendimientos), pero los niveles anteriores no son los que se veían en tiempo real.
- El costo cobra ida y vuelta completa cada mes aunque el ETF se repita: sesgo conservador de ≈ 0,03 % mensual en rotación, irrelevante para el veredicto.
- Rotación y tendencia comparten meses, así que no son pruebas independientes. El Reality Check ya lo tiene en cuenta.

## Decisión

- LAB-4 cerrado en diseño, sin abrir la validación.
- Lección para la memoria compartida: con 10 ETF y 6 años, solo se pueden detectar efectos grandes. **El siguiente avance no es otra tanda de reglas, sino más datos** (diarios de largo plazo) y el "cerebro" que acumula la evidencia entre tandas.
