# LAB-R10 · el hueco invertido (IFVG) y el bajo más bajo según su volumen (protocolo)

Autor: Claude. Fecha: 2026-12-28. Pre-registro: este archivo y `herramientas/labr10.py` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labr10`).

Rivera mandó cinco capturas de un video de Instagram (by_nohemigarza, futuro micro del Nasdaq, velas de 1 minuto) y su propia idea: «toca bajo, luego sube y baja más que el bajo y luego depende del volumen de ese bajo capaz sube otra vez y al revés y así». Son cuatro pruebas.

## Las reglas (compra; la venta es el espejo)

Un **hueco** es bajista cuando el máximo de una vela queda por debajo del mínimo de dos velas antes. Se **invierte** cuando una vela cierra por encima de él.

| | regla | de dónde sale |
|---|---|---|
| **I1** | cae dejando un hueco; rebota hasta tocarlo; baja más que el bajo anterior; una vela cierra sobre el hueco | dibujo y dos ejemplos del video |
| **I2** | rompe por primera vez el bajo de Asia (20:00–24:00 de Nueva York), Londres (02:00–05:00) o la sesión previa de Nueva York; en 30 minutos una vela cierra sobre un hueco bajista de esa caída | comentario de javierdavidayre |
| **V1** | toca un bajo, rebota, baja más y en cinco velas vuelve a cerrar encima, con **más** volumen que en el primer bajo | idea de Rivera |
| **V2** | igual, con **menos** volumen | idea de Rivera |

- Entrada: apertura del minuto siguiente, de 9:30 a 15:30. Salida: stop, objetivo o el cierre de las 16:00. Objetivo a la misma distancia que el stop (1 a 1, como dice el comentario).
- Stop de I1 e I2: el mínimo de las tres últimas velas, la «mecha que cubre el IFVG». En V1 y V2, el bajo más bajo.
- Hueco mínimo: media vela normal. Vale 60 minutos. En V: el primer bajo es el menor de 20 velas antes y 5 después, y el rebote mide al menos dos velas normales.
- Volumen: el de cada minuto entre el promedio de ese mismo minuto en 20 sesiones, para que la hora no engañe. Rivera no dijo si espera mucho o poco, así que las dos lecturas quedan fijadas antes de mirar.

Las capturas no dan medidas exactas. Los tamaños y plazos de arriba son mi lectura, elegida sin ver resultados.

## Datos

- I1 e I2: Nasdaq 100 por minuto casi las 24 horas (HistData, NSXUSD), 2011–2024. Mitades: 2011–2017 y 2018–2024. Es el índice y no el futuro, y no trae volumen.
- V1 y V2: velas de 1 minuto con todo el volumen (SIP) de SPY, QQQ, IWM, NVDA, AAPL, MSFT, TSLA y AMD, 2016–2024. Mitades: hasta junio de 2020 y desde julio.
- 2025–2026 sigue sellado. Antes de escribir esto solo se revisaron cobertura, tamaño de vela y reloj.

## Prueba

- **Costo:** 1 punto de índice por operación en I1 e I2 (margen, deslizamiento y comisión del contrato micro); en V1 y V2, el de LAB-72.
- **Exceso** = operación − costo − lo que da entrar a la misma hora y del mismo lado en 20 días al azar del mismo tramo, con el mismo stop y objetivo.
- Cada día con operaciones es una observación. p por permutación, unilateral, Holm al 5 % sobre las cuatro.
- **Además hace falta** exceso positivo en las dos mitades y neto positivo.

## Qué tiene de distinto

La bala de plata (LAB-R2) entraba al volver a tocar un hueco **a favor**; aquí se entra cuando el precio atraviesa uno **en contra**. El barrido de LAB-R1 era de velas diarias. Ninguna de las dos miraba el volumen.

## Límites conocidos

- Si una vela toca el stop y el objetivo, cuenta el stop. Eso resta un poco, igual a la regla y al azar.
- 2016–2024 ya se ha mirado muchas veces en estos ocho activos con otras ideas.
- Con unas 3.000 operaciones se distingue un acierto unos 2,5 puntos mayor que el del azar. Menos que eso no alcanzaría para pagar el costo.
- Lo esperable, por LAB-72 y LAB-R2, es que no pase.

## Comprobado antes con precios inventados

En 260 días al azar las cuatro reglas encuentran operaciones, aciertan igual que su comparación y ninguna pasa. El dibujo del video se reconoce, y sin el bajo más bajo no hay entrada.

## Adopción

Pasar da vigilancia **sin órdenes**, después de atacar el resultado. Si no pasa: memoria de errores.

## Adenda C7

Objeción: «otra idea de velas de 1 minuto; ya fallaron 10 reglas y 7 figuras». Respuesta: es cierto y por eso la vara es la misma; se prueba porque Rivera la trajo, tiene regla completa y añade el volumen del segundo bajo, que no se había medido.

## Corrección después de la primera corrida (28-dic-2026)

Codex encontró que el código tomaba el mayor volumen desde el segundo bajo hasta la vela que lo recupera, y no el de la vela que hace ese bajo, que es lo que dice este protocolo. Se corrige y se repite la corrida. La regla escrita, los umbrales y la vara no cambian; I1 e I2 no usan volumen. La primera corrida (ninguna pasó) queda en el historial de Git, en 684fe81.
