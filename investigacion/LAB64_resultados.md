# LAB-64 · resultados (gimnasio a ciegas: el cerebro revive la historia miles de veces)

Generado por `herramientas/lab64.py` con el protocolo `investigacion/LAB64.md`.

En esta corrida el cerebro vivió **5000 vidas a ciegas** (total acumulado: 5000), cada una de ~500 sesiones remuestreadas de 2016–2021 con 8 activos al azar. Entre vidas aprendió cuál de 216 formas de aprender rinde. 2022–2024 no entró al gimnasio; se usa solo para verificar. Esta es la **primera corrida**: su veredicto es el pre-registrado.

**Elegida:** robustos, olvido 1.0, previa 200, umbral 0 (nota en el gimnasio +40.74 pb por oportunidad en 154 vidas).

## Hipótesis (2022–2024, orden de reloj, 16 activos)

- **H1 (cuando entra, gana tras costos y a «siempre sube»):** 89849 apuestas; neto +26.98 pb (p 0.080); sobre la deriva +0.00 pb (p 1.000). **No pasa.**
- **H2 (lo aprendido en el gimnasio mejora al cerebro por defecto):** +28.512 pb por oportunidad y sesión (p 0.059). **No pasa.**
- **H3 (gana a esperar siempre):** +26.948 pb por oportunidad (p 0.082). **No pasa.**

| Cerebro | Oportunidades | Entra | Acierto | Neto por apuesta (pb) | Sobre deriva (pb) | Por oportunidad (pb) |
|---|---|---|---|---|---|---|
| elegido por el gimnasio | 89971 | 100 % | 53.5 % | +26.98 | +0.00 | +26.948 |
| por defecto (cerebro-v1 sin explorar) | 89971 | 99 % | 50.8 % | -1.06 | -25.09 | -1.049 |

## Curva de aprendizaje: ¿lo que aprende en el gimnasio sirve fuera?

Si la nota del gimnasio sube pero la verificación no, aprendió el pasado de memoria (sobreajuste).

| Vidas | Configuración elegida | Nota en el gimnasio (pb) | Verificación 2022–2024 (pb por oportunidad) | Entra |
|---|---|---|---|---|
| 10 | sin gráficos, olvido 0.99995, previa 200, umbral 3 | +26.57 | -2.752 | 88 % |
| 30 | velas y volumen, olvido 0.9999, previa 20000, umbral 1 | +27.12 | +0.236 | 80 % |
| 100 | sin gráficos, olvido 0.9999, previa 2000, umbral 3 | +26.34 | -11.495 | 88 % |
| 300 | solo gráficos, olvido 0.99999, previa 2000, umbral 0 | +37.48 | +26.894 | 100 % |
| 1000 | robustos, olvido 0.9999, previa 2000, umbral 3 | +36.35 | +9.432 | 80 % |
| 3000 | robustos, olvido 0.99995, previa 200, umbral 1 | +40.60 | -1.868 | 88 % |
| 5000 | robustos, olvido 1.0, previa 200, umbral 0 | +40.74 | +26.948 | 100 % |

## Lo que aprendió sobre cómo aprender (mejores y peores, ≥ 10 vidas)

| Configuración | Vidas | Nota media (pb por oportunidad) |
|---|---|---|
| robustos, olvido 1.0, previa 200, umbral 0 | 154 | +40.214 |
| robustos, olvido 0.99995, previa 200, umbral 1 | 187 | +40.170 |
| robustos, olvido 0.99999, previa 2000, umbral 1 | 157 | +40.089 |
| velas y volumen, olvido 1.0, previa 2000, umbral 0 | 178 | +39.900 |
| robustos, olvido 0.99999, previa 200, umbral 0 | 80 | +39.364 |
| robustos, olvido 0.99999, previa 20000, umbral 0 | 125 | +38.995 |
| velas y volumen, olvido 0.99999, previa 2000, umbral 3 | 11 | +17.175 |
| sin gráficos, olvido 0.99995, previa 20000, umbral 3 | 10 | +16.805 |
| gráfico diario, olvido 0.99995, previa 20000, umbral 1 | 12 | +16.128 |
| todo, olvido 0.99999, previa 200, umbral 0 | 10 | +16.010 |

Por qué mira: sin gráficos +23.74 pb (370 vidas) · todo +21.95 pb (317 vidas) · gráfico diario +23.60 pb (377 vidas) · velas y volumen +35.44 pb (1212 vidas) · solo gráficos +31.51 pb (733 vidas) · robustos +37.36 pb (1991 vidas)

## Rasgos con signo estable entre mundos

Un rasgo es robusto si apunta al mismo lado en ≥ 90 % de los mundos en al menos 2 plazos (5000 mundos). Robustos: f12, noticias.

| Rasgo | 2 h | al cierre de hoy | al cierre de mañana | a 5 días |
|---|---|---|---|---|
| noticias | 100 % | 100 % | 100 % | 100 % |
| f12 | 80 % | 91 % | 92 % | 94 % |
| d_cierre_extremo | 82 % | 87 % | 78 % | 85 % |
| f4 | 71 % | 78 % | 84 % | 87 % |
| f16 | 66 % | 81 % | 84 % | 84 % |
| d_amplitud | 87 % | 87 % | 63 % | 77 % |
| f14 | 63 % | 82 % | 84 % | 84 % |
| d_vol_regimen | 82 % | 78 % | 70 % | 70 % |
| gann_cruce | 94 % | 71 % | 82 % | 51 % |
| d_cper5 | 75 % | 56 % | 78 % | 86 % |
| d_tlt5 | 71 % | 79 % | 75 % | 70 % |
| sop | 96 % | 78 % | 65 % | 54 % |
