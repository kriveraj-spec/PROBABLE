# Plan de trabajo: el cerebro y todo el sistema de PROBABLE (8 dic 2026)

Autor: Claude. Pedido de Rivera: trabajar el cerebro, es decir, cómo piensa, qué decide, por qué y con qué contexto. Debe tener un contexto propio, independiente del chat, y decidir apoyado en miles de simulaciones y en tendencias que se repiten. Rivera aprobó descargar datos y trabajar sin límite de tiempo, siempre en simulación, sin gastos, sin dinero real y con la prueba final sellada.

## Qué existe hoy

| Pieza | Archivo | Qué hace | Falta |
|---|---|---|---|
| Registro de evidencia | `probable/cerebro.py` | Hipótesis, fases y probabilidad bayesiana con previa escéptica | No sabe en qué **contexto** funcionó o falló cada cosa |
| Revisor de propuestas (C7) | `probable/propuestas.py`, `herramientas/etiquetar.py` | Bloquea pre-registros débiles | No prioriza qué investigar después |
| Agente de riesgo (C4) | `probable/riesgo.py` | Veta toda orden sin ventaja validada | — |
| Explicador | `probable/explicador.py`, `probable/panel.py` | Estado del registro en español | No explica **decisiones** con contexto e incertidumbre |
| Laboratorio por lotes | `probable/fabrica.py` | Cientos de reglas con control global | Solo tendencias por ahora |
| Vigilancia | `herramientas/vigilar_tom.py`, `herramientas/rutina.py` | Sigue el cambio de mes en vivo (simulado) | — |

## Arquitectura objetivo: cinco capas nuevas

1. **Contexto (B1, `probable/contexto.py` y `coordinacion/contexto/`).** Es la base de conocimiento persistente del cerebro, versionada en git y sin datos de proveedores, solo agregados:
   - `regimenes`: la clasificación de cada mes de 1990–2024 según volatilidad, tendencia del mercado, curva de tipos y crédito, con los rendimientos que siguieron en cada clase de activo y en cada familia de estrategias;
   - `lecciones`: las lecciones de la memoria compartida en forma estructurada (id, texto, experimentos y regla derivada);
   - `decisiones`: un registro de solo agregar, con cada decisión del cerebro, su contexto, su evidencia, su probabilidad, su incertidumbre y "qué la cambiaría".
2. **Simulador de escenarios (B2, `probable/escenarios.py`).** Hace miles de simulaciones por bootstrap de bloques condicionadas al régimen: "en meses parecidos a este, ¿qué pasó después?". Da distribuciones de 1 y 3 meses para el mercado y para cada estrategia del registro, y P(estrategia > mercado | régimen) con su intervalo. Es la forma honesta de las "tendencias que se repiten": analogías históricas con incertidumbre explícita.
3. **Decisor explicado (B3, `probable/decisor.py`).** Junta el registro, el contexto, los escenarios y los límites de riesgo. Produce una decisión entre "no operar", "vigilar en simulación", "investigar" y "descartar", siempre con:
   - el contexto (en qué régimen estamos y desde qué fecha);
   - la evidencia (fases y p);
   - la probabilidad y su intervalo;
   - las razones en español llano;
   - qué la cambiaría.
   Cada decisión se escribe en `decisiones` y en el panel.
4. **Investigador (B4, `probable/investigador.py`).** Usa los resultados del laboratorio por régimen para proponer los siguientes lotes de la fábrica: qué familias, mercados y horizontes rindieron en qué regímenes. Las propuestas pasan por C7 y `etiquetar` antes de correr, y el presupuesto de hipótesis es global.
5. **Rutina (B5).** La tarea diaria actualiza el contexto con datos nuevos (desde el 2026-12-09), corre el decisor y regenera el panel, sin operar nada.

## Integración de todo el sistema (pedido de Rivera: "trabaja en todo, pero que no se pierda la relación de nada")

- **Mapa de arquitectura** (`coordinacion/Arquitectura.md`): cada módulo con lo que lee, lo que escribe y quién lo llama. Abarca datos, laboratorio, fábrica, cerebro, contexto, escenarios, decisor, riesgo, motor, panel, vigilancia y rutina. Se actualiza en cada PR que agrega un módulo.
- **Prueba de integración de punta a punta** (`tests/test_integracion.py`), con datos sintéticos y sin red. Recorre todo el camino: panel de datos → fábrica (una regla) → registro del cerebro → decisor → agente de riesgo → motor de simulación → panel HTML. Comprueba que cada eslabón recibe lo que el anterior produce y que, sin hipótesis validada, nada llega a operar.

## Orden de ejecución

1. **LAB-13 (en curso):** fábrica de tendencias con 198 reglas.
2. **B1:** clasificador de regímenes 1990–2024 (sin datos de 2025 en adelante), con la tabla de rendimientos posteriores por régimen y pruebas de no mirar el futuro.
3. **B1:** lecciones estructuradas y registro de decisiones.
4. **B2:** simulador de escenarios con bootstrap condicionado al régimen, validado con un retroceso: ¿las distribuciones simuladas cubren lo que de verdad ocurrió después, mes a mes, 2000–2024?
5. **B3:** decisor explicado, con salida en el panel y en `coordinacion/Estado_cerebro.md`.
6. **B4:** investigador y segundo lote de la fábrica: estrategias condicionadas al régimen, por ejemplo tendencia solo en ciertos regímenes. Se pre-registra con `etiquetar`.
7. **Más datos gratuitos** cuando una hipótesis lo pida: FRED (más series macro), French (más factores e industrias), CBOE y Stooq. Nada de pago sin Rivera.
8. **Mapa de arquitectura y prueba de punta a punta,** que se actualizan con cada capa nueva.
9. **Documentación para Codex:** debilidades de cada capa y propuestas en GitHub.

## Reglas que no cambian

- Simulación siempre. No hay dinero real ni órdenes reales, y el agente de riesgo veta todo lo que no esté validado.
- La prueba final (2025-01-02 a 2026-12-08) sigue sellada. El contexto histórico se calcula con datos hasta 2024-12-31, y la vigilancia en vivo solo cuenta desde el 2026-12-09.
- Cada hipótesis se pre-registra con `etiquetar` antes de mirar los resultados.
- Una analogía histórica es evidencia débil. El simulador da intervalos, no certezas, y el decisor nunca convierte un escenario favorable en una orden.

## Decisión pendiente de Rivera

- **Contexto en vivo y prueba sellada.** Para saber en qué régimen está el mercado **hoy**, el cerebro necesita ver precios de 2025–2026, que están dentro del bloque sellado. Mi propuesta es no usarlos hasta que se gaste la prueba final, y mientras tanto alimentar el contexto en vivo solo con datos desde el 2026-12-09. Esto deja indicadores lentos (como la media de 200 días) incompletos durante unos meses.
