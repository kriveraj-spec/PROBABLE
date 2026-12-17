# LAB-64b · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)

Generado por `herramientas/lab64b.py` con el protocolo `investigacion/LAB64b.md`. Nota de cada vida: pb por oportunidad sobre «siempre sube».

En esta corrida el cerebro vivió **5000 vidas a ciegas** (total acumulado: 5000), cada una de ~500 sesiones remuestreadas de 2016–2021 con 8 activos al azar. Entre vidas aprendió cuál de 216 formas de aprender rinde. 2022–2024 no entró al gimnasio; se usa solo para verificar. Esta es la **primera corrida**: su veredicto es el pre-registrado.

**Elegida:** robustos, olvido 0.9999, previa 20000, umbral 3 (nota en el gimnasio -0.69 pb por oportunidad en 150 vidas).

## Hipótesis (2022–2024, orden de reloj, 16 activos)

- **H1 (cuando entra, gana tras costos y a «siempre sube»):** 35241 apuestas; neto -6.88 pb (p 0.273); sobre la deriva -43.09 pb (p 0.932). **No pasa.**
- **H2 (lo aprendido en el gimnasio mejora al cerebro por defecto):** -1.347 pb por oportunidad y sesión (p 0.552). **No pasa.**
- **H3 (gana a esperar siempre):** -2.696 pb por oportunidad (p 0.619). **No pasa.**

| Cerebro | Oportunidades | Entra | Dice sube | Acierto | Neto por apuesta (pb) | Sobre deriva (pb) | Por oportunidad (pb) |
|---|---|---|---|---|---|---|---|
| elegido por el gimnasio | 89971 | 39 % | 81 % | 48.9 % | -6.88 | -43.09 | -2.696 |
| por defecto (cerebro-v1 sin explorar) | 89971 | 99 % | 67 % | 50.8 % | -1.06 | -25.09 | -1.049 |

## Curva de aprendizaje: ¿lo que aprende en el gimnasio sirve fuera?

Si la nota del gimnasio sube pero la verificación no, aprendió el pasado de memoria (sobreajuste).

| Vidas | Configuración elegida | Nota en el gimnasio (pb) | Verificación 2022–2024 (pb netos por oportunidad) | Sobre deriva por oportunidad (pb) | Entra |
|---|---|---|---|---|---|
| 10 | todo, olvido 0.99995, previa 2000, umbral 0 | -18.79 | -1.049 | -24.896 | 99 % |
| 30 | todo, olvido 0.99995, previa 2000, umbral 0 | -18.79 | -1.049 | -24.896 | 99 % |
| 100 | velas y volumen, olvido 0.9999, previa 2000, umbral 0 | -6.23 | -0.782 | -24.975 | 99 % |
| 300 | todo, olvido 0.99995, previa 2000, umbral 0 | -18.79 | -1.049 | -24.896 | 99 % |
| 1000 | robustos, olvido 0.99995, previa 20000, umbral 1 | -1.61 | +5.463 | -9.114 | 73 % |
| 3000 | robustos, olvido 0.99999, previa 20000, umbral 3 | -1.04 | +23.741 | +0.000 | 91 % |
| 5000 | robustos, olvido 0.9999, previa 20000, umbral 3 | -0.69 | -2.696 | -16.878 | 39 % |

## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)

| Configuración | Vidas | Nota media (pb por oportunidad) |
|---|---|---|
| robustos, olvido 0.9999, previa 20000, umbral 3 | 150 | -0.683 |
| robustos, olvido 0.99999, previa 20000, umbral 3 | 163 | -1.028 |
| velas y volumen, olvido 0.9999, previa 20000, umbral 3 | 152 | -1.119 |
| robustos, olvido 0.99995, previa 20000, umbral 3 | 107 | -1.252 |
| robustos, olvido 0.99995, previa 20000, umbral 1 | 88 | -1.572 |
| robustos, olvido 0.99999, previa 200, umbral 3 | 77 | -1.793 |
| gráfico diario, olvido 0.99999, previa 200, umbral 1 | 10 | -13.281 |
| sin gráficos, olvido 0.9999, previa 200, umbral 3 | 11 | -13.466 |
| todo, olvido 1.0, previa 200, umbral 0 | 11 | -15.390 |
| sin gráficos, olvido 0.9999, previa 2000, umbral 3 | 10 | -15.996 |

Por qué mira: sin gráficos -15.35 pb (336 vidas) · todo -15.51 pb (331 vidas) · solo gráficos -6.40 pb (967 vidas) · gráfico diario -13.90 pb (371 vidas) · velas y volumen -5.41 pb (1088 vidas) · robustos -3.41 pb (1907 vidas)

## Rasgos con signo estable entre mundos

Un rasgo es robusto si apunta al mismo lado en ≥ 90 % de los mundos en al menos 2 plazos (5000 mundos). Robustos: f12.

| Rasgo | 2 h | al cierre de hoy | al cierre de mañana | a 5 días |
|---|---|---|---|---|
| f12 | 80 % | 91 % | 92 % | 94 % |
| d_cierre_extremo | 82 % | 87 % | 78 % | 85 % |
| f4 | 71 % | 78 % | 84 % | 87 % |
| f16 | 66 % | 81 % | 84 % | 84 % |
| d_amplitud | 87 % | 87 % | 63 % | 77 % |
| f14 | 63 % | 82 % | 84 % | 84 % |
| d_vol_regimen | 82 % | 78 % | 70 % | 70 % |
| gann_cruce | 94 % | 71 % | 82 % | 51 % |
| d_tlt5 | 71 % | 79 % | 75 % | 70 % |
| sop | 96 % | 78 % | 65 % | 54 % |
| rel_spy | 59 % | 72 % | 74 % | 86 % |
| linea_res | 62 % | 76 % | 73 % | 77 % |
