# LAB-T3 · Extremos del informe COT y la semana siguiente (protocolo)

Autor: Claude. Fecha: 2026-12-14. Pre-registro: este archivo y `herramientas/labt3.py` se fusionan en `main` antes de descargar los datos. Corre en la nube (`laboratorio.yml`, opción `labt3`). Sale del [informe sobre traders](../coordinacion/Aprender_de_traders.md).

## Por qué

Larry Williams (récord en el campeonato de 1987; cifras no auditadas) y Stephen Briese popularizaron el **índice COT**: dónde está hoy la posición neta de un grupo de operadores de futuros frente a su rango de los últimos 3 años. Leen los extremos al revés: cuando los especuladores están muy comprados, queda poca gente para comprar. El informe COT de la CFTC es gratuito, semanal y con hora de publicación conocida. Es información que no sale del precio. La evidencia académica es mixta (Wang 2003 encuentra lo contrario para coberturistas y especuladores en algunos mercados), así que se prueba.

## Diseño fijo

- **Datos:** informes COT históricos de la CFTC 2012–2024 (los 3 primeros años solo arman el índice). Cierres diarios SIP de SPY, TLT y GLD, 2016–2024. 2025+ sellado.
- **Grupos:** fondos apalancados (informe de futuros financieros) en el E-mini S&P 500 (código 13874A) → SPY; fondos apalancados en el bono del Tesoro a 30 años (020601) → TLT; gestores de dinero (informe desagregado) en el oro de COMEX (088691) → GLD.
- **Índice COT:** (neto − mínimo de 156 semanas) / (máximo − mínimo) × 100.
- **Momento:** la posición es del martes y se publica el viernes a las 15:30 ET. Se entra al cierre de la primera sesión después de ese viernes y se sale 5 sesiones después.
- **Hipótesis (una por activo):** la semana que sigue a un índice ≤ 10 (especuladores muy cortos) rinde **más** que la que sigue a un índice ≥ 90 (muy largos).
- **Prueba:** bootstrap de dos muestras (10.000 réplicas, semilla 20261213), unilateral, Holm sobre las 3.
- **Descriptivo:** correlación del índice con la semana siguiente, todas las semanas.

## Adopción

Si pasa alguna: se suma a `calibraciones/senales_validadas.json` como señal semanal del decisor integral y, tras la congelación, como libro paper de posición (L45: un solo costo por semana). Si no: lección para el cerebro.
