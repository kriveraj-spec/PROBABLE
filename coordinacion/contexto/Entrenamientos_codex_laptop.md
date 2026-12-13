# Entrenamientos de Codex en la laptop (carpeta `entrenamientos_codex`)

Leídos por Claude el 13-dic-2026. Son salidas locales de las herramientas del PR #84 (`autocritica_2h`, `direccion_adaptativa`), con SPY a 2 h en los años de diseño 2016–2021 (evaluación 2018–2021). Aquí solo quedan los agregados: los CSV por ventana (episodios.csv, 10 MB; decisiones.csv, 5 MB) siguen en la laptop.

## PROBABLE_Autocritica_SPY_2h

- Dictamen: **esperar** en los dos modelos (lineal y por episodios). Motivos: sin ventaja al quitar el mejor mes, incertidumbre frente a quedarse en efectivo y sin ventaja clara frente al azar. En el de episodios, además, neto no positivo y frágil ante costos.
- 1.008 sesiones y 15.012 ventanas. El neto final es de −0,65 pb por sesión (IC −1,42 a −0,07). El azar iguala o supera al modelo el 98 % de las veces.
- Escenarios (bajada, lateral, subida, tensión): el filtro sobre todo evita pérdidas (281 evitadas), pero omite casi las mismas ganancias (184). El neto de cada escenario queda en ≈ 0.

## PROBABLE_SPY_2h_2016-2021

- Modelo base: −3,5 pb por sesión (IC −5,7 a −1,8), 156 operaciones. Pierde contra estar en efectivo.
- Modelo con memoria: 5 operaciones, todas en marzo de 2020 (+344 pb en total). Sin ese mes queda en 0 y el azar lo iguala el 12 % de las veces. Es un solo episodio, no una regla.
- `cambios.csv`: 159 decisiones distintas y 554 propuestas rechazadas por la memoria. Mejora de 3,8 pb por sesión (IC 1,9 a 6,4) frente al modelo base, que pierde. Significa que la memoria aprende a no operar, no a ganar.

**Conclusión:** coincide con LAB-39 a LAB-41 y con el PR #84. Con barras de 15 min de SPY no hay dirección explotable a 2 h. Lo útil es la abstención: saber cuándo no entrar. La liga LAB-42 (codex-v1 incluido) es la prueba prospectiva.
