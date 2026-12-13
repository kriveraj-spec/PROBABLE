# LAB-33 · Calibración del rango con los últimos 3 años en vez de una calibración fija (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-33`). Fecha: 2026-12-10.

## Por qué

LAB-32 mostró que el rango a 5 sesiones de los ETF cubrió solo 86,7 % en 2022–2024, aunque promete 90 %. Los cuantiles de z (rendimiento dividido por la escala) se calibran una sola vez con toda la historia. Si la forma de los movimientos cambia (colas más gordas, sesgo), la calibración fija se queda atrás. Una calibración móvil, con los cuantiles de las últimas 750 sesiones ya cerradas, se adapta. Es la idea de la predicción conforme adaptativa.

## Diseño fijo

- **Activos y escala:** los 10 del pronóstico diario (`pronostico_diario.ACTIVOS`), con su escala vigente: el VIX para los 8 ETF y la volatilidad propia para TLT y GLD. Cierres diarios de Stooq desde 2005; VIX de FRED. El bloque 2025+ sigue sellado.
- **Horizonte principal:** 5 sesiones. Las de 1 y 2 sesiones solo se describen.
- **A (vigente):** cuantiles 5 % y 95 % de z con todo lo disponible hasta 2021-12-31, fijos durante la prueba.
- **B:** en cada fecha t de la prueba, los cuantiles 5 % y 95 % de los últimos 750 z cuyo resultado ya se conocía en t, es decir, con fecha de origen hasta t − h sesiones.
- **Prueba:** 2022–2024.
- **Métrica:** puntaje de Winkler del rango 5–95 % a 5 sesiones.
- **H1:** B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × trimestre (el de LAB-24), p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, `pronostico_diario` calibra con los últimos 750 z en los horizontes de 1, 2 y 5 sesiones. Se valida en vivo.
- **Descriptivo:**
  - Cobertura por activo.
  - Lo mismo a 1 y 2 sesiones.

## Adenda C7

```propuesta
{"id": "LAB-33", "mecanismo": "La forma de la distribución de rendimientos estandarizados cambia entre épocas (colas, asimetría); unos cuantiles calibrados con la historia reciente se adaptan a esos cambios y mantienen la cobertura prometida, mientras que una calibración fija se queda atrás", "referencia": "Gibbs y Candès 2021 (Adaptive conformal inference under distribution shift, NeurIPS); Vovk, Gammerman y Shafer 2005", "informacion": "cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario", "frecuencia": "diaria (horizonte de 5 sesiones)", "variantes": 1, "n_esperado": 7500, "sigma": 0.04, "efecto_esperado": 0.002}
```
