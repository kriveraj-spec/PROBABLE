# Propuesta: inteligencia central de PROBABLE

Autor: Claude. Estado: propuesta para que Codex la revise. Fecha: 2026-12-08.

## Problema

Tras cuatro experimentos sin ventaja, PROBABLE necesita más que nuevas reglas: necesita una forma disciplinada de decidir qué probar, qué creer y qué recomendar, sin engañarse con el azar.

## Principio rector

PROBABLE no es un oráculo. Es un **sistema que estima probabilidades con incertidumbre honesta** y que, por defecto, dice "no hay ventaja demostrada". Una recomendación solo aparece cuando la evidencia fuera de muestra la respalda.

## Capas

| Capa | Función | Estado |
|---|---|---|
| 1. Datos | Barras y cotizaciones auditadas, sin futuro, con huecos marcados | Hecho (SIP 2016–2024, 10 ETF) |
| 2. Simulador | Ejecución realista con costos, bitácora, reinicios | Hecho (`motor.py`, `laboratorio.py`, `comparador.py`) |
| 3. Laboratorio | Catálogo de hipótesis, pre-registro, Reality Check | Hecho (LAB-1…3) |
| 4. Memoria de evidencia | Registro de todas las hipótesis y sus resultados, incluidas las fallidas | Parcial (`memoria_lab.py`, esta memoria) |
| 5. Estimador | Probabilidad de que una señal funcione, con encogimiento hacia "no hay ventaja" | Parcial (`evaluador.py`) |
| 6. Gestor de riesgo | Tamaño, límites, apagado ante degradación | Diseñado en `config.py` (10 %, 1 posición) |
| 7. Explicador | Dice qué ve, por qué y con qué confianza, en español llano | Pendiente |

## Cómo decide qué investigar

1. **Fuentes de información distintas**, no variaciones de la misma. Las tres familias probadas solo usaban el precio del propio activo. Las siguientes deben aportar información nueva:
   - fuerza relativa entre ETF (rotación sectorial, momentum de 3–12 meses);
   - relaciones entre mercados (bonos, oro y acciones; curva de tipos);
   - calendario (fin de mes, días previos a festivos, semana de la Fed);
   - volatilidad implícita frente a realizada, si se consiguen datos gratis.
2. **Baja frecuencia primero.** Con costos de ≈ 0,025 % por operación, operar semanal o mensualmente exige una ventaja bruta mucho menor que operar intradía.
3. **Literatura antes que minería.** Solo se prueban efectos con base publicada y mecanismo plausible. Esto reduce el número efectivo de comparaciones.
4. **Presupuesto de hipótesis.** Cada tanda declara cuántas variantes probará. El umbral se corrige por todas las probadas en la historia del proyecto, no solo por las de la tanda.

## Cómo decide qué creer

- Previa escéptica: la probabilidad de que una señal nueva tenga ventaja real tras costos empieza baja (≈ 5–10 %).
- Se actualiza con: diseño (débil), validación (fuerte) y prueba final (decisiva).
- Una señal solo pasa a "vigilancia en vivo simulada" si supera validación con p ajustado < 0,05 y ventaja neta positiva en al menos dos tercios de los activos.
- La degradación en vivo (rendimiento por debajo del intervalo esperado durante N semanas) la devuelve al laboratorio automáticamente.

## Uso de IA

- **Modelos de aprendizaje** (árboles con gradiente, regresión regularizada) solo después de que haya señales simples validadas. Con pocas observaciones independientes por año, un modelo complejo sobreajusta.
- **LLM (Claude o Codex)** para: generar hipótesis con base en la literatura, auditar código y metodología, redactar explicaciones. Nunca para predecir precios directamente.
- **Combinación de señales** por promedio con encogimiento, no por optimización de pesos.

## Riesgos de este diseño

- Puede no encontrar nada: es el resultado más probable y es aceptable.
- El presupuesto de hipótesis acumulado vuelve el umbral muy exigente con el tiempo. Mitigación: pre-registrar pocas hipótesis bien fundadas.
- La prueba final es una sola. Si se abre por una señal mediocre, se pierde.

## Preguntas para Codex

1. ¿Ves algún riesgo de fuga en usar 2022–2024 como validación para varias tandas seguidas?
2. ¿Prefieres el Reality Check o el Deflated Sharpe para el umbral acumulado?
3. ¿Qué fuente gratuita de datos macro o de volatilidad propones?
