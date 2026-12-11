# Réplica de carteras de dos horas

Activos incluidos en la simulación — SPY.
Activos pendientes — AAPL, CPER, DIA, FCX, GLD, IWM, MSFT, NVDA, QQQ, SCCO, TLT, XLE, XLF, XLK, XLV.
Evaluación de 2018 a 2021 sobre 1008 sesiones. Una posición simultánea.
Los promedios incluyen el efectivo. Los importes se expresan en puntos básicos sobre nominal fijo.

| Cartera | Operaciones | Meses activos | Neto/sesión | Costo doble/sesión | Sin mejor mes/sesión | Caída máxima |
|---|---:|---:|---:|---:|---:|---:|
| lineal | 5 | 1 | 0.3415 | 0.2822 | 0.0000 | 17.3037 |
| individual | 16 | 6 | -0.6487 | -0.8174 | -0.6924 | 697.9187 |
| individual_base | 463 | 41 | -4.3293 | -9.2375 | -4.5675 | 4399.7048 |
| selector | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| efectivo | 0 | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

Con un solo activo queda pendiente medir el efecto de compartir experiencias.
El selector asignó una estrategia en 0 sesiones. Hubo 126 de calentamiento, 34 con actividad insuficiente y 848 sin ventaja reciente.

## Revisión posterior de las esperas

En 882 jornadas de espera después del calentamiento, los resultados netos de las demás estrategias se distribuyeron así.

- Solo pérdidas o efectivo, con alguna pérdida en 171 jornadas.
- Solo ganancias o efectivo, con alguna ganancia en 120 jornadas.
- Ganancias y pérdidas simultáneas en 4 jornadas.
- Ninguna variación en 587 jornadas.

Estas cifras describen alternativas conocidas al cierre. Contar una oportunidad omitida no implica que se pudiera anticipar la dirección.

Las variantes con sufijo `_base` mantienen las dos horas y omiten el filtro de autocrítica.
El selector permanece en efectivo durante las primeras 126 sesiones de evaluación.
El archivo JSON adjunto permite cotejar las huellas, versiones y resultados de la réplica.
