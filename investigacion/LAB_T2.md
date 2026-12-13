# LAB-T2 · Liquidez de la Fed y la semana siguiente (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo (con la corrección de la revisión de Codex en el PR #157: fecha de publicación y serie WDTGAL, antes de ver datos) y `herramientas/labt2.py` se fusionan en `main` antes de descargar los datos. Corre en la nube (`laboratorio.yml`, opción `labt2`). Sale del [informe sobre traders](../coordinacion/Aprender_de_traders.md).

## Por qué

Stanley Druckenmiller (Duquesne, ~30 % anual sin años de pérdida según la prensa; no auditado públicamente) repite que «no son las ganancias de las empresas las que mueven al mercado en conjunto, es la Reserva Federal», y que mira la **liquidez**. Entre traders macro se popularizó desde 2021 la «liquidez neta de la Fed» = activos de la Fed − cuenta del Tesoro en la Fed − repos inversos. Es información que no sale del precio, gratuita (FRED) y con hora de publicación conocida (jueves 16:30 ET, informe H.4.1). La víspera de la Fed ya pasó (LAB-44), así que la idea tiene sentido en PROBABLE.

## Diseño fijo

- **Datos:** FRED `WALCL` (activos totales, miércoles), `WDTGAL` (cuenta del Tesoro, nivel del miércoles; no `WTREGEN`, que es promedio semanal), `RRPONTSYD` (repos inversos, diario, se toma el valor del miércoles). Cierres diarios SIP de SPY, QQQ, IWM, DIA y TLT, 2016–2024. 2025+ sellado.
- **Momento:** el dato del miércoles se publica el jueves a las 16:30 ET (el viernes si el jueves es feriado federal), después del cierre. Se entra al cierre de la **primera sesión posterior al día de publicación** y se sale 5 sesiones después. Así ni Viernes Santo ni Acción de Gracias adelantan la entrada. Nunca se usa el dato antes de publicarse.
- **H1:** las semanas que siguen a una **subida semanal de la liquidez neta** rinden más (promedio de los 4 índices) que las que siguen a una bajada.
- **H2:** lo mismo con los **activos totales de la Fed** (WALCL).
- **Prueba:** bootstrap de dos muestras de semanas (10.000 réplicas, semilla 20261213), unilateral, Holm sobre las 2.
- **Descriptivo:** diferencia por bloques 2016–19, 2020–21, 2022–24 y la misma diferencia en TLT.

## Adopción

Si pasa una: competidor congelado semanal en la liga (sube la semana tras liquidez al alza, paso si baja) y aviso en Situación, tras la congelación del vivo. Si no pasa: lección para el cerebro («la liquidez semanal no da la dirección de la semana siguiente»).

## Adenda C7

Objeción: «2020 (compras masivas de la Fed) puede dominar todo». Respuesta: se acepta el riesgo; por eso se exige que la diferencia tenga el mismo signo en los tres bloques para hablar de efecto estable, aunque la decisión formal sea la de Holm.

## Adenda de fuente (13-dic, antes de obtener ningún dato)

FRED no responde a los servidores de GitHub (dos corridas cortadas por tiempo de espera, sin datos leídos). Si FRED falla, `labt2.py` toma las mismas medidas del paquete completo del H.4.1 en el programa de descarga de la propia Reserva Federal (federalreserve.gov/datadownload), eligiendo por descripción el nivel del miércoles de activos totales, cuenta general del Tesoro y repos inversos. El archivo de resultados dice qué serie se usó. El diseño no cambia.
