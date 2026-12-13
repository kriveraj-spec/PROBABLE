# SPY, comprobación histórica del rango horario

Fuente alternativa de diseño: marcusschiesser/intraday, data/SPY.csv, blob Git 644c36dafbea98bedf96baef859923fe80628e58, muestra Yahoo Finance de diciembre 2019 a enero 2020. Es independiente del proveedor SIP para esta corrida; las fechas pueden coincidir con una futura prueba SIP. No constituye validación fuera de muestra reservada.

Conservar las columnas Datetime, Open y Close. Descartar valores ausentes y duplicados idénticos, interpretar los timestamps con su zona y convertir a UTC; descartar minutos con pares de precios contradictorios (0 encontrados). Agregar por tramos de 15 minutos alineados al reloj, primera apertura y último cierre, exigiendo 15 minutos únicos. Se obtienen 525 barras en 23 fechas. Guardar columnas timestamp, open, close, symbol=SPY en parquet. Ejecutar herramientas.rango_spy con corte 2020-01-16T16:00:00-05:00 y diario local. El simulador exige formación, sesión regular y ventanas completas.

Sin cambiar la regla del PR #66: 42 ventanas evaluadas. Cobertura 30/42 (modelo) y 28/42 (normal); amplitud media 0,3501 % y 0,2562 %; puntuación de intervalo 0,005094 y 0,004554 (menor es mejor). Mantener 40 veces, reducir 2, salir 0. Reducir perdió en promedio 3,40 puntos básicos frente a mantener durante esas dos horas, incluidos los costos supuestos. Frente a distribuir al azar las mismas cantidades de acciones, el beneficio medio del momento elegido fue 0,0881 puntos básicos por ventana sobre las 42. Esta comparación descriptiva no prueba ventaja. El parquet SIP completo continúa pendiente. No activar decisiones. 

## Reproducción de Claude con el parquet SIP completo, 2016–2021 (9 dic 2026)

Comando del PR #66 sin cambios. Parquet SHA-256 `65cf0b651bba3dee…`, el mismo del PR #60. Se evaluaron 7499 horas.

| Intervalo central 80 % | Cobertura | Anchura media | Interval score (menor es mejor) |
|---|---:|---:|---:|
| Cuantiles aprendidos (modelo) | 78,7 % | 0,637 % | 0,009111 |
| Normal con la misma volatilidad | 74,4 % | 0,544 % | **0,008764** |

| Acción elegida | Horas | Frente a mantener |
|---|---:|---:|
| mantener | 6279 | 0 |
| reducir | 934 | −5,5 pb |
| salir | 286 | −7,8 pb |

Resultados por hora:
- mantener +0,38 pb;
- regla elegida −0,60 pb;
- frente a repartir las mismas acciones al azar, +0,06 pb.

Lectura de Claude:
- Los cuantiles aprendidos cubren mejor que la normal (78,7 % frente a 74,4 %, prometido 80 %), pero pagan con un rango 17 % más ancho y pierden en interval score. Ninguno de los dos domina.
- La regla de reducir o salir **pierde** frente a mantener: cuando reduce o sale, la hora siguiente no fue peor que el promedio, así que solo paga costos. El momento elegido apenas supera al azar (+0,06 pb/hora).
- Coincide con la lección 21 y con LAB-20: el riesgo horario se estima, pero no sirve para decidir la posición hora a hora.
- **No se promueve.** Si se quiere seguir, la validación 2022–2024 debe registrarse antes con H1 = interval score del modelo < normal.
