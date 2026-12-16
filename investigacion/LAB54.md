# LAB-54 · Autoaprendiz: un modelo propio que siempre da dirección y aprende de cada error (protocolo)

Autor: Claude. Fecha: 2026-12-16. Pedido de Rivera (16-dic): «que nuestro modelo también se vaya desarrollando y aprendiendo de sus errores, respecto a los gráficos, el volumen de los precios… en sí todo», «que participe en las interacciones del día a día aprendiendo» y «direccionando, no solo esperando». Pre-registro: este archivo, `probable/velas.py`, `probable/autoaprendiz.py` y `herramientas/lab54.py` se fusionan en `main` antes de la corrida (`laboratorio.yml`, opción `lab54`).

## Por qué

Hasta hoy, las reglas propias de la liga (integral, rincones, noticias, subastas) casi nunca apuestan: esperan porque no ven ventaja. Así el modelo no acumula errores de los que aprender. LAB-41 probó un árbol de gradiente con 18 rasgos de precio (AUC 0,503), pero **sin volumen ni forma de las velas**, y entrenado una sola vez. Aquí se prueba lo que faltaba:

1. **Rasgos de gráfico y volumen**: cuerpo y mechas de la última vela y de la última hora, volumen de la vela y del día frente a lo normal de esa misma hora, presión compradora/vendedora pesada por volumen, tamaño de la vela frente a lo normal, tamaño medio de cada operación y la vela «confirmada por volumen».
2. **Aprendizaje continuo**: el modelo corrige sus pesos cada vez que vence una ventana, en orden de reloj, en vez de entrenarse una vez y quedarse fijo. Si el mercado cambia de régimen, se adapta solo.

## Diseño fijo

- **Datos:** SIP 15 min 2016–2024 de los 16 activos del laboratorio (SPY QQQ IWM DIA XLE XLF XLK XLV TLT GLD CPER FCX SCCO NVDA AAPL MSFT); 2025+ sellado.
- **Decisiones:** al cierre de las velas que terminan a :15 y :45 de Nueva York (franjas 2, 4, …, 16: decisiones a las 10:15, 10:45, 11:15, …, 13:45). Son las que la nube ya tiene en sus corridas de :35 y :05, por el retraso de 15–20 min del SIP gratuito. Objetivo: rendimiento de las 8 velas siguientes (2 h).
- **Rasgos (29):** 6 de precio (`r1 r4 ap gap pos dvwap`), 10 de vela y volumen (`cuerpo mecha_sup mecha_inf cuerpo4 vrel vrel_dia flujo rango tamano cuerpo_x_vol`), 3 de mercado (`spy_ap amplitud rel_spy`), 7 de hora del día, `fed` (día FOMC antes del anuncio) y `noticias` (0 en el laboratorio; en vivo, puntaje de noticias leídas antes de decidir). Escalas con las 20 sesiones previas (mínimo 3). Definición exacta en `probable/velas.py`.
- **Modelo:** regresión logística en línea común a los 16 activos. Normalización en línea, paso 0,01, L2 1e-4, prior P(sube) = 0,52. Una ventana enseña solo cuando vence; una decisión usa solo lo aprendido antes (`probable/autoaprendiz.py`). Sin búsqueda de hiperparámetros.
- **Comparadores:** (a) **solo precios**, el mismo aprendiz con los 6 rasgos de precio, mercado y contexto, sin vela ni volumen; (b) **solo tasa base**, el aprendiz sin rasgos (aprende cuántas veces sube).
- **Evaluación:** el aprendiz recorre 2016–2024 una sola vez. Cada predicción se hace antes de ver su resultado. Se juzga solo **2022–2024**: 2016–2021 sirven de calentamiento, y en 2022–2024 el modelo sigue aprendiendo como lo haría en vivo.
- **Hipótesis** (bootstrap por bloques de días, semilla 54, unilateral, Holm al 5 % sobre las tres):
  - **H1 (dirección rentable):** votando SIEMPRE (sube si p ≥ 0,5), el rendimiento firmado menos costo > 0 **y** por encima de comprar siempre en las mismas ventanas. Ambas condiciones tienen que cumplirse.
  - **H2 (aprende algo real):** su pérdida logarítmica es menor que la de «solo tasa base».
  - **H3 (gráficos y volumen suman):** su pérdida logarítmica es menor que la de «solo precios».
- **Descriptivo:** AUC, Brier, acierto por nivel de confianza, por año y por activo, y los pesos aprendidos al final, en palabras.

## Adopción

Pase o no, el aprendiz **entra a la liga en vivo** como `autoaprendiz-v1`, porque Rivera pidió que el modelo participe a diario y aprenda de sus errores. Arranca con los pesos aprendidos hasta 2024 (`calibraciones/lab54_autoaprendiz.json`). La nube lo corre en cada corrida de :05 y :35. Sigue aprendiendo con cada ventana que vence y guarda sus votos con la hora (`salidas/apuestas_autoaprendiz.jsonl`). Explica sus errores por tipo en `coordinacion/Autoaprendiz.md`.

**No opera la cuenta paper.** Sus apuestas son de aprendizaje. Solo podría pasar a un libro paper si cumple el criterio de la liga: al menos 40 sesiones y 200 apuestas, neto > 0 y por encima de la deriva, con p < 0,05. Además, la revisión tiene que ser pre-registrada. Si H1 falla aquí, el vivo se lee con esa advertencia: sin ventaja demostrada en el pasado.

Una versión v2 (otros rasgos u otro paso) solo puede salir de un protocolo nuevo, nunca de retocar v1 al ver la liga.

## Adenda C7

Objeción: «LAB-49 ya probó aprendices en línea (logístico, Hedge) y solo aprendieron la deriva». Respuesta: se acepta. LAB-49 usó 12 rasgos de precio y calendario, sin volumen ni velas. H3 aísla justo lo nuevo. Si H3 falla, la lección se suma a L-LAB49: el aprendizaje en línea con datos públicos de 15 min no encuentra dirección.

Objeción: «LAB-41 ya dio AUC 0,503 con 18 rasgos; otro modelo con los mismos precios es buscar en el mismo pozo». Respuesta: se acepta el riesgo. Lo nuevo son el volumen, la forma de las velas y el aprendizaje continuo. H3 mide si aportan algo por encima de los precios. Se espera un fallo de H1 (el costo de votar siempre es ~2–3 pb por ventana). El valor principal es el aprendiz en vivo y su diagnóstico de errores.

Objeción: «Votar siempre garantiza pagar costos en ventanas sin señal». Respuesta: se acepta. Es un pedido explícito de Rivera para entrenar, y las apuestas no tocan la cuenta paper. Por eso H1 exige superar a la deriva y al costo a la vez.
