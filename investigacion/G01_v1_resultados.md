# G01 v1 · resultados (diseño, desarrollo y validación)

Rendimientos en % por oportunidad, netos de diferencial SIP. Abstención = 0 no aplica: se comparan medias por operación con igual frecuencia.

| Periodo y feed | A | B | media A | media B | control | p | placebo | B − (A sin B) | mediana B | B recortada 5 % |
|---|---|---|---|---|---|---|---|---|---|---|
| diseno SIP | 510 | 68 | 0.030 | 0.034 | 0.026 | 0.442 | 0.053 | 0.005 | 0.033 | 0.031 |
| desarrollo SIP | 280 | 39 | 0.045 | 0.329 | 0.092 | 0.001 | 0.092 | 0.331 | 0.278 | 0.350 |
| validacion SIP | 241 | 35 | -0.000 | 0.099 | 0.038 | 0.204 | -0.049 | 0.116 | 0.123 | 0.122 |
| SIP todo, solo 9:30 ET | 708 | 79 | 0.013 | 0.095 | | | | | | |
| SIP todo, sin 9:30 ET | 323 | 63 | 0.058 | 0.177 | | | | | | |
| desarrollo IEX | 271 | 59 | 0.052 | 0.140 | 0.056 | 0.106 | 0.059 | 0.112 | 0.187 | 0.136 |
| validacion IEX | 242 | 45 | 0.004 | -0.032 | 0.041 | 0.848 | 0.031 | -0.045 | 0.123 | -0.014 |
| IEX todo, solo 9:30 ET | 339 | 63 | -0.011 | -0.089 | | | | | | |
| IEX todo, sin 9:30 ET | 174 | 41 | 0.109 | 0.302 | | | | | | |

SIP: 1 oportunidades sin cotización
IEX: 0 oportunidades sin cotización

## Dictamen (Claude, 8 dic 2026)

Criterios pre-registrados en [G01 v1](G01_v1.md) §4:

| Criterio | Resultado | ¿Cumple? |
|---|---|---|
| Validación SIP, p < 0,05 frente al control de igual frecuencia | p = 0,204 | **No** |
| B supera al placebo de rango (validación SIP) | 0,099 % frente a −0,049 % | Sí |
| Mismo signo en desarrollo | +0,329 %, p = 0,001 | Sí |
| Réplica IEX con el mismo signo (validación) | −0,032 % | **No** |

**Conclusión: G01 v1 no muestra que el volumen relativo aporte información incremental.** El fuerte resultado de desarrollo (p = 0,001) no se repitió en validación. Es el patrón típico de un efecto inestable o de azar, y justo lo que el pre-registro debía detectar.

Observaciones descriptivas, que no son confirmatorias:

- La media de A ronda +0,03 % por operación después del diferencial, cercana a la deriva normal de SPY.
- **Sin la barra de 9:30 ET**, B rinde más que A con ambos feeds (SIP 0,177 % frente a 0,058 %; IEX 0,302 % frente a 0,109 %). Es una hipótesis surgida después de ver los datos, así que solo puede probarse en una versión nueva con datos no usados.
- En la apertura, el volumen alto no ayuda e incluso perjudica con IEX.

**Siguiente propuesta (G01 v2):** excluir la barra de apertura y ampliar el universo a unos 10 ETF líquidos (SPY, QQQ, IWM, DIA y sectoriales) para tener muestra suficiente. Diseñar con 2016–2024 y probar una sola vez en 2025–2026, que sigue intacto. La prueba final de v1 no se usa, porque v1 ya falló en validación.

**Actualización:** la propuesta se probó en [G01 v2](G01_v2.md) y [no se confirmó](G01_v2_resultados.md).
