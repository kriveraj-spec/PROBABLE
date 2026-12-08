# PROBABLE: revisión independiente de Claude

**Fecha:** 7 de diciembre de 2026 · **Rol:** revisor cuantitativo escéptico · **Alcance:** sin código, sin cuentas, sin operaciones.
Etiquetas: **[E]** evidencia verificada hoy en la fuente · **[I]** inferencia mía · **[S]** supuesto que falta validar.

---

## Parte A. Revisión (5 puntos, por orden de impacto)

### 1. Muestra, fugas y sesgos
**[I]** Si el retorno anormal a 4 h (emisor frente a COPX sin el emisor) tiene una desviación de ~1,2 %, detectar un efecto de 0,5 % con 80 % de potencia exige **~45 eventos independientes**, y uno de 0,25 % exige **~180**. Con 20 comparaciones (5 modelos × 2 horizontes × noche/sesión), el umbral sube.
**[S] Faltan:** la desviación real, el costo ida y vuelta, cuántos eventos caen en sesión y qué cuenta como evento independiente (Grasberg tuvo varios comunicados, pero es **un** episodio).
**[E/I] La trampa central:** la fuerza mayor de Grasberg se anunció el 23–24 sep 2025 y FCX cayó ~15–17 % en la apertura [5][6]. Si los eventos salen fuera de horario, el movimiento queda en el hueco de apertura, que no se puede operar. La pregunta real es si queda **deriva posterior**.
**Fugas:**
- La fecha de publicación no es la de recepción; hace falta la hora al minuto.
- COPX contiene FCX y SCCO, así que hay que excluirlos con la composición histórica de cada fecha (sesgo de supervivencia).
- Selección: el nicho se eligió porque Grasberg se recuerda.
- **Contaminación del LLM:** el modelo conoce desenlaces posteriores. Hay que clasificar los eventos de forma mecánica (palabras clave, ítems 8‑K) o usar el LLM solo después de su fecha de corte.

**Alternativa falsable:** una sola clase de evento (recortes de guía de producción) en ~30–50 mineras de EE. UU., con una hipótesis pre‑registrada: “desde la barra +1, el retorno anormal medio a 4 h, neto de 2× costos, es > 0”. Si el intervalo de confianza incluye 0, se descarta.

### 2. IEX frente a NBBO, elegibilidad y costos
- **[E]** El paper de Alpaca llena contra el **NBBO**, simula parciales aleatorios el 10 % de las veces y **no** simula impacto, latencia, cola de límites, mejora de precio, tasas regulatorias ni dividendos [3].
- **[E]** Las cuentas solo‑paper reciben datos IEX. El plan Basic da IEX en tiempo real y SIP histórico salvo los últimos 15 minutos. El SIP completo cuesta US$99 al mes [4].
- **[I]** Las señales salen de IEX (una fracción del volumen) y se ejecutan contra el NBBO, así que el paper sale **optimista**. Mitigación gratis: investigar con SIP histórico.
- **[E]** Cualquiera puede abrir una cuenta paper. **Una cuenta real desde Perú no está confirmada**: la página de países remite a soporte [7]. **[S]** Pendiente.
- **[E]** IBKR Lite es solo para residentes de EE. UU. IBKR Pro Tiered cobra US$0,0035 por acción con un **mínimo de US$0,35 por orden**, y Fixed un mínimo de US$1, con tope del 1 % del valor [8].
- **[I]** Los datos con licencia personal no se pueden redistribuir. Comercializar exige una licencia de datos y verificar si dar “qué hacer” a terceros requiere autorización de la SMV **[S]**.

### 3. Costos
**[E]** 10 consultas × 30 días = 600 mil tokens de entrada y 90 mil de salida.

| Escenario mensual | IA | +servidor US$4 | % de US$50 | % de US$100 |
|---|---|---|---|---|
| US$1/US$5 por millón (encargo) | 1,05 | 5,05 | 10,1 % | 5,1 % |
| Haiku 5.5 hoy (0,10/0,50) | 0,11 | 4,11 | 8,2 % | 4,1 % |
| Sonnet 5.5 hoy (2/10) | 2,10 | 6,10 | 12,2 % | 6,1 % |
| Debian local sin API | ~0 | electricidad | ~0 % | ~0 % |

**[E]** El informe usó tarifas de Haiku 4.5 y Sonnet 4.6, que ya no son las actuales [9]. La API se factura aparte de la suscripción de Claude o Claude Code.
**Prueba adversa [I]:** 20 operaciones ida y vuelta al mes a US$0,70 cada una son 1,4 % por operación sobre US$50, o sea **28 % mensual**. Sumando el servidor, hay que ganar **>38 % mensual bruto para empatar** (>19 % con US$100). **Con este capital, operar a corto plazo pierde dinero aunque el modelo acierte**, así que la infraestructura tiene que ser local.

### 4. Controles
- **Caída de datos:** si la barra tiene más de 2 de antigüedad, el estado pasa a “datos caducos”, sin señales nuevas y con aviso.
- **Parciales:** la posición del bróker es la verdad. Se concilia cada ciclo y cada orden lleva un ID único.
- **Reinicio:** el estado se guarda en disco. Primero se concilia y después se opera; si no se puede conciliar, no se opera.
- **Duplicados:** clave (activo, señal, barra) con enfriamiento.
- **Presupuesto agotado:** tope en la consola de la API y un contador local. Al llegar al límite, el sistema pasa a solo‑reglas; el LLM nunca es crítico.
- **Límites:** archivo de solo lectura con hash. El LLM solo emite JSON validado por esquema, sin herramientas de orden ni de configuración. Interruptor manual de apagado.

### 5. Veredicto
| Componente | Veredicto |
|---|---|
| Observatorio | **Conservar.** |
| Predicción | **No demostrada.** Es hipótesis. |
| Multiagente LLM decisor | **Rechazar por ahora.** AI‑Trader halló retornos pobres y mal riesgo [1]. TradingAgents no da cifras ni periodo en su resumen [2]. |
| Riesgo con veto | **Conservar.** |
| Laboratorio autónomo | **Peligroso** sin pre‑registro. |
| Comercialización | **Postergar.** |

**Objeciones que podrían invalidar el proyecto:**
1. Los costos fijos frente a US$50–100.
2. No queda deriva tras el hueco de apertura.
3. No hay evidencia de ventaja neta de los LLM, y el backtest con LLM está contaminado.

**El experimento más barato (US$0)** para la objeción 2: un estudio de eventos con barras SIP gratuitas 2016–2025, entrada a la barra +1, costos duplicados y sin LLM.
**Qué cambiaría mi opinión:** ≥50 eventos con intervalo neto > 0 en una prueba final intacta, y luego 3 meses de paper calibrado (Brier).
**Qué conservaría sin ventaja:** el observatorio minero, las alertas de eventos, el diario de predicciones, el gestor de riesgo y la calculadora de costos. Investigación, no señales.


---

## Parte B. Plan por fases (antes de programar)

| Fase | Qué hacer | Costo | Criterio para pasar |
|---|---|---|---|
| 0. Diario de predicciones (ya) | Anotar a mano 2–3 predicciones por semana sobre FCX/SCCO/cobre, con probabilidad y horizonte. | US$0 | 30 predicciones con Brier calculado; mide tu propio criterio. |
| 1. Verificaciones | Escribir a soporte de Alpaca sobre la cuenta real desde Perú; revisar con la SMV la regla para asesoría y señales; revisar el broker local (costos reales). | US$0 | Respuesta escrita. |
| 2. Lista de eventos | Catálogo de comunicados de FCX, SCCO y ~30 mineras (2016–2025) con hora exacta y tipo, clasificados sin LLM. | US$0 | ≥45 eventos en sesión o con barra +1 operable. |
| 3. Pre‑registro | Documento de 1 página: hipótesis, horizonte, costos, prueba final congelada y umbral de descarte. | US$0 | Firmado *antes* de ver resultados. |
| 4. Estudio de eventos | Recién aquí, el primer código (con Claude Code): barras SIP, canasta sin el emisor, remuestreo por evento. | US$0 (Debian local) | Retorno neto > 0 con IC. Si falla, se pasa al plan “sin ventaja”. |
| 5. Paper trading en vivo | Solo si pasa la fase 4. 3 meses, con alertas a Telegram y sin LLM en el camino crítico. | ~US$0 | Calibración y rendimiento coherentes con el backtest. |
| 6. Capital real mínimo | Decisión aparte, con los costos reales del broker elegido. | — | — |

Se empieza por lo más barato (fases 0–3: papel y correo) y no se escribe código hasta tener la lista de eventos y el pre‑registro.

---

## Fuentes (consultadas el 7‑dic‑2026)
1. [AI-Trader, arXiv 2512.10971](https://arxiv.org/abs/2512.10971) (v1, 1‑dic‑2025)
2. [TradingAgents, arXiv 2412.20138](https://arxiv.org/abs/2412.20138) (v7, 3‑jun‑2025)
3. [Alpaca, paper trading](https://docs.alpaca.markets/us/docs/paper-trading)
4. [Alpaca, Market Data API](https://docs.alpaca.markets/us/docs/about-market-data-api)
5. [Freeport, comunicado Business Wire, 23‑sep‑2025](https://www.businesswire.com/news/home/20250923481270/en/Freeport-Provides-Update-on-PT-Freeport-Indonesia-Operations)
6. [Invezz, caída de FCX, 24‑sep‑2025](https://invezz.com/news/2025/09/24/freeport-mcmoran-shares-nosedive-15-after-fatal-incident-at-indonesian-mine/)
7. [Alpaca, países disponibles](https://alpaca.markets/support/countries-alpaca-is-available)
8. [IBKR, comisiones de acciones](https://www.interactivebrokers.com/en/pricing/commissions-stocks.php)
9. [Claude API, precios](https://platform.claude.com/docs/en/about-claude/pricing)

Nota: los resúmenes de arXiv no dan periodos ni cifras; hace falta leer los PDF completos para auditar ambos trabajos.
