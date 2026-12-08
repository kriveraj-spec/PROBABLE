# LAB-8 · Seguimiento de tendencia en muchos mercados (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-8` antes de calcular ningún rendimiento de estrategia. Fecha: 2026-12-08.

## Por qué

Rivera pidió generalizar: buscar las mejores operaciones en cualquier mercado líquido, sin nicho fijo y a horizontes largos.

- La señal con más respaldo fuera de muestra en la literatura es el **momentum de serie temporal**: comprar lo que subió en los últimos meses y vender en corto lo que bajó, en cada mercado por separado.
- Moskowitz, Ooi y Pedersen (2012) la documentaron en 58 futuros entre 1985 y 2009.
- Hurst, Ooi y Pedersen (2017) la encuentran en más de un siglo de datos.
- Se sabe que se debilitó después de 2010 (Huang et al. 2020 discuten incluso la evidencia original). Por eso aquí el diseño es una réplica y la validación es el periodo posterior a la publicación.

## Universo (16 mercados, fin de mes)

| Clase | Mercados | Fuente | Desde |
|---|---|---|---|
| Acciones | EE. UU.; desarrollados sin EE. UU.; Europa; Japón; Asia-Pacífico sin Japón | French (diario) | 1926 / 1990-07 |
| Divisas frente al dólar | JPY, GBP, CAD, CHF, AUD, SEK, NOK, NZD | FRED (diario) | 1971 |
| Materias primas | Petróleo WTI | FRED (diario) | 1986 |
| Bonos del Tesoro | 2 y 10 años, rendimiento total reconstruido desde la tasa | FRED (diario) | 1976 / 1962 |

- Los precios se toman a fin de mes desde datos diarios. Nunca se usan promedios mensuales, que inventan autocorrelación (Working 1960) y premiarían la tendencia de forma falsa.
- Todos los rendimientos son en exceso sobre la tasa libre de riesgo:
  - **acciones y bonos:** se resta la RF de French;
  - **divisas y petróleo:** se usa la variación al contado, que aproxima el exceso. Omite el diferencial de tasas en divisas y el roll de futuros en petróleo, y esa limitación se documenta.
- La auditoría de cobertura (sin rendimientos de estrategia) no encontró huecos en ningún mercado.
- Mercados disponibles por año: 10 en 1972, 12 en 1986 y 16 desde 1990.

## Estrategias (6 variantes, cerradas)

- **Señal al cierre del mes t:** signo del rendimiento acumulado de los últimos L meses.
- **Posición:** esa señal multiplicada por 10 % / volatilidad anual estimada con 24 meses, con un tope de 2 por mercado. La cartera promedia los mercados disponibles.
- Se cobra el rendimiento de t+1.

| Variante | L | Escalado por volatilidad |
|---|---|---|
| TSMOM_1 | 1 | sí |
| TSMOM_3 | 3 | sí |
| TSMOM_6 | 6 | sí |
| TSMOM_12 | 12 | sí |
| TSMOM_COMB | promedio de los signos de 1, 3, 6 y 12 | sí |
| TSMOM_12_IGUAL | 12 | no (±1) |

**Costo:** 0,10 % por cada unidad de peso que cambia. Es prudente para ETF líquidos, que es lo que Rivera podría operar en Alpaca, y unas 5 veces el costo en futuros.

## Periodos (por mes objetivo)

| Uso | Periodo |
|---|---|
| Diseño | 1975-01 a 2009-12 (420 meses; muestra de la publicación original) |
| Validación | 2010-01 a 2024-12 (180 meses; posterior a la publicación) |
| Prueba final | desde 2025: sellada |

## Criterios

- **Diseño:** rendimiento neto mensual de cada variante, con Reality Check max-t y SPA sobre las 6 variantes (remuestreo por mes, bloques de media 3, 2000 réplicas, semilla 20261208). Se pasa con p ajustado < 0,05.
- **Validación:** solo para las variantes que pasen el diseño y sin cambios. Prueba unilateral del rendimiento neto con p < 0,05/k.
- **Descriptivo, sin peso en la decisión:**
  - Sharpe anual;
  - caída máxima;
  - alfa y beta frente a una cartera pasiva siempre comprada con el mismo escalado;
  - resultado por clase de activo.

## Potencia

- Diseño: con un Sharpe neto de ≈ 0,6 en 35 años, el t esperado es ≈ 3,5 y la potencia es alta.
- Validación: si el Sharpe posterior a 2010 es ≈ 0,3, el t esperado en 15 años es ≈ 1,2 y la potencia queda en ≈ 0,3. Esa es la limitación principal y se registra así.
