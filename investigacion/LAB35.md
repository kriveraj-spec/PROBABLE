# LAB-35 · Rango que aprende de cada acierto y cada fallo (ACI) frente a la escala aprendida actual (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-35`). Fecha: 2026-12-10.

## Por qué

El rango a 5 sesiones cubrió 87 % en 2022–2024 en vez del 90 % prometido (LAB-32, LAB-33). Ver `investigacion/Diagnostico.md`.

- **Cómo corrige hoy:** el sistema usa `ajuste_aprendido`, que reescala con el percentil 90 de todos los errores en vivo acumulados. Reacciona lento.
- **Cómo corrige ACI** (Gibbs y Candès 2021): ajusta el nivel del rango después de cada resultado conocido.
  - Si falló, lo ensancha un poco.
  - Si acertó, lo angosta un poco.
  - Garantiza la cobertura a largo plazo aunque el mercado cambie.

## Diseño fijo

- **Activos y escala:** los 10 de `pronostico_diario.ACTIVOS`, con su escala vigente: el VIX para los ETF de acciones y la volatilidad propia para TLT y GLD.
- **Calibración:** z hasta 2021-12-31. El bloque 2025+ sigue sellado.
- **Prueba:** 2022–2024, horizonte de 5 sesiones (los de 1 y 2 solo se describen). Los dos sistemas arrancan «en vivo» el 2022-01-03. El resultado del día t se conoce en t+5.
- **A (vigente):** cuantiles 5/95 % de z de calibración × escala × k.
  - k = `ajuste_aprendido(z_cal, z_vivos)`.
  - z_vivos son los z de la prueba cuyo resultado ya se conocía. k = 1 hasta tener 40.
- **B (ACI):** cuantiles α_t/2 y 1 − α_t/2 de z de calibración × escala, sin k.
  - α arranca en 0,10.
  - Al conocerse cada resultado: α ← α + 0,005 · (0,10 − fallo), donde fallo es 1 si quedó fuera del rango.
  - α se limita a [0,01, 0,40].
- **Métrica:** puntaje de Winkler con α nominal 0,10 para los dos.
- **H1:** B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × trimestre (`lab24.prueba`), p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, `pronostico_diario` cambia `ajuste_aprendido` por ACI en los 3 horizontes.
- **Descriptivo:**
  - cobertura de A y de B;
  - lo mismo a 1 y 2 sesiones;
  - la cobertura por año.

## Adenda C7

- **Objeción:** «la información 'cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario' ya se probó y se descartó».
  - **Respuesta:** no se busca una señal nueva en esa información. Se cambia cómo el rango corrige su nivel con sus propios aciertos y fallos.
  - LAB-33 descartó otra forma de calibrar, con cuantiles móviles. La misma información sí sirvió en LAB-30 y LAB-32.
  - Es una sola variante, fijada antes de correr.

```propuesta
{"id": "LAB-35", "mecanismo": "Cuando la dispersión real cambia por épocas, un rango que corrige su nivel tras cada fallo o acierto recupera la cobertura prometida más rápido que una escala estimada con todos los errores acumulados, y con ello reduce las penalizaciones por movimientos fuera del rango", "referencia": "Gibbs y Candès 2021 (Adaptive conformal inference under distribution shift, NeurIPS); Zaffran et al. 2022 (Adaptive conformal predictions for time series, ICML)", "informacion": "cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario", "frecuencia": "diaria (horizonte de 5 sesiones)", "variantes": 1, "n_esperado": 7500, "sigma": 0.04, "efecto_esperado": 0.002}
```
