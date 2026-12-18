# LAB-64b · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)

Generado por `herramientas/lab64b.py` con el protocolo `investigacion/LAB64b.md`. Nota de cada vida: pb por oportunidad sobre «siempre sube».

En esta corrida el cerebro vivió **5000 vidas a ciegas** (total acumulado: 10000), cada una de ~500 sesiones remuestreadas de 2016–2021 con 8 activos al azar. Entre vidas aprendió cuál de 216 formas de aprender rinde. 2022–2024 no entró al gimnasio; se usa solo para verificar. Corrida de continuación (ya llevaba 5000 vidas). El veredicto pre-registrado es el de la primera corrida; esta verificación es descriptiva porque 2022–2024 ya se miró.

**Elegida:** robustos, olvido 0.9999, previa 20000, umbral 3 (nota en el gimnasio -0.79 pb por oportunidad en 778 vidas).

## Hipótesis (2022–2024, orden de reloj, 16 activos)

- **H1 (cuando entra, gana tras costos y a «siempre sube»):** 35240 apuestas; neto -6.88 pb (p 0.273); sobre la deriva -43.09 pb (p 0.932). **No pasa.**
- **H2 (lo aprendido en el gimnasio mejora al cerebro por defecto):** -1.375 pb por oportunidad y sesión (p 0.554). **No pasa.**
- **H3 (gana a esperar siempre):** -2.695 pb por oportunidad (p 0.619). **No pasa.**

| Cerebro | Oportunidades | Entra | Dice sube | Acierto | Neto por apuesta (pb) | Sobre deriva (pb) | Por oportunidad (pb) |
|---|---|---|---|---|---|---|---|
| elegido por el gimnasio | 89971 | 39 % | 81 % | 48.9 % | -6.88 | -43.09 | -2.695 |
| por defecto (cerebro-v1 sin explorar) | 89971 | 99 % | 67 % | 50.8 % | -1.02 | -25.02 | -1.013 |

## Curva de aprendizaje: ¿lo que aprende en el gimnasio sirve fuera?

Si la nota del gimnasio sube pero la verificación no, aprendió el pasado de memoria (sobreajuste).

| Vidas | Configuración elegida | Nota en el gimnasio (pb) | Verificación 2022–2024 (pb netos por oportunidad) | Sobre deriva por oportunidad (pb) | Entra |
|---|---|---|---|---|---|
| 10000 | robustos, olvido 0.9999, previa 20000, umbral 3 | -0.79 | -2.695 | -16.879 | 39 % |

## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)

| Configuración | Vidas | Nota media (pb por oportunidad) |
|---|---|---|
| robustos, olvido 0.9999, previa 20000, umbral 3 | 778 | -0.792 |
| robustos, olvido 1.0, previa 20000, umbral 3 | 379 | -1.651 |
| robustos, olvido 0.99999, previa 20000, umbral 1 | 387 | -1.706 |
| robustos, olvido 0.99999, previa 20000, umbral 3 | 378 | -1.882 |
| velas y volumen, olvido 0.9999, previa 20000, umbral 3 | 251 | -2.324 |
| robustos, olvido 0.99995, previa 20000, umbral 1 | 208 | -2.372 |
| sin gráficos, olvido 0.99999, previa 200, umbral 3 | 12 | -16.093 |
| sin gráficos, olvido 0.9999, previa 200, umbral 1 | 17 | -16.175 |
| sin gráficos, olvido 0.99995, previa 2000, umbral 3 | 11 | -16.344 |
| gráfico diario, olvido 1.0, previa 2000, umbral 0 | 10 | -17.586 |

Por qué mira: sin gráficos -15.06 pb (472 vidas) · todo -14.68 pb (468 vidas) · solo gráficos -6.65 pb (1588 vidas) · gráfico diario -14.10 pb (531 vidas) · velas y volumen -5.62 pb (2005 vidas) · robustos -2.95 pb (4936 vidas)

## Rasgos con signo estable entre mundos

Un rasgo es robusto si apunta al mismo lado en ≥ 90 % de los mundos en al menos 2 plazos (10000 mundos). Robustos: f12.

| Rasgo | 2 h | al cierre de hoy | al cierre de mañana | a 5 días |
|---|---|---|---|---|
| f12 | 79 % | 91 % | 92 % | 94 % |
| d_cierre_extremo | 82 % | 87 % | 78 % | 84 % |
| f4 | 71 % | 77 % | 84 % | 86 % |
| f14 | 63 % | 83 % | 84 % | 84 % |
| f16 | 65 % | 81 % | 84 % | 84 % |
| d_amplitud | 87 % | 86 % | 62 % | 76 % |
| d_vol_regimen | 82 % | 79 % | 70 % | 71 % |
| gann_cruce | 94 % | 72 % | 83 % | 52 % |
| d_tlt5 | 71 % | 80 % | 75 % | 70 % |
| sop | 96 % | 78 % | 65 % | 55 % |
| rel_spy | 59 % | 72 % | 74 % | 85 % |
| linea_res | 62 % | 76 % | 74 % | 77 % |
