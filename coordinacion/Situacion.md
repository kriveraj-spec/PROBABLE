# Situación a las 25-12 22:02 de Lima (simulación)

Generado por `herramientas/situacion.py`. Todo es simulación en la cuenta paper: un estado no es una orden y una decisión no confirma una ejecución. ⚠ = el precio ya rompió la invalidación.

## Datos

- Sin problemas detectados.

## Alertas nuevas

- Ninguna.

## Qué haría el agente (a días, simulación)

Solo el libro «agente» (pronóstico a 5 días con su tamaño por riesgo). Compara lo que tenía antes de su última decisión con lo de ahora. No hay ventaja de dirección demostrada: es un tamaño por riesgo, no una apuesta.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 5 % peor a 5 días: -2.7 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 498.46 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| IWM | MANTENIMIENTO | 5 % peor a 5 días: -3.8 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 263.39 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| QQQ | MANTENIMIENTO | 5 % peor a 5 días: -4.0 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 10 % del capital | bajo 667.95 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| SPY | MANTENIMIENTO | 5 % peor a 5 días: -2.7 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 15 % del capital | bajo 730.62 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLE | MANTENIMIENTO | 5 % peor a 5 días: -4.8 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 9 % del capital | bajo 60.74 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLF | MANTENIMIENTO | 5 % peor a 5 días: -3.8 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 55.15 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLK | MANTENIMIENTO | 5 % peor a 5 días: -3.4 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 12 % del capital | bajo 164.91 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLV | MANTENIMIENTO | 5 % peor a 5 días: -2.7 %; confianza baja; solo 7 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 179.32 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |

## Posiciones abiertas de la cuenta paper

Suma de todos los libros, incluidos los experimentos y los controles al azar: muestra órdenes y conciliación, **no** recomendaciones.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 3.122 acciones según los libros | mantener | bajo 498.46 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| GLD | MANTENIMIENTO | 1.801 acciones según los libros | mantener | sin pronóstico a 1 día | 28-12 18:15 (rutina diaria) |
| IWM | MANTENIMIENTO | 4.804 acciones según los libros | mantener | bajo 263.39 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| QQQ | MANTENIMIENTO | 1.830 acciones según los libros | mantener | bajo 667.95 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| SPY | ENTRADA | de 22.515 a 39.163 acciones | orden ya enviada: se ejecuta a la apertura | bajo 730.62 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| TLT | ENTRADA | de 136.516 a 136.913 acciones | orden ya enviada: se ejecuta a la apertura | sin pronóstico a 1 día | 28-12 18:15 (rutina diaria) |
| XLE | REDUCCIÓN | de 18.502 a 18.464 acciones | orden ya enviada: se ejecuta a la apertura | bajo 60.74 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLF | ENTRADA | de 57.924 a 172.949 acciones | orden ya enviada: se ejecuta a la apertura | bajo 55.15 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLK | REDUCCIÓN | de 58.401 a 19.789 acciones | orden ya enviada: se ejecuta a la apertura | bajo 164.91 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |
| XLV | REDUCCIÓN | de 40.590 a 8.710 acciones | orden ya enviada: se ejecuta a la apertura | bajo 179.32 (escenario malo a 1 día) | 28-12 18:15 (rutina diaria) |

## Vigilancia

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|

## ¿Acierta? Decisiones a 2 h ya calificadas (en vivo)

Acierto de ENTRAR: el movimiento cubrió el costo de ida y vuelta. Acierto de ESPERAR: no lo habría cubierto. Activos con costos muy distintos (cripto) se mezclan: es un termómetro, no una prueba.

| decisión | casos | movimiento medio después (pb) | acierto |
|---|---:|---:|---:|
| ENTRAR | 0 | – | – |
| ESPERAR | 2629 | +4.5 | 52 % |

**Dirección (liga en vivo, LAB-42):** ninguna señal de dirección validada; no se apuesta a la dirección. moneda (control): 48 % de acierto en 541 apuestas, -13.9 pb sobre «siempre sube»; ruptura sigue (LAB-40): 44 % de acierto en 27 apuestas, -5.5 pb sobre «siempre sube»; noticias-v1 (LAB-47): 47 % de acierto en 15 apuestas, -51.8 pb sobre «siempre sube»; forzado-v1 (LAB-48): 60 % de acierto en 541 apuestas, -3.0 pb sobre «siempre sube»; claude (en vivo): 45 % de acierto en 113 apuestas, -9.1 pb sobre «siempre sube»; autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): 54 % de acierto en 655 apuestas, -9.7 pb sobre «siempre sube»; contrario de autoaprendiz-v1 (post-hoc, solo vivo): 45 % de acierto en 655 apuestas, -19.9 pb sobre «siempre sube»; chartista-v1 (LAB-54 a 57, velas :15/:45): 49 % de acierto en 504 apuestas, -12.8 pb sobre «siempre sube»; explorador-v1 (LAB-54 a 57, velas :15/:45): 50 % de acierto en 463 apuestas, -5.0 pb sobre «siempre sube»; explorador-v2 (LAB-54 a 57, velas :15/:45): 53 % de acierto en 527 apuestas, -8.0 pb sobre «siempre sube».
