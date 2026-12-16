# LAB-56 · Análisis técnico de gráficos: figuras, líneas, Fibonacci, Gann e indicadores (protocolo)

Autor: Claude. Fecha: 2026-12-16. Pedido de Rivera (16-dic): «métele todo a los gráficos, el análisis de los gráficos, el teorema de los cuadrados, haciendo líneas… para ver a dónde va». Pre-registro: este archivo, `probable/graficos.py` y `herramientas/lab56.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab56`).

## Qué se mide

Lo que un chartista traza a mano, convertido en 24 números por decisión, sin mirar el futuro. Un pivote solo cuenta 2 velas después de formarse. Las definiciones exactas están en `probable/graficos.py`. Se miran 3 sesiones de velas de 15 min.

- **Soportes y resistencias:** el pivote más cercano arriba y abajo, y cuántas veces se tocó ese nivel.
- **Líneas de tendencia:** la línea de los dos últimos mínimos (si suben) y la de los dos últimos máximos (si bajan), proyectadas hasta ahora. Además, la inclinación y la rectitud (R²) de la última sesión.
- **Figuras:** ruptura del rango de 3 sesiones, triángulo (máximos que bajan y mínimos que suben), compresión del rango, doble techo o doble suelo confirmado, hombro-cabeza-hombro (e invertido) confirmado y bandera tras un impulso.
- **Fibonacci:** retroceso del último tramo y zona dorada (50–61,8 %).
- **Gann, cuadrado de 9** (el «teorema de los cuadrados»): niveles (√cierre previo ± n·0,125)², uno cada 45°. Se mide la distancia al nivel más cercano y si la vela lo cruzó.
- **Indicadores:** RSI 14, histograma MACD (12, 26, 9), Bollinger (20, 2σ), media de 50 velas y pivote clásico del día anterior (P, R1, S1).
- **Elliott no entra:** no tiene una definición mecánica única.

## Parte A: cada figura vota la dirección que dice el manual

Fijadas antes de ver datos (`graficos.REGLAS`). Las de continuación siguen la dirección: ruptura, bandera, triángulo con ruptura y cruce de Gann. Las de giro la invierten: doble techo o suelo, HCH, zona dorada, rebote en soporte, rechazo en resistencia, RSI > 70 o < 30, Bollinger fuera de banda y toque de línea de tendencia. También se prueba `chartista-v1`, que vota la primera figura presente según ese orden.

- **Prueba:** 2022–2024. 2016–2021 se muestra solo como descripción. Una regla pasa si, cuando vota, el rendimiento supera a comprar siempre en las mismas ventanas **y** es neto de costos > 0, con p < 0,05 (bootstrap por días, semilla 56, unilateral, el mayor de los dos p). Se aplica Holm sobre las 13 pruebas.

## Parte B: el autoaprendiz con los rasgos de gráficos

- `autoaprendiz-v3` = la manera de aprender de v2 (LAB-55) con los 29 rasgos de LAB-54 más los 24 de gráficos. Se compara con v2 sin gráficos.
- **Hipótesis:** la pérdida logarítmica de v3 es menor que la de v2 en 2022–2024 (bootstrap por días, p < 0,05). Además se describen el AUC de cada rasgo solo y los pesos aprendidos.

## Adopción

- `chartista-v1` **entra a la liga en vivo desde el 17-dic pase lo que pase**, porque Rivera pidió que el modelo participe y aprenda. `autoaprendiz-v3` entra solo si cumple el requisito mínimo de LAB-55: un Brier en 2022–2024 no peor que el de la tasa base. v2 no lo cumplió (0,25005 frente a 0,24959) y quedó fuera del vivo. Si entra, v3 arranca con los pesos aprendidos hasta 2024 (`calibraciones/lab56_autoaprendiz.json`). El informe `coordinacion/Autoaprendiz.md` muestra qué figura ve el chartista y cómo le va a cada figura.
- Nada de esto toca la cuenta paper. Para llegar a un libro paper se necesita el criterio de la liga (≥ 40 sesiones, neto > 0 y por encima de la deriva con p < 0,05) y una revisión pre-registrada.

## Adenda C7

Objeción: «LAB-34 ya buscó 9.254 reglas intradía y nada sirvió, y LAB-8/11 tampoco encontraron nada en los gráficos». Respuesta: se acepta. Se espera que la mayoría no pase. Lo distinto aquí es que las figuras están definidas como en el manual, no buscadas en los datos, y hay pocas pruebas (13) con Holm. Un fallo responde con datos a la pregunta de Rivera: «¿las figuras clásicas anticipan las próximas 2 horas?».

Objeción: «Las capturas de pantalla con líneas no se usan». Respuesta: una imagen del gráfico contiene los mismos precios. Aquí se calculan las mismas líneas de forma exacta y barata. Un lector de imágenes (red en la GPU) queda como paso siguiente, solo si los números muestran algo que valga la pena.
