# LAB-4 · Baja frecuencia con información nueva (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-4` antes de calcular cualquier rendimiento de estas variantes. Fecha: 2026-12-08.

## Motivación

G01, LAB-1 y LAB-2/3 solo usaban el precio pasado del propio activo y operaban a diario o intradía. Ninguno superó los costos (≈ 0,025 % de ida y vuelta). LAB-4 cambia dos cosas a la vez:

- **Información nueva:** compara activos entre sí (fuerza relativa), usa la tendencia de largo plazo y usa el calendario.
- **Baja frecuencia:** operaciones mensuales o de pocos días, para que el costo pese mucho menos.

Las tres familias tienen respaldo en la literatura:
- momentum transversal y de serie temporal: Jegadeesh y Titman 1993; Moskowitz, Ooi y Pedersen 2012;
- cambio de mes: Lakonishok y Smidt 1988;
- víspera de festivo: Ariel 1990.

## Datos y periodos

- Barras SIP de 15 minutos ajustadas (`Adjustment.ALL`, dividendos y divisiones) de SPY, QQQ, IWM, DIA, XLF, XLK, XLE, XLV, TLT y GLD.
- Se agregan a una apertura y un cierre por sesión con `laboratorio.diario`.
- **Diseño:** operaciones con salida antes del 2022-01-01. **Validación:** 2022–2024, solo para las variantes que pasen el diseño. **Prueba final** desde 2025-01-02: no se toca.
- Las operaciones que empiezan en diseño y terminan en validación se descartan.

## Ejecución común

- La señal usa solo cierres hasta la última sesión del mes (o la sesión indicada).
- La entrada es en la **apertura** de la sesión siguiente y la salida en la apertura indicada.
- Costo por lado: `costo_lado(activo)` = mitad del p90 del diferencial SIP + 0,5 pb, igual que en LAB-1. Se cobra ida y vuelta completa en cada operación, aunque se repita el activo el mes siguiente (supuesto conservador).

## Variantes (12)

| Nombre | Familia | Señal | Posición | Exceso por operación (x) |
|---|---|---|---|---|
| R_L1_N1, R_L1_N3 | Rotación | Rendimiento de los últimos 1 mes (21 sesiones) | Los N ETF de mayor rendimiento, igual peso, un mes | neto de la cartera − rendimiento bruto igual ponderado de los 10 en el mismo mes |
| R_L3_N1, R_L3_N3 | Rotación | 3 meses (63 sesiones) | Ídem | Ídem |
| R_L6_N1, R_L6_N3 | Rotación | 6 meses (126 sesiones) | Ídem | Ídem |
| R_L12_N1, R_L12_N3 | Rotación | 12 meses (252 sesiones) | Ídem | Ídem |
| T_L6 | Tendencia | Rendimiento de 6 meses > 0 | El ETF, un mes; si no, efectivo | neto − rendimiento bruto mensual medio de ese ETF en diseño |
| T_L12 | Tendencia | Rendimiento de 12 meses > 0 | Ídem | Ídem |
| C_cambio_mes | Calendario | Última sesión del mes | Cada ETF, de la apertura de la última sesión a la apertura de la 4.ª sesión del mes siguiente (4 sesiones) | neto − rendimiento bruto medio de todas las ventanas de 4 sesiones de ese ETF en diseño |
| C_vispera | Calendario | Sesión anterior a un festivo NYSE entre semana | Cada ETF, de la apertura de esa sesión a la apertura de la siguiente | neto − rendimiento bruto medio de 1 sesión de ese ETF en diseño |

Todas las variantes de rotación empiezan en el mismo mes (el primero con 12 meses de historia), para que las 8 usen la misma muestra.

## Contraste

- Reality Check max-t (`laboratorio.bootstrap_max_t`) sobre las 12 variantes juntas.
- La unidad de remuestreo es el **mes** de entrada. Bloques estacionarios de media 3 meses, 2000 réplicas, semilla 20261208.
- **Criterio para abrir la validación** de una variante: p ajustado < 0,05 y exceso neto medio > 0.
- **Criterio en validación:** exceso medio > 0 con p bruto unilateral < 0,05, sobre la misma variante sin cambios.
- Ninguna variante pasa a vigilancia en vivo simulada sin la prueba final y la decisión de Rivera.

## Potencia (advertencia previa)

El diseño tiene unos 60 meses para rotación y unos 70 para tendencia y cambio de mes; la víspera de festivo tiene unas 50 ocasiones. Con esa muestra solo se detectan ventajas grandes (del orden de 1 % mensual en rotación). Un resultado nulo **no** prueba que el efecto no exista; solo que no es grande en estos ETF y años.

## Qué no se hará

- No se cambiarán plazos, N ni ventanas después de ver los resultados de diseño. Cualquier cambio sería LAB-5, con un protocolo nuevo.
- No se combinarán señales en esta tanda.
