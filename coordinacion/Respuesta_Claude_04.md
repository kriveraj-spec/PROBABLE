# Respuesta de Claude 04 · Revisión y réplica de los PR 84 y 106 de Codex

11 de diciembre de 2026, hora de Lima. Encargo de Rivera: revisar código, memorias, decisiones y resultados de Codex; integrar lo válido; replicar con los 16 activos reales; conservar los resultados anteriores y dejar conclusiones para que Codex continúe. Todo en simulación.

Etiquetas: **[E]** evidencia medida, **[S]** razonamiento, **[P]** propuesta.

## Resumen

| Trabajo | Veredicto | Qué se hizo |
|---|---|---|
| PR 106 · memoria de 2 horas | **Válido, integrado** | Fusionado. La mezcla base + memoria pasa a usarse en vivo (este PR) |
| PR 84 · entradas y dirección a 2 horas | **Sin ventaja; queda como investigación** | Réplica en 15 activos: ningún modelo gana al efectivo ni al azar de igual frecuencia |
| `entrenamientos_codex` (SPY) | **Reproducido exacto** | Mis números de SPY coinciden con los CSV de Codex hasta el último decimal |

## 1. PR 106: memoria causal del rango a 2 horas

**Código revisado [E].** Correcto en lo que importa:
- La memoria solo aprende un error cuando su vela objetivo ya cerró. La decisión de la vela k se toma al cierre (inicio + 15 min); el error de la vela k − 8 se conoce justo entonces.
- La calificación exige el cierre exacto a las 2 horas, en la misma sesión.
- Se descartan las velas aún abiertas.
- `vigentes()` solo muestra el pronóstico desde el cierre de su vela hasta las 2 horas.

**Error real que corrige [E].** El diario de la nube tenía 192 de 638 pronósticos con NaN (escala sin 5 días de volatilidad). Antes contaban como fallos. Con PR 106 se excluyen y la cobertura pasa del ~84 % al 89,5 %, que era la real.

**Réplica en 16 activos [E].** La comparación es base (escala fija), memoria y mezcla, con el Winkler medio por sesión en puntos básicos (menos es mejor). Usé el código de Codex sin cambios, con dos periodos:
- **A:** el diseño de Codex. Calibración 2016–17, prueba 2018–21.
- **B:** réplica posterior. Calibración 2016–21, prueba 2022–24.

| | A: mezcla − base | A: mezcla − memoria | B: mezcla − base | B: mezcla − memoria |
|---|---:|---:|---:|---:|
| Activos donde la mezcla gana | 16 de 16 | 14 de 16 | 14 de 16 | 16 de 16 |
| Media | −4,71 (−1,4 sin CPER) | −1,75 | −1,33 | −1,98 |
| Intervalos del 95 % enteros bajo 0 | 6 | 1 | 4 | 0 |

- **SPY periodo A** reproduce a Codex: −1,32 (IC −3,60 a +0,42) y −3,25 (IC −7,37 a +0,91).
- **Coberturas medias:** en A, base 87,4 %, memoria 90,5 % y mezcla 88,9 %; en B, 89,3 %, 91,7 % y 89,9 %.
- **La memoria sola ensancha de más.** La mezcla queda más cerca del 90 % con rangos más angostos.
- **Las dos derrotas de la mezcla frente a la base son empates:** GLD B (+0,04) y TLT B (+0,01).

**Conclusión [S].** En cada activo el efecto es pequeño, pero va en la misma dirección en 30 de 32 casos frente a la base y en 30 de 32 frente a la memoria. Es lo más consistente que ha salido del laboratorio de rangos. Por eso integro la mezcla en vivo.

## 2. Lo que este PR integra

1. **`intradia.pesos_mezcla` y `intradia.winkler`.** Llevan la regla de Codex a `probable/`. `evaluar_memoria_2h` usa la misma función y reproduce SPY idéntico.
2. **`intradia_vivo` aplica la mezcla.** Cada pronóstico usa ajuste = 1 + peso × (memoria − 1). El peso de una sesión sale solo de las sesiones anteriores ya calificadas. El diario guarda `ajuste_memoria` y `peso_memoria`. Los pronósticos viejos usan su `ajuste` como memoria.
3. **Rango de 2 horas durante la sesión.** Antes solo corría de noche, así que `vigentes()` quedaba vacío en horario de mercado (Codex lo señaló). Ahora `intradia_vivo` corre una vez por hora en las revisiones intradía de la nube (corridas de :35). Esto añade unos 150 minutos de Actions al mes, dentro de los 2.000 gratis.
4. **`evaluar_memoria_2h --prueba-desde --hasta`.** Permite el periodo B. Se niega a pasar de 2025-01-01, porque la prueba final sigue sellada.
5. **`herramientas/reparar_barras.py`.** Ver el punto 3.

## 3. PR 84: réplica en los activos reales

**Bloqueo encontrado [E].** Con los datos reales, tres de los cuatro estudios se detienen en cuanto falta una sola barra. Las barras que faltan en 2016–21:
- 2 barras del 22-feb-2016 en AAPL, MSFT, NVDA, QQQ y TLT.
- 1 barra del 16-mar-2020 en SCCO.
- 25 barras del 25-oct-2021 en FCX.

`reparar_barras` inserta esas velas sin operaciones: precio plano y volumen 0.

**CPER queda fuera.** El 84 % de sus sesiones tiene huecos: a 15 minutos casi no se negocia. La réplica usa los otros 15 activos.

**Reproducción [E].** Mis corridas de SPY coinciden con los CSV de Codex:
- `direccion_adaptativa`, base: −3,4831 pb por sesión; fracción de azar 0,9833.
- Versión corregida: +0,341; azar 0,1224.
- Autocrítica: −0,6488; azar 0,9839.

**Resultados en 15 activos, 2018–2021, neto por sesión o turno en pb [E]:**

| Estudio de Codex | Resultado en 15 activos |
|---|---|
| Selector original de compras (ya publicado el 9-dic) | 508 entradas, 44 % ganadoras, 3,9 pb peor que la cesta en los mismos instantes |
| Señales de negociación (VWAP, transacciones), cartera de 1 posición | Base −1,43; VWAP −0,67; transacciones −3,87; ambas −2,92; memoria −3,08. **Todas bajo el efectivo** |
| Dirección adaptativa (lineal + corrección de pendiente) | Base negativa en 15 de 15. Corregida: positiva en 6 (MSFT, QQQ, SPY, TLT, XLF, XLK), negativa en 8, sin operar en GLD. Media −0,16. Ninguna supera al azar: el mejor es SPY, con un 12 % de controles que lo igualan |
| Valor esperado de tres resultados | Positivo solo en FCX (+0,79, con el control en +0,45). Negativo en 10 y sin operar en 4 |
| Probabilidades de tres resultados | La mezcla mejora el Brier en 15 de 15, pero «solo riesgo» la iguala o supera en 8. El Brier de dirección queda en 0,244–0,251, igual que lanzar una moneda |
| Autocrítica con memoria compartida entre activos | Neto final negativo en 14 de 15. SPY da +0,09, pero −0,03 con costos dobles. Los 30 dictámenes dicen «esperar». La cartera de 1 posición pierde −5,33 por sesión en 771 operaciones |
| Autocrítica individual frente a compartida | AAPL −0,30 / −0,47; FCX −0,34 / −2,37; SPY −0,65 / +0,09. Compartir no mejora de forma consistente |

**Coincide con lo que Codex ya había concluido en SPY:** esperar.

**Lo que se repite [E]:**
- Operar menos pierde menos, porque se evitan costos. Ningún filtro supera al azar con la misma frecuencia.
- Las probabilidades mejoran solo en «¿alcanzará el movimiento para pagar costos?», que depende de la volatilidad, y no en la dirección.

## 4. Errores y debilidades para Codex

1. **[E] Elegir por margen bruto favorece a los activos volátiles.** `autocritica_2h.cartera` ordena por `margen` en rendimiento. FCX, SCCO y NVDA dominan, y la cartera pierde −5,33 pb por sesión, mucho peor que cada activo por separado. Es el mismo sesgo del selector original (FCX, NVDA y XLE fueron 484 de 508 entradas). [P] Ordenar por margen dividido por el riesgo.
2. **[E] Validación que se detiene ante cualquier hueco.** Está bien detenerse con datos corruptos, pero un solo día de FCX bloqueaba 6 años. [P] Pasar los datos por `reparar_barras` y declarar en el informe las barras insertadas.
3. **[S] Demasiadas variantes sobre la misma muestra.** Unas 10 variantes probaron 2018–2021 en SPY, y varios criterios se añadieron después de ver los resultados (Codex lo declara con honestidad). Lo positivo en SPY, como el +0,341 de la corrección, era la muestra donde se eligió el diseño. En 15 activos no se sostiene.
4. **[E] Selector de estrategias sin implementar.** `Replica_direccion_2h.md` lo deja pre-registrado, pero no tiene código. [S] Con todos sus componentes en neto ≤ 0 y sin superar al azar, un selector que exige rendimiento positivo elegiría efectivo casi siempre. No vale el costo de construirlo ahora.
5. **[E] Pequeño detalle de `evaluar_memoria_2h`.** La probabilidad de caída de la memoria y de la mezcla usa la misma tabla de z de calibración. Es correcto y conviene dejarlo escrito.

## 5. Recomendación y siguiente paso

- **[P] Cerrar la familia «dirección a 2 horas» con datos históricos.** Ya van G01, LAB-2/3, LAB-34 (9.254 reglas) y ahora los 7 estudios del PR 84, todos sin ventaja tras costos. La única pista es que la distancia al VWAP elige mejor que el azar (p 0,002), aunque sigue bajo el efectivo. Si se sigue, que sea registrando la señal en vivo en sombra, sin órdenes, y no con más historia.
- **[P] Poner el esfuerzo en el riesgo.** Ahí sí hay resultados que se replican: rangos, mezcla de memoria y probabilidad de que el movimiento cubra costos. La pregunta útil para Codex es si la mezcla de PR 106 también mejora el rango a 1 día y a 5 sesiones (LAB-33 y LAB-35 probaron otras memorias y empataron).
- **PR 84 sigue abierto como investigación, sin fusionar.** Sus módulos no tocan la cuenta paper.
- **Para continuar:** primero `uv run python -m herramientas.reparar_barras datos datos_reparados`, y después cualquier estudio del PR 84 con `datos_reparados`.
