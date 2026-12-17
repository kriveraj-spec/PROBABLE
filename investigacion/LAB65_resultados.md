# LAB-65 · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)

Generado por `herramientas/lab65.py` con el protocolo `investigacion/LAB65.md`. Nota de cada vida: pb por oportunidad sobre «siempre sube».

En esta corrida el cerebro vivió **5000 vidas a ciegas** (total acumulado: 5000), cada una de ~500 sesiones remuestreadas de 2016–2021 con 20 activos al azar. Entre vidas aprendió cuál de 216 formas de aprender rinde. 2022–2024 no entró al gimnasio; se usa solo para verificar. Esta es la **primera corrida**: su veredicto es el pre-registrado.

**Elegida:** robustos, olvido 0.99995, previa 20000, umbral 3 (nota en el gimnasio -4.30 pb por oportunidad en 106 vidas).

## Hipótesis (2022–2024, orden de reloj, 79 activos)

- **H1 (cuando entra, gana tras costos y a «siempre sube»):** 37191 apuestas; neto -4.10 pb (p 0.543); sobre la deriva -30.73 pb (p 0.929). **No pasa.**
- **H2 (lo aprendido en el gimnasio mejora al cerebro por defecto):** +23.171 pb por oportunidad y sesión (p 0.231). **No pasa.**
- **H3 (gana a esperar siempre):** -2.565 pb por oportunidad (p 0.525). **No pasa.**

| Cerebro | Oportunidades | Entra | Dice sube | Acierto | Neto por apuesta (pb) | Sobre deriva (pb) | Por oportunidad (pb) |
|---|---|---|---|---|---|---|---|
| elegido por el gimnasio | 59487 | 63 % | 98 % | 50.0 % | -4.10 | -30.73 | -2.565 |
| por defecto (cerebro-v1 sin explorar) | 59487 | 99 % | 72 % | 48.6 % | -25.89 | -95.24 | -25.736 |

## Curva de aprendizaje: ¿lo que aprende en el gimnasio sirve fuera?

Si la nota del gimnasio sube pero la verificación no, aprendió el pasado de memoria (sobreajuste).

| Vidas | Configuración elegida | Nota en el gimnasio (pb) | Verificación 2022–2024 (pb netos por oportunidad) | Sobre deriva por oportunidad (pb) | Entra |
|---|---|---|---|---|---|
| 10 | todo, olvido 0.99995, previa 2000, umbral 0 | -31.76 | -25.736 | -94.676 | 99 % |
| 30 | todo, olvido 0.99995, previa 2000, umbral 0 | -31.76 | -25.736 | -94.676 | 99 % |
| 100 | todo, olvido 0.99995, previa 2000, umbral 0 | -31.76 | -25.736 | -94.676 | 99 % |
| 300 | todo, olvido 0.99995, previa 2000, umbral 0 | -31.76 | -25.736 | -94.676 | 99 % |
| 1000 | robustos, olvido 0.9999, previa 20000, umbral 0 | -5.93 | -29.500 | -102.298 | 91 % |
| 3000 | robustos, olvido 0.99999, previa 20000, umbral 1 | -8.21 | +69.333 | +0.000 | 99 % |
| 5000 | robustos, olvido 0.99995, previa 20000, umbral 3 | -4.30 | -2.565 | -19.213 | 63 % |

## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)

| Configuración | Vidas | Nota media (pb por oportunidad) |
|---|---|---|
| robustos, olvido 0.99995, previa 20000, umbral 3 | 106 | -4.221 |
| robustos, olvido 0.9999, previa 20000, umbral 3 | 100 | -4.364 |
| robustos, olvido 0.99999, previa 20000, umbral 3 | 144 | -4.732 |
| robustos, olvido 1.0, previa 200, umbral 1 | 63 | -5.416 |
| reversión, olvido 0.99995, previa 20000, umbral 3 | 73 | -5.596 |
| robustos, olvido 0.9999, previa 20000, umbral 0 | 79 | -5.785 |
| todo, olvido 0.9999, previa 20000, umbral 3 | 13 | -35.295 |
| volumen y riesgo, olvido 0.99999, previa 2000, umbral 1 | 11 | -36.168 |
| volumen y riesgo, olvido 0.9999, previa 20000, umbral 0 | 12 | -36.359 |
| todo, olvido 0.99999, previa 20000, umbral 3 | 10 | -38.272 |

Por qué mira: impulso -37.26 pb (363 vidas) · reversión -16.52 pb (1073 vidas) · todo -43.43 pb (330 vidas) · volumen y riesgo -28.91 pb (543 vidas) · mercado -16.84 pb (1063 vidas) · robustos -11.07 pb (1628 vidas)

## Rasgos con signo estable entre mundos

Un rasgo es robusto si apunta al mismo lado en ≥ 90 % de los mundos en al menos 2 plazos (5000 mundos). Robustos: cierre_extremo.

| Rasgo | 1 día | 1 semana | 2 semanas | 1 mes |
|---|---|---|---|---|
| cierre_extremo | 74 % | 81 % | 80 % | 85 % |
| spy_r5 | 73 % | 82 % | 73 % | 86 % |
| rank_r1 | 93 % | 79 % | 73 % | 58 % |
| r5 | 78 % | 78 % | 66 % | 71 % |
| r1 | 88 % | 70 % | 66 % | 69 % |
| amplitud | 82 % | 66 % | 66 % | 77 % |
| vol_regimen | 66 % | 64 % | 70 % | 77 % |
| mom12 | 67 % | 64 % | 68 % | 65 % |
| volumen | 64 % | 73 % | 71 % | 56 % |
| r20 | 67 % | 66 % | 64 % | 65 % |
| rel_spy20 | 60 % | 65 % | 65 % | 69 % |
| rank_r60 | 54 % | 61 % | 65 % | 71 % |
