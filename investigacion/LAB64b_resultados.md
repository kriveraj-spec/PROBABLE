# LAB-64b · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)

Generado por `herramientas/lab64b.py` con el protocolo `investigacion/LAB64b.md`. Nota de cada vida: pb por oportunidad sobre «siempre sube».

En esta corrida el cerebro vivió **5000 vidas a ciegas** (total acumulado: 15000), cada una de ~500 sesiones remuestreadas de 2016–2021 con 8 activos al azar. Entre vidas aprendió cuál de 216 formas de aprender rinde. 2022–2024 no entró al gimnasio; se usa solo para verificar. Corrida de continuación (ya llevaba 10000 vidas). El veredicto pre-registrado es el de la primera corrida; esta verificación es descriptiva porque 2022–2024 ya se miró.

**Elegida:** robustos, olvido 0.9999, previa 20000, umbral 3 (nota en el gimnasio -1.25 pb por oportunidad en 2176 vidas).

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
| 15000 | robustos, olvido 0.9999, previa 20000, umbral 3 | -1.25 | -2.695 | -16.879 | 39 % |

## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)

| Configuración | Vidas | Nota media (pb por oportunidad) |
|---|---|---|
| robustos, olvido 0.9999, previa 20000, umbral 3 | 2176 | -1.253 |
| robustos, olvido 1.0, previa 20000, umbral 3 | 1086 | -1.260 |
| robustos, olvido 0.99999, previa 20000, umbral 3 | 903 | -1.413 |
| robustos, olvido 0.99995, previa 20000, umbral 3 | 398 | -1.852 |
| robustos, olvido 0.99999, previa 20000, umbral 1 | 543 | -2.198 |
| robustos, olvido 0.9999, previa 20000, umbral 1 | 423 | -2.220 |
| todo, olvido 0.99999, previa 200, umbral 1 | 11 | -16.733 |
| todo, olvido 1.0, previa 20000, umbral 0 | 13 | -16.756 |
| sin gráficos, olvido 1.0, previa 20000, umbral 0 | 11 | -16.879 |
| gráfico diario, olvido 1.0, previa 2000, umbral 0 | 10 | -17.586 |

Por qué mira: sin gráficos -15.12 pb (500 vidas) · todo -14.98 pb (509 vidas) · solo gráficos -6.79 pb (1841 vidas) · gráfico diario -13.95 pb (568 vidas) · velas y volumen -5.67 pb (2440 vidas) · robustos -2.58 pb (9142 vidas)

## Rasgos con signo estable entre mundos

Un rasgo es robusto si apunta al mismo lado en ≥ 90 % de los mundos en al menos 2 plazos (15000 mundos). Robustos: f12.

| Rasgo | 2 h | al cierre de hoy | al cierre de mañana | a 5 días |
|---|---|---|---|---|
| f12 | 79 % | 91 % | 92 % | 94 % |
| d_cierre_extremo | 83 % | 87 % | 79 % | 84 % |
| f4 | 71 % | 77 % | 84 % | 86 % |
| f14 | 63 % | 83 % | 85 % | 85 % |
| f16 | 66 % | 81 % | 84 % | 84 % |
| d_amplitud | 87 % | 86 % | 63 % | 76 % |
| d_vol_regimen | 82 % | 79 % | 70 % | 70 % |
| gann_cruce | 94 % | 72 % | 83 % | 52 % |
| sop | 96 % | 78 % | 65 % | 55 % |
| d_tlt5 | 70 % | 79 % | 74 % | 70 % |
| rel_spy | 59 % | 72 % | 75 % | 86 % |
| linea_res | 61 % | 76 % | 75 % | 77 % |
