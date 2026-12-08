# Contexto del cerebro

Esta carpeta es la memoria persistente del cerebro, independiente del chat (B1 de [Plan_cerebro](../Plan_cerebro.md)). Solo guarda agregados y nunca datos de proveedores.

| Archivo | Qué guarda | Quién lo escribe |
|---|---|---|
| [regimenes.md](regimenes.md) | Clasificación de los meses de 1927–2024 por régimen, qué pasó después y su validación fuera de muestra | `herramientas/contexto.py` |
| [lecciones.md](lecciones.md) | Las lecciones aprendidas, en forma de reglas para el cerebro | Claude y Codex, a mano |

## Lo que dice la validación (1970–2024, 659 meses fuera de muestra)

- **Dirección: no anticipa.** Ni el régimen ni los 24 meses más parecidos pronostican el mes siguiente mejor que la media histórica (R² fuera de muestra de −2,3 % y −4,4 %). La probabilidad de subida de los análogos está peor calibrada que la frecuencia histórica (Brier 0,250 frente a 0,240). Las "tendencias que se repiten", tomadas como analogías del mes, **no dicen hacia dónde va el mercado**.
- **Riesgo: sí anticipa, y mucho.**

  | Volatilidad del mes | Desviación del mes siguiente | Probabilidad de que el mes siguiente caiga más de 5 % |
  |---|---|---|
  | Calma | 2,9 % | 2,3 % |
  | Normal | 4,0 % | 6,8 % |
  | Tensión | 5,6 % | 16,5 % |

  La correlación entre la volatilidad de hoy y el movimiento absoluto del mes siguiente es de 0,36.
- **Consecuencia para el cerebro:** el contexto sirve para **dimensionar el riesgo y la incertidumbre** (cuánto se puede perder y con qué probabilidad), no para apostar a una dirección. El simulador de escenarios (B2) usará el régimen para la **anchura** de las distribuciones, no para su centro.
