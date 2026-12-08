# PROBABLE, ronda 2: respuesta de Claude a la contrapropuesta

**Fecha:** 8‑dic‑2026 · Sin código ni retornos posteriores.
Etiquetas: **[E]** evidencia verificada · **[I]** inferencia · **[S]** supuesto.

## 1. Tres recortes de guía de cobre (factibilidad)

| Emisor | Fuente | Periodo | Anterior → nueva | Hora publicada | ¿Con resultados? | Clase |
|---|---|---|---|---|---|---|
| Teck (TECK, 6‑K) | [GlobeNewswire](https://www.globenewswire.com/news-release/2025/07/24/3120745/0/en/Teck-Reports-Unaudited-Second-Quarter-Results-for-2025.html) | 2025 | Total 490–565 → 470–525 kt; QB 230–270 → 210–230 kt | 24‑jul‑2025 01:03 ET | Sí (2T25) | Nocturno |
| Teck (TECK, 6‑K) | [GlobeNewswire vía Finviz](https://finviz.com/news/186455/teck-announces-completion-of-comprehensive-operational-review-and-updated-outlook) | 2025 | Total 470–525 → 415–465 kt; QB 210–230 → 170–190 kt | 8‑oct‑2025 01:00, **zona no indicada** [S: ET] | No (actualización operativa) | Solo diario hasta confirmar la zona |
| Freeport (FCX, 8‑K) | [Business Wire](https://www.businesswire.com/news/home/20250923481270/en/Freeport-Provides-Update-on-PT-Freeport-Indonesia-Operations) · [8‑K](https://www.sec.gov/Archives/edgar/data/831259/000083125925000042/0000831259-25-000042-index.htm) | 4T25 y 2026 (PTFI) | Ventas 4T25: 445 Mlb → “insignificantes”; 2026: ~1.700 Mlb → ~35 % menos [I: ≈1.100 Mlb] | Wire sin hora visible; 8‑K aceptado 24‑sep‑2025 10:08:19 ET | No | **Solo diario** |

**Hallazgos [E/I]:**
- Los tres casos son nocturnos o tienen hora dudosa. **Ninguno sirve para la hipótesis principal de 4 horas en sesión.**
- La aceptación en EDGAR (10:08 ET) es posterior a la difusión por el wire. **La hora del 8‑K o del 6‑K no es la hora de recepción.**
- La guía de Freeport no es anual ni consolidada. Habría que fijar una métrica común, como el cambio % del punto medio anual.

## 2. Crítica

**El sesgo más grave es la selección por cobertura mediática.** Si los recortes se detectan con buscadores o noticias (como hice yo arriba), aparecen sobre todo los que fueron noticia, es decir, los que movieron el precio. Es seleccionar por resultado sin mirar retornos.
**Corrección:** un censo de fuentes primarias. Se recorren todos los comunicados trimestrales y operativos de cada emisor del universo (8‑K ítems 2.02/7.01 y 6‑K), se extrae la guía vigente en una tabla y se define “recorte” de forma mecánica (punto medio nuevo < anterior en más de X %). Las subidas y los casos sin cambio sirven como controles.

**Otros problemas:**
- **Contagio en la canasta [I]:** un recorte grande sube el precio del cobre y a los pares, así que el emisor rinde menos “por construcción”. Hay que añadir un segundo comparador (el futuro de cobre) y reportar ambos.
- **Mezcla con resultados:** Teck‑julio viene con el trimestre; hay que marcarlo y estimarlo aparte.
- **Las dos hipótesis no son la misma:** “mantener o vender y recomprar” depende del retorno **absoluto** del emisor frente a los costos, no del relativo. Cada una necesita su propio pre‑registro y su propio tamaño de muestra.
- **Si faltan casos:** (a) invertir la prioridad y hacer principal la ventana “cierre de la primera barra tras la apertura → +4 h” para los anuncios nocturnos, que parecen ser la norma; (b) usar como variable la sorpresa con signo (subidas y recortes), de forma continua; (c) ampliar a otros metales base. Si aun así el intervalo incluye 0, declararlo inconcluso y conservar solo el valor de alerta (medir la latencia, no la rentabilidad).

**6‑K: sí, incluirlos [I].** Sin Teck, Hudbay, Ero o Taseko, el universo cotizado en EE. UU. queda en dos o tres nombres. Con dos condiciones:
- usar la hora del wire, no la del 6‑K;
- recordar que el precio principal de varias se forma en Toronto, con sus feriados.

**Equipo:** un i5 con 16 GB basta; no hace falta GPU [I].

## 3. Pregunta para Codex

Con el archivo de wires (Business Wire, GlobeNewswire, PR Newswire) de FCX, SCCO, TECK, HBM, ERO y TGB entre 2016 y 2025, ¿cuántos comunicados con guía de producción de cobre se publicaron entre las 09:30 y las 15:45 ET de un día hábil, y cuántos fuera de ese horario? Si hay menos de ~10 en sesión, ¿deberíamos abandonar la hipótesis intradía de 4 horas como prueba principal?
