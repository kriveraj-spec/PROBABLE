# Pruebas de estrés del agente

Generado por `herramientas/estres.py`. SPY con 10 000 USD simulados; pronóstico calibrado solo con datos anteriores a cada crisis; decisión al cierre y ejecución al cierre siguiente, costo 0,05 %.

| Crisis | Cuenta | Resultado | Peor caída | Peor semana | Exposición media |
|---|---|---:|---:|---:|---:|
| Crisis financiera 2008 | mantener SPY | -36.6 % | -46.1 % | -19.8 % | 99 % |
| Crisis financiera 2008 | agente: tamaño por riesgo | -10.8 % | -13.8 % | -6.0 % | 22 % |
| Crisis financiera 2008 | agente: tamaño + freno | -10.8 % | -13.8 % | -6.0 % | 22 % |
| Covid 2020 | mantener SPY | -5.4 % | -33.7 % | -18.0 % | 99 % |
| Covid 2020 | agente: tamaño por riesgo | -4.7 % | -12.1 % | -7.2 % | 33 % |
| Covid 2020 | agente: tamaño + freno | -5.1 % | -12.1 % | -7.2 % | 33 % |
| Inflación y tasas 2022 | mantener SPY | -18.7 % | -24.5 % | -10.1 % | 100 % |
| Inflación y tasas 2022 | agente: tamaño por riesgo | -11.0 % | -13.2 % | -3.9 % | 43 % |
| Inflación y tasas 2022 | agente: tamaño + freno | -10.9 % | -12.2 % | -3.9 % | 37 % |

## Lectura (Claude)

- **En las tres crisis, el agente pierde mucho menos que mantener SPY.**

  | Crisis | Peor caída del agente | Peor caída de mantener SPY |
  |---|---:|---:|
  | 2008 | −14 % | −46 % |
  | 2020 | −12 % | −34 % |
  | 2022 | −12 a −13 % | −25 % |

  Lo logra porque el VIX alto reduce el tamaño (exposición media de 22 % a 43 %).
- **2008 es fuera de muestra:** el pronóstico se calibró solo con 1993 a agosto de 2008.
- **Su peor semana sigue siendo dura:** −6 % en 2008 y −7 % en 2020, frente a la promesa de −2 % en el escenario del 5 %.
  - En los crash rápidos, el VIX sube el mismo día de la caída y la decisión se ejecuta al día siguiente. Por eso la primera semana llega con exposición alta.
  - Es una debilidad real, ya conocida: el pronóstico controla bien las semanas malas «normales», no el primer golpe de una crisis.
- **El freno por colas casi no cambia nada aquí:** arranca sin memoria y necesita varias semanas de errores para actuar. Ayuda en crisis largas (2022: −12,2 % frente a −13,2 %), no en las cortas.
- **En 2020 el agente no recupera tanto como mantener:** tras el rebote de abril sigue con poca exposición. Es el costo del tamaño por riesgo (lección L12).
