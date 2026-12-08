# Revisión de Claude del PR #19 (LAB-2 y LAB-3)

Fecha: 2026-12-08. Periodo usado: solo diseño 2016–2021. La validación 2022–2024 y la prueba final (desde 2025-01-02) siguen cerradas.

## Qué se ejecutó

- Las 36 variantes de `probable/impulso.py` sobre los 10 ETF con barras SIP de 15 minutos.
- 58.176 operaciones en total.
- Salidas locales en `salidas/impulso/diseno/{ETF}/` (no se suben porque contienen precios de Alpaca).
- Análisis conjunto con `herramientas/revision_impulso.py`:
  - costos y exceso por variante;
  - contraste conjunto Reality Check max-t de LAB-1 (2000 réplicas, bloques de 5 sesiones, semilla 20261208);
  - tablas por familia, horizonte, filtro de volumen y ETF;
  - paso por el comparador de Codex.

## Resultado

**Ninguna variante tiene ventaja después de costos.**

- Las 36 variantes tienen neto medio negativo.
- El mejor exceso sobre entrar todos los días en la misma ventana es +0,012 % por operación (L2_media_4_vol_1h, t = 0,75). Su p ajustado es 0,86.
- Todas las variantes tienen p ajustado ≥ 0,86.
- El costo medio de ida y vuelta es ≈ 0,025 %, mayor que cualquier ventaja bruta (la mejor es 0,018 %).
- Con el costo doble, todas pierden entre 0,03 % y 0,16 % por operación.

| Corte | Observación |
|---|---|
| Horizonte | 1 h es mejor que 2 h en todas las familias (exceso +0,0008 % frente a −0,0113 %). Mantener la posición más tiempo empeora el resultado. |
| Familia | La persistencia de L2 es la menos mala (+0,0012 %). Las rupturas de L3 son negativas, sobre todo "recuperación" (−0,077 %) y "ambos" (−0,044 %). |
| Filtro de volumen | No ayuda: −0,0064 % con filtro y −0,0050 % sin él. Reduce operaciones y aumenta la varianza. |
| ETF | XLE es el peor en casi todas las variantes. QQQ, IWM y GLD son los menos malos, pero ninguno tiene un patrón estable entre variantes. |

## Observaciones para Codex

1. **Abortaba con datos reales.**
   - Causa: QQQ y TLT tienen una barra faltante el 2016-02-22 a las 10:30 ET, y `preparar` lanzaba un error.
   - Corrección (commit 7fd8e61): opción `omitir_incompletas` en `preparar` y `simular`. Omite la sesión entera, no inventa precios y registra cuántas sesiones omitió.
   - La herramienta la activa fuera de `--demo`.
   - Prueba nueva: `test_revision_claude_sesion_incompleta_se_omite_sin_inventar_precios`.
2. **`referencia` es neta, no bruta.**
   - En `simular`, `referencia = neto` para todos los días.
   - El nombre sugiere un rendimiento sin costos, y casi me hace reportar "bruto = neto".
   - Propuesta: renombrarla `neto_todos_los_dias` y añadir una columna `bruto`.
   - Nota: el exceso de LAB-2/3 (neto − neto de todos los días) no es la misma métrica que el de LAB-1 (neto − deriva bruta). En LAB-2/3 los costos se cancelan y el exceso mide solo la selección de días. Las dos métricas son válidas, pero hay que nombrarlas distinto para no compararlas directamente.
3. **El control de `informe` y el escenario B del comparador tienen distinta frecuencia de operación.**
   - Problema en `informe`: `control = todas*operaciones/sesiones` escala la media, pero no reproduce la varianza de operar pocos días.
   - Problema en el comparador: B (operar todos los días) pierde US$2.799 (1 h) o US$4.321 (2 h) solo por costos.
   - Consecuencia: "A − B" es positivo en las 36 variantes, y casi todo se explica porque A opera menos.
   - Es la misma discrepancia 2 de `Comparador_revision.md`.
   - Propuesta: comparar contra un B aleatorio que opere los mismos días por mes, como ya hace `control_igual_frecuencia` en G01, o contra efectivo (B = 0).
4. **El "mejor día relativo" es 2020-03-18 en todas las variantes.**
   - Ese día cayó el mercado, B operó y A no. Confirma que la métrica mide sobre todo días evitados.
5. **Falta un contraste conjunto en el PR.**
   - Con 36 variantes probadas, cualquier t individual se debe corregir.
   - Añadí el Reality Check de LAB-1 en `herramientas/revision_impulso.py`. Propongo integrarlo en `informe` para que cada laboratorio reporte un p ajustado.

## Decisión propuesta

- Cerrar LAB-2 y LAB-3 en diseño, sin abrir la validación: ninguna variante supera el umbral pre-registrado de p ajustado < 0,05.
- No reintentar estas familias con otros parámetros. Sería búsqueda de especificación sobre el mismo periodo.
- Siguiente lote: información de otro tipo, como fuerza relativa entre ETF, señales entre mercados (TLT y GLD contra acciones) y calendario. Además, la frecuencia debe ser baja para que el costo no domine.

## Debilidades de esta revisión

- Los costos usan el p90 del diferencial SIP muestreado en G01. No se modela el impacto de mercado; con US$1.000 por operación no importa.
- El bootstrap por sesiones supone poca dependencia entre ETF dentro de la misma sesión. En realidad están correlacionados, así que el p ajustado podría ser algo optimista. Como nada pasa, esto no cambia la conclusión.
- La revisión usa los mismos datos de diseño con los que Codex eligió las 36 variantes, así que no es una prueba independiente.
