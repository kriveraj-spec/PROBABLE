# Freno por colas (`probable/freno.py`)

**Qué hace:** el agente aprende de sus peores errores.
- Promete que una semana cae por debajo de su límite del 5 % (p05) solo 1 de cada 20 veces.
- Si en vivo eso pasa más seguido, con al menos 90 % de certeza bayesiana, reduce el tamaño en proporción, como mínimo a la mitad.
- Nunca agranda el tamaño.

**Reglas fijas:** se registraron en el commit `355f159` **antes** de evaluarlas y no se ajustaron después:
- previa Beta(1, 19);
- cada calificación pesa 1/h;
- umbral de certeza 0,90;
- piso 0,5.

## Evaluación: 15 arranques en vivo, uno por año, 2010–2024

Cada arranque es un año que empieza sin memoria, con los 10 mercados del agente calibrados hasta 2009. El estudio está en `herramientas/estudio_freno.py`.

| Año | Rupturas de p05 | Días frenando | Factor mínimo | Semanas malas sin → con freno | Tamaño medio sin → con |
|---|---:|---:|---:|---|---|
| 2010 | 2.5 % | 0.0 % | 1.00 | 2.5 % → 2.5 % | 43.0 % → 43.0 % |
| 2011 | 3.9 % | 0.0 % | 1.00 | 3.9 % → 3.9 % | 41.5 % → 41.5 % |
| 2012 | 2.8 % | 0.0 % | 1.00 | 2.8 % → 2.8 % | 50.9 % → 50.9 % |
| 2013 | 3.1 % | 0.0 % | 1.00 | 3.1 % → 3.1 % | 59.7 % → 59.7 % |
| 2014 | 4.7 % | 0.8 % | 0.50 | 4.7 % → 4.7 % | 64.0 % → 63.8 % |
| 2015 | 5.7 % | 0.0 % | 1.00 | 5.7 % → 5.7 % | 54.9 % → 54.9 % |
| 2016 | 3.4 % | 2.8 % | 0.50 | 3.4 % → 3.4 % | 57.8 % → 57.2 % |
| 2017 | 2.4 % | 0.0 % | 1.00 | 2.1 % → 2.1 % | 78.2 % → 78.2 % |
| 2018 | 8.8 % | 73.3 % | 0.50 | 8.5 % → 4.5 % | 62.1 % → 45.6 % |
| 2019 | 3.2 % | 0.0 % | 1.00 | 3.1 % → 3.1 % | 61.1 % → 61.1 % |
| 2020 | 6.4 % | 85.0 % | 0.50 | 6.4 % → 2.9 % | 38.2 % → 27.0 % |
| 2021 | 3.3 % | 0.0 % | 1.00 | 3.3 % → 3.3 % | 48.9 % → 48.9 % |
| 2022 | 6.4 % | 78.1 % | 0.50 | 6.4 % → 3.9 % | 38.0 % → 27.2 % |
| 2023 | 2.8 % | 0.0 % | 1.00 | 2.8 % → 2.8 % | 53.4 % → 53.4 % |
| 2024 | 4.8 % | 0.0 % | 1.00 | 4.8 % → 4.8 % | 57.3 % → 57.3 % |
| **Media** | 4.3 % | 16.0 % | | 4.2 % → 3.6 % | 53.9 % → 51.3 % |

## Lectura
- **Años malos:** el freno se activa justo en 2018, 2020 y 2022, cuando el modelo rompía su cola entre 6 y 9 % de las veces. En esos años baja las semanas malas a 3–5 %, es decir, cumple la promesa.
- **Años normales:** casi no se activa. Hubo dos falsas alarmas breves, en 2014 y 2016.
- **Costo:** el tamaño medio baja de 53,9 % a 51,3 %.
- **Debilidades:**
  - Un mismo día malo rompe la cola de varios mercados a la vez. Por eso la muestra efectiva es menor de lo que el freno supone, y cuando frena casi siempre llega al piso de 0,5.
  - El estudio no incluye la corrección de escala aprendida, que en vivo actúa en paralelo.
  - 2010–2024 ya se había usado para validar el pronóstico, aunque no para fijar estas reglas.
