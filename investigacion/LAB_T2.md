# LAB-T2 · Liquidez de la Fed y la semana siguiente (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/labt2.py` se fusionan en `main` antes de descargar los datos. Corre en la nube (`laboratorio.yml`, opción `labt2`). Sale del [informe sobre traders](../coordinacion/Aprender_de_traders.md).

## Por qué

Stanley Druckenmiller (Duquesne, ~30 % anual sin años de pérdida según la prensa; no auditado públicamente) repite que «no son las ganancias de las empresas las que mueven al mercado en conjunto, es la Reserva Federal», y que mira la **liquidez**. Entre traders macro se popularizó desde 2021 la «liquidez neta de la Fed» = activos de la Fed − cuenta del Tesoro en la Fed − repos inversos. Es información que no sale del precio, gratuita (FRED) y con hora de publicación conocida (jueves 16:30 ET, informe H.4.1). La víspera de la Fed ya pasó (LAB-44), así que la idea tiene sentido en PROBABLE.

## Diseño fijo

- **Datos:** FRED `WALCL` (activos totales, miércoles), `WTREGEN` (cuenta del Tesoro, miércoles), `RRPONTSYD` (repos inversos, diario, se toma el valor del miércoles). Cierres diarios SIP de SPY, QQQ, IWM, DIA y TLT, 2016–2024. 2025+ sellado.
- **Momento:** el dato del miércoles se publica el jueves tras el cierre. Se entra al cierre del viernes siguiente y se sale al cierre del viernes de la semana después (si el viernes es feriado, la sesión anterior). Nunca se usa el dato antes de publicarse.
- **H1:** las semanas que siguen a una **subida semanal de la liquidez neta** rinden más (promedio de los 4 índices) que las que siguen a una bajada.
- **H2:** lo mismo con los **activos totales de la Fed** (WALCL).
- **Prueba:** bootstrap de dos muestras de semanas (10.000 réplicas, semilla 20261213), unilateral, Holm sobre las 2.
- **Descriptivo:** diferencia por bloques 2016–19, 2020–21, 2022–24 y la misma diferencia en TLT.

## Adopción

Si pasa una: competidor congelado semanal en la liga (sube la semana tras liquidez al alza, paso si baja) y aviso en Situación, tras la congelación del vivo. Si no pasa: lección para el cerebro («la liquidez semanal no da la dirección de la semana siguiente»).

## Adenda C7

Objeción: «2020 (compras masivas de la Fed) puede dominar todo». Respuesta: se acepta el riesgo; por eso se exige que la diferencia tenga el mismo signo en los tres bloques para hablar de efecto estable, aunque la decisión formal sea la de Holm.
