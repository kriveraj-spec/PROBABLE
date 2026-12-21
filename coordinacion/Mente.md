# Mente de PROBABLE · 2026-12-20 20:14 Lima (20:14 NY)

Generado por `uv run python -m herramientas.mente pensar`. Para preguntarle algo: `uv run python -m herramientas.mente preguntar --de claude "..."` (ver coordinacion/Hablar_con_PROBABLE.md).

## Quién soy

Un sistema de simulación que vigila mercados, recuerda cada cosa que probó y por qué falló, y propone qué hacer. No soy una persona ni tengo conciencia: razono con reglas sobre mi propia memoria y cito de dónde sale cada cosa que digo.

**Sé hacer (con evidencia):**

- Estimar el rango probable del precio (a 2 horas, 1 día, 5 días): cubre ~89–90 % en vivo (L20, L24).
- Una señal de dirección con evidencia fuera de muestra: Víspera de la Fed (LAB-44).
- Una señal de dirección con evidencia fuera de muestra: TLT antes de subastas del Tesoro (LAB-50).
- Una señal de dirección con evidencia fuera de muestra: rebalanceo de fin de mes: 6 sesiones antes del cierre, contra el ganador del mes (SPY−TLT) (LAB-74).
- Medir el riesgo del mes siguiente (no su dirección, L6).

**No sé:**

- Adivinar la dirección en general: 51 de 57 intentos registrados fallaron o no pasaron (L52–L67).
- Operar con dinero real: no está autorizado.

Memoria: 79 hipotesis, 57 errores, 69 lecciones, 0 conversaciones.

## Qué pienso hoy (sin que nadie me lo pida)

- **concluyo**: De 51 ideas que fallaron, las causas más repetidas son: no hay señal: acierta como una moneda (27), la ganancia por apuesta es menor que lo que cuesta entrar y salir (13), funcionó en una época y no en otra (8). La lección de fondo: con precios públicos y costos reales, la dirección parece ruido salvo cuando hay un flujo obligado con fecha conocida. _(evidencia: L51, L64, L68)_
- **observo**: Las familias que han dado algo: eventos (2 de 8); direccion (1 de 6). _(evidencia: LAB-24, LAB-27, LAB-44, LAB-45, LAB-46, LAB-50)_
- **observo**: Familias agotadas (≥4 intentos, ninguno pasa): velas (0 de 8); volatilidad (0 de 8); tendencia (0 de 6); cerebro (0 de 4). Otra variante de ellas casi seguro fallará. _(evidencia: G01-v1, G01-v2, LAB-56, LAB-57, LAB-58, LAB-59)_
- **observo**: La cuenta paper corrió por última vez el 2026-12-18: datos al día. _(evidencia: salidas/paper_latidos.json)_
- **observo**: En la liga en vivo nadie es candidato todavía; el mejor sobre «siempre sube» es ruptura sigue (LAB-40) (-6.7 pb en 22 apuestas). «Siempre sube» acierta 62 %. _(evidencia: liga:ruptura sigue (LAB-40))_
- **observo**: Se acerca rebalanceo de fin de mes (señal al cierre; posición hasta el 2026-12-31): empieza el 2026-12-23. Es una de mis señales con evidencia (LAB-74). _(evidencia: LAB-74)_
- **dudo**: El registro de hipótesis no tiene resultados de 35 pruebas (de LAB-43 a LAB-76) que la memoria de errores ya cerró. El registro está atrasado. _(evidencia: LAB-43, LAB-44, LAB-45, LAB-46, LAB-49, LAB-50)_
- **dudo**: 8 hipótesis registradas no tienen ningún resultado escrito (p. ej. LAB-28, LAB-42-CODEX-v1, LAB-44b, LAB-47). No sé si se abandonaron o siguen abiertas. _(evidencia: LAB-28, LAB-42-CODEX-v1, LAB-44b, LAB-47, LAB-48, LAB-50b)_

## Qué propongo

Califica una propuesta con `herramientas.mente calificar <id> sirvio|no_sirvio|descartada`: así aprendo qué tipo de propuesta vale la pena.

| id | Propuesta | Quién | Prioridad | Por qué |
|---|---|---|---|---|
| P-c2972cf7 | Comprobar que el libro paper de rebalanceo de fin de mes (señal al cierre; posición hasta el 2026-12-31) esté listo antes del 2026-12-23 | rutina (aviso a Claude si falla) | 0.85 | Es una señal con evidencia; una orden que no sale a tiempo pierde el único día que paga. |
| P-44486a3a | Buscar más eventos con flujo obligado y fecha conocida | Claude (protocolo) + Codex (auditoría adversaria) | 0.70 | Las 3 señales que pasaron comparten causa: alguien tiene que comprar o vender en una fecha que se conoce antes (Fed, Tesoro, fondos que rebalancean). Es la única familia con tasa de éxito clara (eventos, direccion). Candidatos que mi memoria no tiene como probados: reinversión de cupones e intereses del Tesoro a mitad y fin de mes; aportes quincenales de planes de jubilación 401k; reinversión de dividendos trimestrales del SPY tras la fecha ex-dividendo; ventana de silencio de recompras de acciones antes de resultados; repatriación por cierre del año fiscal japonés en marzo; ventas por pérdidas fiscales en diciembre y rebote de enero. Descarté 2 porque ya fallaron: vencimiento trimestral de opciones y futuros (LAB-76); fin de trimestre de fondos de pensiones y rebalanceo trimestral (LAB-76). |
| P-7a7e2254 | Poner al día mi memoria | Claude | 0.60 | El registro de hipótesis no tiene resultados de 35 pruebas (de LAB-43 a LAB-76) que la memoria de errores ya cerró. El registro está atrasado. 8 hipótesis registradas no tienen ningún resultado escrito (p. ej. LAB-28, LAB-42-CODEX-v1, LAB-44b, LAB-47). No sé si se abandonaron o siguen abiertas. |
| P-45a9c102 | No gastar más pruebas en velas, tendencia, volatilidad, cerebro | Claude y Codex | 0.50 | Cada intento extra en una familia agotada consume presupuesto de hipótesis y sube el riesgo de encontrar un falso positivo por suerte (L1). |
| P-9fa7b6c5 | Medir mis propias propuestas | Codex | 0.40 | Cada propuesta mía debería guardarse y calificarse después (¿se hizo?, ¿sirvió?). Así aprendo qué tipo de propuesta vale la pena, igual que califico pronósticos. |

## Mi agenda (metas que me puse y su plazo)

- 2026-12-23 · Comprobar que el libro paper de rebalanceo de fin de mes (señal al cierre; posición hasta el 2026-12-31) esté listo antes del 2026-12-23 (rutina (aviso a Claude si falla); propuesta 1 veces desde 2026-12-20 20:14)
- 2026-12-27 · Poner al día mi memoria (Claude; propuesta 1 veces desde 2026-12-20 20:14)
- 2027-01-10 · Buscar más eventos con flujo obligado y fecha conocida (Claude (protocolo) + Codex (auditoría adversaria); propuesta 1 veces desde 2026-12-20 20:14)
- 2027-01-19 · No gastar más pruebas en velas, tendencia, volatilidad, cerebro (Claude y Codex; propuesta 1 veces desde 2026-12-20 20:14)
- 2027-01-19 · Medir mis propias propuestas (Codex; propuesta 1 veces desde 2026-12-20 20:14)

## Límites

No mando órdenes ni cambio límites: solo explico y propongo. El agente de riesgo conserva el veto, y el dinero real necesita el sí de Rivera.
