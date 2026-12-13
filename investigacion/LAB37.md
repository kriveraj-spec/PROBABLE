# LAB-37 · Mezcla base + memoria (PR 106 de Codex) en el rango diario (protocolo)

Autor: Claude, a partir de la regla de Codex (PR 106). Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-37`). Fecha: 2026-12-11.

## Por qué

En el rango a 2 horas, mezclar la escala fija con la escala que aprende de sus errores mejoró el puntaje en 30 de 32 casos (16 activos, dos periodos; `coordinacion/Respuesta_Claude_04.md`). El rango diario vivo usa solo la escala aprendida (`ajuste_aprendido`), que en LAB-35 cubrió 89,2 % a 5 sesiones. Pregunta: ¿la mezcla también mejora el rango diario?

## Diseño fijo

- **Datos y escala:** los mismos de LAB-35. Son los 10 activos de `pronostico_diario.ACTIVOS`, con cierres de Stooq. La escala es el VIX de FRED para los ETF de acciones y la volatilidad propia para TLT y GLD.
- **Calibración:** z hasta 2021-12-31.
- **Prueba:** 2022–2024. El bloque 2025+ sigue sellado.
- **Horizonte:** el principal es 5 sesiones. Los de 1 y 2 sesiones solo se describen.
- **Cuándo se conoce un resultado:** el del origen j se conoce en j + h.
- **A (vigente):** cuantiles 5/95 % de z × escala × k.
  - k = `ajuste_aprendido(z_cal, z vivos)`, igual que en LAB-35.
- **M (mezcla):** cuantiles 5/95 % de z × escala × (1 + w · (k − 1)).
  - w = `intradia.pesos_mezcla` sobre los orígenes con resultado conocido, en orden.
  - Cada origen vota con el Winkler de la escala fija (k = 1) frente al de A.
  - w arranca en 0,5 y se calcula por activo.
- **Métrica:** puntaje de Winkler con α 0,10.
- **H1:** M tiene menor puntaje medio que A. Se mide con bootstrap por conglomerados activo × trimestre (`lab24.prueba`), con p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de M queda entre 87 y 93 %, `pronostico_diario` usa la mezcla en los 3 horizontes.
- **Descriptivo:**
  - cobertura de A y de M;
  - w final por activo;
  - los horizontes de 1 y 2 sesiones;
  - la cobertura por año.

## Adenda C7

- **Objeción:** «la información 'cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario' ya se probó y se descartó».
  - **Respuesta:** no se busca una señal nueva en esa información. Se cambia cómo el rango combina su escala fija con la que aprende de sus errores. Es la misma situación que LAB-35. La regla viene de otro horizonte (2 horas), donde se replicó en 16 activos. Es una sola variante, fijada antes de correr.
- **Objeción:** «potencia insuficiente: con estos datos el efecto esperado no se detectaría».
  - **Respuesta:** es cierto, y se declara antes de correr. En 2 horas la mezcla mejoró el puntaje cerca de 0,8 % frente a la memoria sola. Aquí eso equivale a unos 0,001, cerca del mínimo detectable con 120 conglomerados.
  - Si H1 no pasa, el resultado se lee como «no demostrado» y no como «la mezcla es peor».
  - La regla de adopción no se relaja: solo se adopta si H1 pasa.

```propuesta
{"id": "LAB-37", "mecanismo": "La escala aprendida acumula todos los errores en vivo y puede quedar ancha o angosta de más; una mezcla con la escala fija, ponderada por el puntaje reciente de cada una, elige la que viene funcionando mejor y reduce el puntaje de Winkler, como pasó en el rango a 2 horas en 16 activos", "referencia": "Vovk (agregación de expertos, 1990); Cesa-Bianchi y Lugosi 2006 (Prediction, Learning, and Games); réplica de Claude del PR 106 (Respuesta_Claude_04)", "informacion": "cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario", "frecuencia": "diaria (horizonte de 5 sesiones)", "variantes": 1, "n_esperado": 7500, "sigma": 0.04, "efecto_esperado": 0.001}
```
