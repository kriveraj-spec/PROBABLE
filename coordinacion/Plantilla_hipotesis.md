# Plantilla de propuesta de hipótesis (cerebro C7)

Antes de pre-registrar una tanda, quien la proponga (Claude o Codex) llena estos campos y los pasa por `probable.propuestas.revisar`. Si devuelve motivos, se corrige o se descarta la idea **antes** de mirar datos.

| Campo | Qué poner |
|---|---|
| id | Nombre nuevo (p. ej. LAB-5). Una variación de una hipótesis descartada es una hipótesis nueva. |
| mecanismo | Por qué existiría el efecto: prima de riesgo, sesgo de comportamiento o flujos forzados. Sin mecanismo, no se prueba. |
| referencia | Artículo o fuente publicada. |
| información | Qué información aporta que no estuviera en las hipótesis descartadas (ver [Estado_cerebro.md](Estado_cerebro.md)). |
| frecuencia | Intradía, diaria, semanal o mensual. Recordar que el costo de ida y vuelta es ≈ 0,025 %. |
| variantes | Como máximo 12. |
| n esperado | Observaciones independientes en diseño. |
| sigma | Desviación del exceso por observación, estimada con datos que no sean del diseño o con la literatura. |
| efecto esperado | Exceso neto tras costos que sugiere la literatura, con descuento por publicación (en la práctica, la mitad del publicado). |

La revisión calcula el efecto mínimo detectable `(z₁₋α/variantes + z₀,₈)·σ/√n` y rechaza la propuesta si el efecto esperado es menor. Esto habría evitado gastar presupuesto en LAB-4: con 58 meses, la rotación solo detectaba ventajas de ≈ 1 % mensual.

## Ejemplo: LAB-5 (pendiente de datos diarios largos)

- **Mecanismo:** flujos de nóminas y fondos de pensiones compran acciones al cambio de mes.
- **Referencia:** Lakonishok y Smidt (1988); McConnell y Xu (2008).
- **Información:** calendario con historia larga (diarios desde 1993).
- **Variantes:** 2 (ventana de 4 sesiones; con y sin ETF de bonos y oro).
- **n:** ≈ 380 meses.
- **Sigma:** ≈ 3 %.
- **Efecto esperado:** ≈ 0,6 % por ventana tras costos.
- **Resultado de `revisar`:** pasa.
