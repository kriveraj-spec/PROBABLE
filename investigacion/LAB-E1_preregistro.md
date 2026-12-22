# LAB-E1 · ¿La pista del informe de empleo aguanta en años que la mente nunca vio? (pre-registro)

Fecha: 2026-12-22 (Lima). Pedido de Rivera: «profundiza en la robustez de la pista de empleo y busca otras pistas
independientes, sin relajar el criterio estricto». Este archivo se sube a Git ANTES de descargar un solo precio de
2003–2015; la corrida va después en `.github/workflows/laboratorio.yml` (opción `labe1`).

## La pista

El experimentador de la mente encontró (diseño 2016–21 y verificación 2022–24, sin superar LORD++): comprar un índice
de acciones contra TLT al cierre de la sesión anterior al informe de empleo y salir al cierre del día del informe,
solo si el índice está sobre su media de 50 sesiones. Lo mostraron DIA, SPY e IWM (y DIA a 2 sesiones). Son activos
muy correlacionados: es UNA idea, no tres. 2016–2024 ya está gastado; 2025+ sigue sellado.

## Datos fuera de muestra (nunca vistos por la mente)

- Precios: CSV diarios de Stooq (ajustados), descargados en el runner; se usa 2003-01-01 a 2015-12-31. Stooq fue
  autorizado por Rivera el 8-dic-2026. Activos: SPY, DIA, QQQ, IWM, TLT y, para H3, SCCO.
- Fechas del informe: archivo histórico de la BLS (`calibraciones/empleo_2003_2015.json`, 155 fechas).
- Tramo evaluado: eventos de 2004-01-01 a 2015-12-31 con la salida dentro del tramo (2003 solo sirve para la media
  de 50 sesiones y la volatilidad).
- Costos: los mismos del experimentador (`herramientas/lab39.costo`), en las dos patas.

## Hipótesis y criterio (fijos)

- **H1 (principal):** cesta = media sobre SPY, DIA, QQQ e IWM (solo los que están sobre su media de 50 al cierre de
  entrada) de (retorno del índice − retorno de TLT − costos). Placebo: la misma cesta en cualquier sesión del tramo,
  20.000 sorteos de n días con reposición. PASA si n ≥ 40, media neta > 0, acierto ≥ acierto del placebo + 3 puntos
  y p < 0,01.
- **H2 (control del efecto viernes):** como casi todos los informes caen en viernes, el mismo placebo pero solo con
  viernes que NO son día de informe. La pista cuenta como robusta solo si pasan H1 **y** H2 (p < 0,05 contra los
  viernes, media > 0).
- **H3 (pista independiente, otra familia):** comprar SCCO contra SPY con la misma entrada y salida, solo si la
  volatilidad de 20 sesiones de SCCO está sobre su mediana histórica (mediana con datos desde 2003). Mismo criterio que
  H1 pero con p < 0,005 (Bonferroni: dos pistas).
- **Descriptivo (no cambia veredictos):** cada activo por separado, sin filtro, con tendencia bajista, IEF en vez de
  TLT, mantener 2 sesiones y año por año.

## Qué pasa con el resultado

Si H1 y H2 pasan, la pista sube a «candidata fuerte» para la sombra y para que Rivera decida (no entra sola al libro
paper ni cambia nada en vivo). Si no pasan, se registra como lección y la sombra sigue solo como seguimiento.
Nada de esto opera.
