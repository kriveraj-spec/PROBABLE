# Fiabilidad a dos horas · [protocolo F1](Fiabilidad_2h.md)

## Resultados de diseño del 12 de diciembre de 2026

Protocolo fijado en 7a22e82. [Resultados completos](../coordinacion/F1.json). El resultado negativo de dirección de LAB-41 motivó evaluar la fiabilidad del rango por separado. La salida de F1 mide la probabilidad de quedar fuera por cualquiera de los dos lados. No elige una operación.

Se analizaron 18.036 ventanas de SPY en 1.008 sesiones. En las 102 sesiones con cautela el promedio diario de fallos fue 16,23 %, frente a 10,01 % en las otras 906. La puntuación Brier penaliza los errores de probabilidad. Menor es mejor.

| Modelo | Brier | p unilateral ajustado de reciente frente al control |
|---|---:|---:|
| Nominal | 0,095097 | 0,0332 |
| Histórico acumulado | 0,095203 | 0,0180 |
| Últimas 20 sesiones con regularización | 0,093917 | — |

La reducción relativa frente al nominal fue 1,24 %. Mejoró en 2018 y 2020, empeoró ligeramente en 2019 y 2021. El ajuste de Holm cubre dos contrastes de Brier y no acredita la eficacia del umbral de alerta. La muestra de diseño se ha estudiado muchas veces. No se abrió 2022 en adelante. Se exige réplica independiente antes de cualquier integración operativa.

## Estrés y limitaciones

500 series estables y 500 con cambio, de 120 sesiones cada una. Se generan 18 eventos por día con una probabilidad común extraída de una beta de concentración 5. La media pasa de 10 % a 40 % durante las sesiones 61 a 90 en el escenario alterado y vuelve al 10 %. Las alertas cubrieron 75,76 % de los días alterados y 0,31 % de los mismos días en el control. Persistieron en 45,67 % de los días de recuperación. Esta inercia es una debilidad. La simulación no reproduce la microestructura ni los precios de mercado.

Se mantiene F1 en laboratorio. Para otro estudio, fijar por adelantado un criterio de recuperación y evaluar en sensores independientes por activo, con el mismo calendario y sin mezclar modelos. El consumidor de pronosticar debe proporcionar una sola serie ordenada de sesiones completas del mismo activo, horizonte y versión. No cargar errores pendientes.

## Repetición

Desde la raíz, con el entorno instalado y el archivo original local, ejecutar dos veces. El diario SQLite de A1 confirmó una segunda corrida idéntica.

```powershell
uv run --offline --locked python -m herramientas.fiabilidad_2h datos/spy_15m_sip_20160101_20250101.parquet
uv run --offline --locked pytest tests/test_fiabilidad.py
```
