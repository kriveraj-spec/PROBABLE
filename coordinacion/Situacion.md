# Situación a las 01-01 22:31 de Lima (simulación)

Generado por `herramientas/situacion.py`. Todo es simulación en la cuenta paper: un estado no es una orden y una decisión no confirma una ejecución. ⚠ = el precio ya rompió la invalidación.

## Datos

- El dinero que ningún libro usa está en VOO (34.566 acciones, simulación); se vende cuando otro libro lo pide.

## Alertas nuevas

- Ninguna.

## Qué haría el agente (a días, simulación)

Solo el libro «agente» (pronóstico a 5 días con su tamaño por riesgo). Compara lo que tenía antes de su última decisión con lo de ahora. No hay ventaja de dirección demostrada: es un tamaño por riesgo, no una apuesta.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 5 % peor a 5 días: -3.2 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 487.16 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| IWM | MANTENIMIENTO | 5 % peor a 5 días: -4.5 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 254.52 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| QQQ | MANTENIMIENTO | 5 % peor a 5 días: -4.8 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 10 % del capital | bajo 647.55 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| SPY | MANTENIMIENTO | 5 % peor a 5 días: -3.3 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 15 % del capital | bajo 712.20 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLE | MANTENIMIENTO | 5 % peor a 5 días: -5.7 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 9 % del capital | bajo 61.12 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLF | MANTENIMIENTO | 5 % peor a 5 días: -4.6 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 53.79 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLK | MANTENIMIENTO | 5 % peor a 5 días: -4.1 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 12 % del capital | bajo 159.91 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLV | MANTENIMIENTO | 5 % peor a 5 días: -3.2 %; confianza media; solo 11 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 177.11 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |

## Posiciones abiertas de la cuenta paper

Suma de todos los libros, incluidos los experimentos y los controles al azar: muestra órdenes y conciliación, **no** recomendaciones.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 3.156 acciones según los libros | mantener | bajo 487.16 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| GLD | ENTRADA | de 1.859 a 21.612 acciones | orden ya enviada: se ejecuta a la apertura | sin pronóstico a 1 día | 04-01 18:15 (rutina diaria) |
| IWM | REDUCCIÓN | de 27.197 a 4.907 acciones | orden ya enviada: se ejecuta a la apertura | bajo 254.52 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| QQQ | ENTRADA | de 4.832 a 4.852 acciones | orden ya enviada: se ejecuta a la apertura | bajo 647.55 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| SPY | REDUCCIÓN | de 34.417 a 33.798 acciones | orden ya enviada: se ejecuta a la apertura | bajo 712.20 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| TLT | REDUCCIÓN | de 194.038 a 114.293 acciones | orden ya enviada: se ejecuta a la apertura | sin pronóstico a 1 día | 04-01 18:15 (rutina diaria) |
| XLE | REDUCCIÓN | de 50.050 a 49.666 acciones | orden ya enviada: se ejecuta a la apertura | bajo 61.12 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLF | ENTRADA | de 22.989 a 129.778 acciones | orden ya enviada: se ejecuta a la apertura | bajo 53.79 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLK | ENTRADA | de 8.215 a 8.264 acciones | orden ya enviada: se ejecuta a la apertura | bajo 159.91 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |
| XLV | REDUCCIÓN | de 8.729 a 8.711 acciones | orden ya enviada: se ejecuta a la apertura | bajo 177.11 (escenario malo a 1 día) | 04-01 18:15 (rutina diaria) |

## Vigilancia

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|

## ¿Acierta? Decisiones a 2 h ya calificadas (en vivo)

Acierto de ENTRAR: el movimiento cubrió el costo de ida y vuelta. Acierto de ESPERAR: no lo habría cubierto. Activos con costos muy distintos (cripto) se mezclan: es un termómetro, no una prueba.

| decisión | casos | movimiento medio después (pb) | acierto |
|---|---:|---:|---:|
| ENTRAR | 0 | – | – |
| ESPERAR | 3786 | -0.6 | 57 % |

**Dirección (liga en vivo, LAB-42):** ninguna señal de dirección validada; no se apuesta a la dirección. moneda (control): 48 % de acierto en 841 apuestas, -6.1 pb sobre «siempre sube»; ruptura sigue (LAB-40): 55 % de acierto en 44 apuestas, +2.5 pb sobre «siempre sube»; noticias-v1 (LAB-47): 35 % de acierto en 20 apuestas, -38.9 pb sobre «siempre sube»; forzado-v1 (LAB-48): 53 % de acierto en 841 apuestas, -0.9 pb sobre «siempre sube»; claude (en vivo): 48 % de acierto en 122 apuestas, -4.8 pb sobre «siempre sube»; autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): 53 % de acierto en 1135 apuestas, +0.8 pb sobre «siempre sube»; contrario de autoaprendiz-v1 (post-hoc, solo vivo): 47 % de acierto en 1135 apuestas, -9.1 pb sobre «siempre sube»; chartista-v1 (LAB-54 a 57, velas :15/:45): 50 % de acierto en 934 apuestas, -1.6 pb sobre «siempre sube»; explorador-v1 (LAB-54 a 57, velas :15/:45): 53 % de acierto en 943 apuestas, +6.0 pb sobre «siempre sube»; explorador-v2 (LAB-54 a 57, velas :15/:45): 54 % de acierto en 1007 apuestas, +4.3 pb sobre «siempre sube».
