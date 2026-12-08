# LAB-6 · Confirmación de la ventana ancha de cambio de mes (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-6` antes de calcular rendimientos con estos datos. Fecha: 2026-12-08.

## Hipótesis única

En [LAB-5](LAB5_resultados.md), la ventana **TOM_-4_+3** (desde el cierre de la sesión −5 hasta el cierre de la +3 del mes nuevo, 7 sesiones) rindió +0,37 % sobre una ventana normal en 2006–2015 y 2022–2024, en EE. UU. (t = 1,73). Esa variante se eligió **después de ver** la validación de LAB-5, así que LAB-5 cuenta como su diseño. LAB-6 es su validación con datos que no participaron en esa elección. La ventana, el costo y la definición del exceso no cambian.

## Datos

1. **Internacional** (biblioteca de French, Bloomberg, USD): rendimiento total diario (Mkt-RF + RF) de Developed_ex_US, Europe, Japan y Asia_Pacific_ex_Japan. Se usan sus propias sesiones.
2. **ETF reales** (Stooq, descargados a mano por Rivera, ajustados):
   - SPY, QQQ, IWM, DIA, XLF, XLK, XLE y XLV.
   - TLT y GLD sirven de **placebo**: el mecanismo (flujos de pagos hacia acciones) no debería moverlos.
   - Auditoría contra Alpaca en 2016–2024: correlación de rendimientos ≥ 0,998, salvo XLF (0,964). La diferencia de XLF se debe a la escisión de XLRE el 2016-09-19, que cae fuera de los periodos de LAB-6.
3. Todo lo posterior al 2024-12-31 se descarta al leer.

## Periodos

| Fuente | Validación | Descriptivo |
|---|---|---|
| Internacional | 2006-01 a 2024-12 (posterior a la muestra de McConnell y Xu, que llegó a 2005) | 1990-07 a 2005-12 |
| ETF | 2005-03 a 2015-12 y 2022-01 a 2024-12 | 2016–2021 (visto en LAB-4) |

## Criterios (los dos deben cumplirse)

1. **Principal, independencia geográfica:** exceso medio de Developed_ex_US > 0 con p unilateral < 0,05 (bootstrap por bloques de media 3 meses, 2000 réplicas, semilla 20261208).
2. **Operatividad:** exceso medio neto de los 8 ETF de acciones, agrupado por mes, > 0 con p unilateral < 0,05. Usa los costos de cada ETF.
   - Advertencia: este tramo coincide en fechas con la validación de LAB-5 en EE. UU. No es independiente; solo muestra si el efecto sobrevive en instrumentos operables.

Descriptivo (no decide): Europa, Japón y Asia-Pacífico por separado, el placebo TLT/GLD y el exceso por ETF.

## Potencia

- **Internacional:** 228 meses, σ ≈ 2,5 % por ventana, error estándar ≈ 0,17 %. Si el efecto real es la mitad del observado en LAB-5 (≈ 0,18 %, por regresión a la media), la potencia es ≈ 0,3; si es igual (0,37 %), ≈ 0,8.
- Por eso el cerebro registrará el t completo y no solo el aprobado o reprobado.

## Qué pasa después

- **Si se cumplen los dos criterios:** se redacta el protocolo de prueba final con los ETF desde 2025, con el umbral del cerebro (p < 0,0304), y se consulta a Rivera antes de abrirlo.
- **Si no:** la hipótesis queda descartada y la familia TOM se cierra.
