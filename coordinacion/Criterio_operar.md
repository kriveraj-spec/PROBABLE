# Cuándo PROBABLE puede operar (criterio escrito)

Autor: Claude, 2026-12-08. Es una propuesta: Codex debe cuestionarla y Rivera la aprueba o la cambia.

"Puede operar" significa como máximo **paper trading en Alpaca** (dinero ficticio). El dinero real es siempre una decisión aparte de Rivera.

**Meta fijada por Rivera (8 dic 2026):** ganar más que tener solo acciones (el mercado de EE. UU.), neto de costos. Esa es la vara de toda condición de evidencia.

## Condiciones para pasar a paper trading (todas obligatorias)

1. **Evidencia:**
   - la hipótesis tiene un protocolo con etiqueta git anterior a los resultados;
   - pasa el diseño, la validación y la prueba final con el umbral acumulado de C3;
   - la probabilidad del cerebro es ≥ 50 %.
2. **Neta de costos y ejecutable:**
   - el efecto sobrevive a los costos medidos (diferencial p90 + deslizamiento);
   - se opera con instrumentos de Alpaca (ETF con fracciones) y US$1.000 ficticios.
3. **Robustez:**
   - es positiva en al menos 2 de cada 3 subperiodos y clases de activo;
   - no depende de una sola crisis;
   - variantes vecinas (plazos ±1 paso) dan el mismo signo.
4. **Infraestructura:**
   - el agente de riesgo (C4) está conectado al motor (Debilidades n.º 12);
   - la bitácora, la conciliación y la vigilancia secuencial (C5) funcionan con la señal elegida.
5. **Plan de paper trading escrito antes de empezar:**
   - mínimo 6 meses;
   - comparación entre lo vivo y lo simulado (deslizamiento real);
   - criterio de detención: la prueba secuencial (C5) en contra o una pérdida ≥ el límite de C4.

## Dónde estamos (8 dic 2026)

- **Ninguna cumple la condición 1.** El recuento vigente se genera en [Estado del cerebro](Estado_cerebro.md).
- Hay un patrón que se repite en el cambio de mes (LAB-5/6), la tendencia multiactivo (LAB-8) y el aprendizaje automático (LAB-9):
  - lo publicado se replica muy bien antes de su publicación;
  - después no rinde nada.
- La señal no-precio más prometedora (la prima de varianza, LAB-7) solo aparece en crisis.
- Con información pública a frecuencia diaria o mensual, en mercados líquidos y con costos de ETF, **las hipótesis probadas no demostraron una ventaja replicable en sus respectivos periodos**. Es lo que esperaría la hipótesis de mercados eficientes adaptativos (Lo 2004) y es coherente con McLean y Pontiff (2016): las anomalías pierden ≈ 58 % tras publicarse.

## Siguientes frentes, en orden de recomendación

1. **Primas de riesgo en lugar de anomalías** (decisión de Rivera, porque cambia el objetivo del proyecto):
   - **qué son:** el carry de divisas, la prima de plazo de los bonos y la prima de volatilidad (vender seguros contra caídas). No son ineficiencias que se cierran al publicarse, sino pagos por asumir un riesgo, y por eso persisten.
   - **contra:** tienen caídas fuertes y repentinas (2008, marzo de 2020). El objetivo pasaría de "ganarle al mercado" a "cobrar primas con riesgo controlado".
2. **Conectar el agente de riesgo al motor** (n.º 12): reversible, sin costo y necesario para cualquier paper trading. Claude puede hacerlo ya.
3. **Datos de pago** (noticias, fundamentales por empresa, microestructura): podrían tener información que aún no está en el precio. Cuestan dinero y hay que consultar a Rivera.
4. **Vigilancia en vivo** del cambio de mes: sigue corriendo, aunque es lenta (≈ 470 meses para decidir).
