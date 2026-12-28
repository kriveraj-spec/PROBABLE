# LAB-DB1 · ¿se puede dibujar cómo seguirá el gráfico? (resultados)

**En corto:** no pasa ninguna. PROBABLE sabe repartir bien la probabilidad (cuando dice 17 %, ocurre 17 %), pero la saca de lo agitado que está el mercado. Mirar la forma del gráfico baja el error 0,07 % a una sesión y nada a una semana; corregirse con cada fallo, 0,13 %. Nada llega al 0,2 % exigido, que es lo que separa una mejora real de la que sale con precios inventados. Acierta si terminará arriba o abajo el 51,1 % de las veces, lo mismo que decir siempre «sube». Su dibujo más probable se parece a lo real en 57 % de las velas, y una línea quieta en 62 %.

79 activos, velas SIP de 15 min. Aprende en 2016–2021 y se juzga una vez en 2022–2024: 231,536 dibujos a una sesión y 55,648 a una semana, en 740 sesiones. 2025 en adelante sigue sellado.

| hipótesis | qué compara | error | error de la base | mejora | p | Holm |
|---|---|---|---|---|---|---|
| H1 | el dibujo de la sesión siguiente: mezcla frente a riesgo | 2.0739 | 2.0754 | +0.07 % | 1.0000 | no pasa |
| H2 | el de la semana siguiente: red frente a riesgo | 2.2892 | 2.2890 | -0.01 % | 1.0000 | no pasa |
| H3 | corregirse con cada fallo frente a quedarse como en 2021 | 2.0758 | 2.0785 | +0.13 % | 0.8660 | no pasa |
| H4 | seguir el rumbo del dibujo frente a comprar siempre | +0.29 pb | 0 | IC 90 % -0.09 a +0.70 | 0.1143 | no pasa |

El error es la sorpresa media. Repartir a ciegas entre los 12 dibujos da 2.4849. La p de H1 a H3 exige más de 0.2 % de mejora.

## La sesión siguiente (26 velas)

Elección en 2020–2021 (error): frecuencia 2.0453, riesgo 2.0426, lineal 2.0433, red 2.0400, parecidos 2.0440, mezcla 2.0399. Base riesgo, elegida mezcla. Frenos: riesgo 0.5, lineal 0.25, red 0.5. Aprendiz: parte de red, paso 0.03, olvido 0.05 (de 12 vidas, error de 2.0347 a 2.0436).

Error en 2022–2024: frecuencia 2.0787, riesgo 2.0754, lineal 2.0755, red 2.0741, parecidos 2.0800, mezcla 2.0739, congelado 2.0785, aprende 2.0758.

### ¿Se movió como el dibujo?

Parecido: porcentaje de velas a medio movimiento normal o menos del dibujo. Acierto: 70 % de parecido o más.

| dibujo | parecido medio | acierto | el mejor de tres | acierto con tres |
|---|---|---|---|---|
| al azar | 33.9 % | 17.3 % | 60.6 % | 41.5 % |
| línea quieta | 61.6 % | 46.5 % | — | — |
| riesgo (sin mirar el dibujo) | 56.9 % | 40.3 % | 77.4 % | 70.8 % |
| mezcla (mira el dibujo) | 57.1 % | 40.6 % | 77.6 % | 71.1 % |
| aprendiz (se corrige) | 57.0 % | 40.4 % | 77.7 % | 71.2 % |

### Los dibujos

| dibujo | termina en | salió | se le dio (aprendiz) |
|---|---|---|---|
| baja fuerte temprano | -3.50 | 0.7 % | 0.8 % |
| baja fuerte | -1.77 | 3.9 % | 3.5 % |
| baja fuerte temprano | -1.71 | 3.8 % | 3.4 % |
| baja temprano | -0.77 | 10.6 % | 9.8 % |
| baja tarde | -0.77 | 12.7 % | 12.0 % |
| casi quieto | -0.02 | 18.2 % | 18.8 % |
| casi quieto | +0.06 | 18.1 % | 18.8 % |
| sube temprano | +0.80 | 11.5 % | 11.7 % |
| sube tarde | +0.80 | 13.2 % | 13.7 % |
| sube fuerte temprano | +1.73 | 3.5 % | 3.6 % |
| sube fuerte tarde | +1.84 | 3.4 % | 3.2 % |
| sube fuerte temprano | +3.53 | 0.5 % | 0.5 % |

### Lo que dijo y lo que pasó (aprendiz)

| dijo | veces | pasó |
|---|---|---|
| 0.8 % | 838,869 | 0.7 % |
| 3.3 % | 369,955 | 3.5 % |
| 7.3 % | 576,641 | 7.7 % |
| 12.8 % | 246,486 | 13.5 % |
| 17.3 % | 562,467 | 16.9 % |
| 22.5 % | 184,014 | 21.6 % |

### Qué falló

137,935 dibujos fallados de 231,536. Causa: lo que, sabido de antemano, más habría bajado el error.

| causa | parte de los fallos |
|---|---|
| fue al revés | 36.0 % |
| se movió más o menos de lo dibujado | 24.3 % |
| lo arrastró el mercado entero | 21.2 % |
| el salto de la noche | 16.1 % |
| algo propio del activo que el gráfico no mostraba | 2.4 % |

La causa se repite en el fallo siguiente del mismo activo el 33.8 % de las veces; por pura frecuencia sería 26.0 %.

### Por cortes (mejora del error)

| corte | dibujo frente a base | aprendiz frente a congelado | aprendiz frente a base |
|---|---|---|---|
| 2022 | +0.12 % | +0.23 % | +0.00 % |
| 2023 | +0.06 % | +0.14 % | -0.05 % |
| 2024 | +0.03 % | +0.01 % | -0.03 % |
| 10:30 | +0.10 % | +0.09 % | +0.05 % |
| 12:30 | +0.09 % | +0.26 % | -0.03 % |
| 14:30 | +0.03 % | +0.09 % | -0.07 % |
| 16:00 | +0.07 % | +0.08 % | -0.03 % |

Rumbo: mezcla acierta si termina arriba o abajo el 51.1 % (subió el 51.1 %). Frente a comprar siempre, +0.29 pb (p 0.1143).

## La semana siguiente (5 sesiones)

Elección en 2020–2021 (error): frecuencia 2.2480, riesgo 2.2457, lineal 2.2480, red 2.2441, parecidos 2.2516, mezcla 2.2451. Base riesgo, elegida red. Frenos: riesgo 0.25, lineal 0.1, red 0.25. Aprendiz: parte de red, paso 0.01, olvido 0.05 (de 12 vidas, error de 2.2413 a 2.3044).

Error en 2022–2024: frecuencia 2.2926, riesgo 2.2890, lineal 2.2902, red 2.2892, parecidos 2.2984, mezcla 2.2900, congelado 2.2924, aprende 2.2897.

### ¿Se movió como el dibujo?

Parecido: porcentaje de velas a medio movimiento normal o menos del dibujo. Acierto: 70 % de parecido o más.

| dibujo | parecido medio | acierto | el mejor de tres | acierto con tres |
|---|---|---|---|---|
| al azar | 32.5 % | 16.5 % | 57.4 % | 39.3 % |
| línea quieta | 54.1 % | 37.4 % | — | — |
| riesgo (sin mirar el dibujo) | 49.2 % | 32.0 % | 68.1 % | 56.9 % |
| red (mira el dibujo) | 49.4 % | 32.2 % | 68.2 % | 57.1 % |
| aprendiz (se corrige) | 49.5 % | 32.2 % | 68.3 % | 57.2 % |

### Los dibujos

| dibujo | termina en | salió | se le dio (aprendiz) |
|---|---|---|---|
| baja fuerte temprano | -3.56 | 0.8 % | 1.2 % |
| baja fuerte | -2.17 | 4.7 % | 4.1 % |
| baja | -1.20 | 8.5 % | 6.8 % |
| baja temprano | -1.07 | 7.9 % | 6.4 % |
| casi quieto | -0.34 | 13.7 % | 13.4 % |
| baja poco temprano | -0.33 | 13.3 % | 12.6 % |
| sube poco temprano | +0.35 | 14.5 % | 15.9 % |
| sube poco tarde | +0.37 | 14.2 % | 15.4 % |
| sube temprano | +1.08 | 8.7 % | 9.5 % |
| sube | +1.24 | 9.1 % | 9.6 % |
| sube fuerte | +2.18 | 4.1 % | 4.3 % |
| sube fuerte temprano | +3.59 | 0.6 % | 0.8 % |

### Lo que dijo y lo que pasó (aprendiz)

| dijo | veces | pasó |
|---|---|---|
| 1.0 % | 108,545 | 0.7 % |
| 4.0 % | 101,745 | 4.3 % |
| 7.5 % | 200,931 | 8.2 % |
| 12.7 % | 175,092 | 12.7 % |
| 16.1 % | 81,452 | 14.6 % |
| 20.2 % | 11 | 0.0 % |

### Qué falló

37,714 dibujos fallados de 55,648. Causa: lo que, sabido de antemano, más habría bajado el error.

| causa | parte de los fallos |
|---|---|
| fue al revés | 32.4 % |
| el salto de la noche | 24.5 % |
| lo arrastró el mercado entero | 21.2 % |
| se movió más o menos de lo dibujado | 16.3 % |
| algo propio del activo que el gráfico no mostraba | 5.6 % |

### Por cortes (mejora del error)

| corte | dibujo frente a base | aprendiz frente a congelado | aprendiz frente a base |
|---|---|---|---|
| 2022 | -0.07 % | +0.25 % | -0.02 % |
| 2023 | -0.01 % | +0.18 % | +0.03 % |
| 2024 | +0.05 % | -0.08 % | -0.11 % |
| 16:00 | -0.01 % | +0.12 % | -0.03 % |

Rumbo: red acierta si termina arriba o abajo el 51.6 % (subió el 51.7 %). Frente a comprar siempre, -1.06 pb (p 0.9780).

Fuente: velas SIP de Alpaca. Solo se publican resultados agregados. Es simulación: un dibujo probable no dice si conviene comprar.
