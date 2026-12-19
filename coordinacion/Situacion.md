# Situación a las 18-12 21:15 de Lima (simulación)

Generado por `herramientas/situacion.py`. Todo es simulación en la cuenta paper: un estado no es una orden y una decisión no confirma una ejecución. ⚠ = el precio ya rompió la invalidación.

## Datos

- Sin problemas detectados.

## Alertas nuevas

- Ninguna.

## Qué haría el agente (a días, simulación)

Solo el libro «agente» (pronóstico a 5 días con su tamaño por riesgo). Compara lo que tenía antes de su última decisión con lo de ahora. No hay ventaja de dirección demostrada: es un tamaño por riesgo, no una apuesta.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 5 % peor a 5 días: -3.7 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 482.12 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| IWM | MANTENIMIENTO | 5 % peor a 5 días: -5.2 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 258.56 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| QQQ | MANTENIMIENTO | 5 % peor a 5 días: -5.5 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 10 % del capital | bajo 650.01 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| SPY | MANTENIMIENTO | 5 % peor a 5 días: -3.8 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 15 % del capital | bajo 706.30 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLE | MANTENIMIENTO | 5 % peor a 5 días: -6.5 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 9 % del capital | bajo 56.95 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLF | MANTENIMIENTO | 5 % peor a 5 días: -5.3 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 11 % del capital | bajo 52.99 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLK | MANTENIMIENTO | 5 % peor a 5 días: -4.7 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 12 % del capital | bajo 161.88 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLV | MANTENIMIENTO | 5 % peor a 5 días: -3.6 %; confianza baja; solo 2 pronósticos calificados en vivo (hacen falta 20) | mantener 16 % del capital | bajo 174.89 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |

## Posiciones abiertas de la cuenta paper

Suma de todos los libros, incluidos los experimentos y los controles al azar: muestra órdenes y conciliación, **no** recomendaciones.

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|
| DIA | MANTENIMIENTO | 3.140 acciones según los libros | mantener | bajo 482.12 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| GLD | ENTRADA | de 18.391 a 19.627 acciones | orden ya enviada: se ejecuta a la apertura | sin pronóstico a 1 día | 21-12 16:30 (rutina diaria) |
| IWM | ENTRADA | de 12.053 a 12.064 acciones | orden ya enviada: se ejecuta a la apertura | bajo 258.56 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| QQQ | REDUCCIÓN | de 1.827 a 1.816 acciones | orden ya enviada: se ejecuta a la apertura | bajo 650.01 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| SPY | REDUCCIÓN | de 19.516 a 15.325 acciones | orden ya enviada: se ejecuta a la apertura | bajo 706.30 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| TLT | ENTRADA | de 35.807 a 108.404 acciones | orden ya enviada: se ejecuta a la apertura | sin pronóstico a 1 día | 21-12 16:30 (rutina diaria) |
| XLE | ENTRADA | de 19.113 a 123.602 acciones | orden ya enviada: se ejecuta a la apertura | bajo 56.95 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLF | REDUCCIÓN | de 162.809 a 58.420 acciones | orden ya enviada: se ejecuta a la apertura | bajo 52.99 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLK | REDUCCIÓN | de 45.670 a 7.982 acciones | orden ya enviada: se ejecuta a la apertura | bajo 161.88 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |
| XLV | ENTRADA | de 19.306 a 19.701 acciones | orden ya enviada: se ejecuta a la apertura | bajo 174.89 (escenario malo a 1 día) | 21-12 16:30 (rutina diaria) |

## Vigilancia

| activo | estado | motivo | acción | invalidación | próxima revisión (Lima) |
|---|---|---|---|---|---|

## ¿Acierta? Decisiones a 2 h ya calificadas (en vivo)

Acierto de ENTRAR: el movimiento cubrió el costo de ida y vuelta. Acierto de ESPERAR: no lo habría cubierto. Activos con costos muy distintos (cripto) se mezclan: es un termómetro, no una prueba.

| decisión | casos | movimiento medio después (pb) | acierto |
|---|---:|---:|---:|
| ENTRAR | 0 | – | – |
| ESPERAR | 1623 | +3.1 | 54 % |

**Dirección (liga en vivo, LAB-42):** ninguna señal de dirección validada; no se apuesta a la dirección. moneda (control): 46 % de acierto en 280 apuestas, -17.8 pb sobre «siempre sube»; ruptura sigue (LAB-40): 32 % de acierto en 22 apuestas, -6.7 pb sobre «siempre sube»; noticias-v1 (LAB-47): 0 % de acierto en 5 apuestas, -248.1 pb sobre «siempre sube»; forzado-v1 (LAB-48): 59 % de acierto en 280 apuestas, -7.6 pb sobre «siempre sube»; claude (en vivo): 45 % de acierto en 104 apuestas, -7.8 pb sobre «siempre sube»; autoaprendiz-v1 (LAB-54 a 57, velas :15/:45): 57 % de acierto en 256 apuestas, -19.3 pb sobre «siempre sube»; contrario de autoaprendiz-v1 (post-hoc, solo vivo): 42 % de acierto en 256 apuestas, -35.9 pb sobre «siempre sube»; chartista-v1 (LAB-54 a 57, velas :15/:45): 46 % de acierto en 171 apuestas, -30.5 pb sobre «siempre sube»; explorador-v1 (LAB-54 a 57, velas :15/:45): 52 % de acierto en 64 apuestas, -7.1 pb sobre «siempre sube»; explorador-v2 (LAB-54 a 57, velas :15/:45): 58 % de acierto en 128 apuestas, -15.8 pb sobre «siempre sube».
