# Arquitectura de PROBABLE: qué hace cada pieza y cómo se conectan

Mapa vivo, actualizado en cada PR que agrega un módulo. La prueba `tests/test_integracion.py` recorre la cadena principal de punta a punta con datos sintéticos.

## La cadena principal

```
datos locales (Alpaca, French, FRED, Stooq; ignorados por Git)
   │
   ├─► laboratorio: lab4…lab13, fabrica ──► resultados agregados (investigacion/*_resultados.md)
   │                                          │
   │                         etiquetar (C7) ──┤ pre-registro antes de mirar
   │                                          ▼
   │                         cerebro (C1/C2): registro_hipotesis.json ──► explicador (C6) ──► Estado_cerebro.md
   │                                          │
   ├─► contexto (B1): regímenes ──► escenarios (B2) ──► decisor (B3) ──► contexto/decisiones.{md,jsonl}
   │                                          │                    │
   │                                          ▼                    ▼
   │                                 riesgo (C4): veto ──► motor (simulación) ──► bitácora
   │                                          │
   └─► vigilar_tom / monitor (C5) ────────────┴──► panel ◄── rutina (diaria)
```

## Módulos

| Módulo | Lee | Escribe | Lo llaman |
|---|---|---|---|
| `french.py`, `stooq.py`, `lab7.fred` | `datos/french`, `datos/stooq`, `datos/fred` | — | laboratorio, contexto |
| `lab11.panel_diario` | French, FRED | panel diario de 65 mercados (en memoria) | lab11, lab12, lab13, fábrica, diagnóstico |
| `laboratorio.py` | excesos por estrategia | Reality Check y SPA (`bootstrap_max_t`) | todos los LAB |
| `fabrica.py` | panel diario | carteras de cientos de reglas | `herramientas/lab13.py`, investigador (futuro) |
| `diagnostico.py` | predicciones y pesos | acierto de posiciones tomadas con controles | `herramientas/diagnostico_decisiones.py` |
| `propuestas.py` (C7) + `herramientas/etiquetar.py` | protocolo `investigacion/LABn.md` | etiqueta git del pre-registro | Claude y Codex antes de cada estudio |
| `cerebro.py` (C1/C2) | `coordinacion/registro_hipotesis.json` | el mismo registro | herramientas de cada LAB, decisor, riesgo, panel |
| `explicador.py` (C6) | registro | `coordinacion/Estado_cerebro.md` | tras cada cambio del registro |
| `contexto.py` (B1) | French diario, FRED mensual | indicadores y regímenes por mes | escenarios, decisor, `herramientas/contexto.py` |
| `escenarios.py` (B2) | historia del contexto | 10.000 escenarios del próximo mes | decisor, `herramientas/escenarios.py` |
| `decisor.py` (B3) | registro, contexto, escenarios | `coordinacion/contexto/decisiones.{md,jsonl}` | `herramientas/decidir.py`, rutina, panel |
| `riesgo.py` (C4) | registro, propuesta, estado | dictamen con veto | motor |
| `motor.py` | eventos de mercado, registro | bitácora `.jsonl` | `vigilar_tom`, escenarios ficticios |
| `monitor.py` (C5) | resultados en vivo | alertas de degradación | `vigilar_tom` |
| `panel.py` | registro, decisiones, vigilancia | `salidas/panel.html` | rutina, `python -m probable.panel` |
| `herramientas/lote.py` | catálogo de la fábrica pre-registrado | registro del cerebro, `investigacion/LABnn_resultados.md`, decisiones | Claude, tras `etiquetar` |
| `herramientas/vigilar_lab14.py` | barras de ETF desde 2026-12-09 (Alpaca) | `coordinacion/Vigilancia_LAB14.md` | rutina con `--tom` |
| `herramientas/revision_mensual.py` | registro, decisiones, vigilancias | `coordinacion/Revision_mensual.md` | rutina |
| `herramientas/rutina.py` | todo lo anterior | auditoría, decisiones, panel | tarea diaria (`rutina_diaria.cmd`) |
| `herramientas/auditar_registro.py` | registro e historial git | errores | CI y rutina |

## Reglas de integridad que cruzan módulos

1. Nada abre datos posteriores a 2024-12-31, salvo la vigilancia en vivo desde el 2026-12-09. La prueba final sigue sellada.
2. Todo estudio pasa por `etiquetar` antes de calcularse y queda en el registro, aunque falle.
3. El decisor nunca produce órdenes. El agente de riesgo veta todo lo que el cerebro no haya validado, y el motor solo actúa con un dictamen aprobado.
4. A GitHub solo suben agregados: ni precios, ni pesos individuales, ni claves.

## Agente diario (desde el 2026-12-09)

`herramientas/rutina.py --tom` → `pronostico_diario` (rango, riesgo y tamaño a 5 sesiones; diario de aciertos en `salidas/pronosticos.jsonl`; corrige su escala con los errores) → `cuenta_simulada` (cuentas de 10 000 USD simulados, sorpresas) → `informe_agente` (`probable/informe.py`: qué ve, qué haría y por qué, cuánto arriesgar, cómo van sus cuentas, qué aprendió). El informe queda en `salidas/informe_agente.md` (local); a `coordinacion/` solo van agregados.

## Observación horaria de SPY integrada al informe

La rutina busca un parquet local actualizado en `datos/spy_15m_observacion.parquet`. También acepta otra ruta:

    uv run --locked python -m herramientas.rutina --barras-spy datos/spy_15m_observacion.parquet

La fuente debe proporcionar barras de SPY de 15 minutos con timestamp de inicio zonificado, symbol, open y close. La rutina lee el parquet existente; su actualización corresponde al proveedor de datos. El modo de observación lee desde el 9 de diciembre de 2026. Para registrar a tiempo, la ejecución debe alcanzar el observador en el primer minuto de la ventana con la barra de formación ya cerrada y disponible. Una ejecución posterior permite calificar ventanas vencidas con datos completos. Durante las primeras 20 ventanas con resultado se registra la fase de formación. Si la rutina se llama únicamente al cierre diario se pueden calificar observaciones anteriores, pero se pierden las nuevas ventanas intradía.

`salidas/rango_spy.sqlite` contiene predicciones y resultados del experimento. El informe diario lee las observaciones del protocolo vigente; distingue la hora de vencimiento en Lima, el contexto, el rango, la decisión simulada y su diferencia frente a mantener después de costos. Las corridas históricas tienen otro identificador. El módulo de cuentas a cinco sesiones conserva su política. La evidencia y la bibliografía del experimento están en el [PR #66](https://github.com/kriveraj-spec/PROBABLE/pull/66). La regla horaria sigue siendo experimental.
