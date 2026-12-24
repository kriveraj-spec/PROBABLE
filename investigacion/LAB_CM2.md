# LAB-CM2 · revisar todas las temporalidades antes de comprar o vender (protocolo)

Autor: Claude. Fecha: 2026-12-23. Rivera (23-dic, 2:25 p. m.): «que siempre chequee las temporalidades y los más altos y bajos… un análisis a todas las temporalidades antes de comprar o vender y hacer el trade». El caso que lo motivó: Claude apostó a que SPY y XLK bajaban justo en el mínimo del día. Escrito y subido antes de correrlo y antes de abrir los resultados de LAB-CM1.

## La revisión (`probable/temporalidades.py`)

- **7 temporalidades:** mes, semana, día, 4 h, 1 h, 15 min y 5 min. La tendencia sale solo de velas cerradas: sube si el cierre está sobre su media de 10 y la media sube; baja al revés; si no, lateral.
- **Máximos y mínimos recientes** en cada una (12 meses, 20 semanas, 20 días, 10 velas de 4 h, 7 de 1 h, 26 de 15 min, 24 de 5 min) y los de hoy, incluido lo que va de la vela en curso.
- **Aprueba** una entrada si:
  1. al menos 4 de 7 tendencias van a favor; y
  2. no persigue el precio: pegado (a menos de 10 % del recorrido) al máximo si compra, o al mínimo si vende, en 3 o más de las 8 miradas, salvo que la última vela haya roto ese extremo de hoy.
- Números redondos fijados sin mirar datos. No se prueban variantes.

**Todas** las cuentas hacen la revisión y la escriben en su razón antes de entrar. Siete gemelas («-7t») además la obedecen: si no aprueba, no entran (y `giro-7t` sale en vez de voltear). Las salidas nunca se frenan.

## Prueba con 2022–2024

- **H1:** entre las operaciones de los 6 estilos sin filtro, las aprobadas dejan más pb netos por operación que las rechazadas.
- **H2:** las aprobadas ganan dinero (> 0 pb netos por operación).
- Bootstrap por bloques de 5 sesiones, unilateral, semilla 231226, Holm sobre 2 al 5 %. Lo demás (por estilo, por número de temporalidades, dólares de las gemelas) es descriptivo.

## En vivo

Se compara cada cuenta con su gemela en `coordinacion/Cuentas.md`. La memoria del cerebro guarda cómo le va a lo aprobado y a lo rechazado. No cambia nada de lo que ya opera.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierto para una diferencia pequeña. Rivera pide la revisión como hábito de decisión; la prueba dice cuánto aporta y con qué incertidumbre, y no autoriza dinero ni órdenes.

Objeción: «las lecciones L48 a L73 ya dicen que el gráfico no da dirección». Respuesta: por eso H1 pregunta algo más modesto: si evita entradas peores que el promedio.

```propuesta
{"id": "LAB-CM2", "mecanismo": "La tendencia de plazos largos persiste y vender en un mínimo sin romperlo compra un rebote: coincidir con los plazos largos y no perseguir extremos evitaría las peores entradas", "referencia": "Moskowitz, Ooi y Pedersen 2012 (Time series momentum, J. Financial Economics); Elder 1993 (triple pantalla) como práctica", "informacion": "tendencia y extremos de 7 temporalidades (mes a 5 minutos) de 14 activos", "frecuencia": "intradía", "variantes": 1, "n_esperado": 750, "sigma": 0.002, "efecto_esperado": 0.0002}
```
