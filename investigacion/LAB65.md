# LAB-65 · el cerebro en días–semanas y con muchos activos a la vez (protocolo)

Autor: Claude. Fecha: 2026-12-17. Mejoras 4 y 5 aprobadas por Rivera («haz todo, fusionándolo con lo que tenemos»): plazos de días a semanas y muchos activos. Se hace dentro del mismo gimnasio a ciegas (LAB-64b), que ya es la forma en que el cerebro aprende. Pre-registro: este archivo, `probable/dias.py`, `probable/gimnasio.py` (motor con plazos y formas de mirar por datos) y `herramientas/lab65.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab65`).

## Qué cambia frente a LAB-64b

- **78 activos** líquidos (31 ETF de índices, sectores, bonos, materias primas y otros países; 47 empresas grandes de todos los sectores), con barras diarias SIP de Alpaca 2016–2024 (2025+ sellado).
- **Plazos:** entra en la apertura del día siguiente y sale al cierre de 1 día, 1 semana, 2 semanas o 1 mes. El resultado se aprende cuando se conocería.
- **17 rasgos diarios** al cierre de cada día: impulso (20, 60 días, 12–1 meses, distancia al máximo de 52 semanas, media 50, fuerza frente a SPY), reversión (1 y 5 días, hueco de apertura, posición del cierre en la vela), **puestos entre los 78 activos** (quién sube más que los demás a 1, 20 y 60 días), volumen frente a lo normal, régimen de volatilidad, amplitud del mercado y SPY a 5 días.
- **Formas de mirar:** todo, impulso, reversión, volumen y riesgo, mercado, y «robustos» tras 300 vidas. 20 activos al azar por mundo.

Igual que LAB-64b: mundos de 25 bloques de 20 sesiones de 2016–2021; nota de cada vida = pb por oportunidad **sobre «siempre sube»** en el mismo plazo; Thompson sobre 180 (+36) formas de aprender; hasta 5.000 vidas o 25 minutos por corrida; estado propio (`calibraciones/lab65_gimnasio.json`) que cada corrida continúa. 2022–2024 solo verifica, en orden de reloj.

## Prueba (2022–2024, orden de reloj, 78 activos)

- **H1:** cuando entra, neto tras costos > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días, semilla 64, unilateral, el mayor p < 0,05, ≥ 40 días con apuestas.
- **H2:** la elegida rinde más por oportunidad que la forma por defecto (todo, 0,99995, 2.000, umbral 0), p < 0,05.
- **H3:** la elegida gana a esperar siempre, p < 0,05.
- **Descriptivo:** curva de aprendizaje, formas de aprender, qué mirar y rasgos robustos.

## Adopción

Si H1 y H3 pasan: entra en `coordinacion/Cerebro.md` como pieza de días–semanas (competidor que no opera) y después libro paper con control. Si no: a la memoria de errores y a las lecciones; el gimnasio puede seguir corriendo.

## Adenda C7

Objeción: «Elegir hoy 78 empresas que siguen siendo grandes es sesgo de supervivencia». Respuesta: sí, favorece comprar. Por eso la nota y H1 se miden **sobre «siempre sube»** en el mismo activo y plazo: el sesgo sube la deriva, no la ventaja de dirección. Los puestos entre activos también lo heredan; se anota como límite.

Objeción: «Impulso y reversión a días–semanas ya se probaron (LAB-4, LAB-14, LAB-15, L-tendencia)». Respuesta: en índices y uno a uno. Aquí es entre 78 activos a la vez y con el cerebro eligiendo plazo y cuándo esperar; si falla, cierra también esa puerta con muchos activos.

Objeción: «Séptima prueba sobre 2022–2024». Respuesta: sí; cualquier pase lleva solo a evidencia prospectiva.
