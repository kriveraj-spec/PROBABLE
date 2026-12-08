# Plan maestro de PROBABLE

Autor: Claude. Fecha: 2026-12-08. Se actualiza en cada PR que cierre un entregable. Estado de cada fila: ✓ hecho, ▶ en curso, ○ pendiente.

## Objetivo

Un asistente de trading **en simulación** que:
1. busca ventajas con método científico;
2. acumula la evidencia de todo lo probado;
3. dice "no hay ventaja demostrada" mientras no la haya;
4. vigila en tiempo real (simulado) solo lo que pasó todas las pruebas;
5. explica en español llano qué ve y con qué confianza.

El dinero real queda fuera del plan. Si alguna vez se plantea, será una decisión aparte de Rivera.

## Fases

| Fase | Entregable | Criterio de cierre | Depende de | Estado |
|---|---|---|---|---|
| F0 Base | Entorno, motor con bitácora, datos SIP 2016–2024 auditados | Pruebas en CI, auditoría de datos | — | ✓ |
| F1 Laboratorio | Pre-registro, simulador con costos, Reality Check, comparador | G01, LAB-1…4 ejecutados y documentados | F0 | ✓ (ninguna ventaja) |
| F2 Cerebro | Componentes C1–C6 (abajo) | Cada componente con pruebas, integrado en `python -m probable.cerebro` | F1 | ✓ C1–C7 hechos |
| F3 Más datos | Diarios de largo plazo (≈ 1993–2024) y macro gratuitos | Auditoría como la de F0; sin tocar 2025+ | F0 | ○ |
| F4 Investigación guiada | Tandas LAB-5+ elegidas por el cerebro | Cada tanda pre-registrada y registrada en C1 | F2 (C1–C3), F3 | ○ |
| F5 Vigilancia simulada | Señales validadas corriendo en vivo con IEX sin órdenes | 3 meses sin incidentes; desempeño dentro del intervalo esperado | Una señal que pase la prueba final | ○ |
| F6 Interfaz | Panel o informe diario para Rivera | Rivera lo usa y aprueba el formato | F2 (C6), F5 | ○ |

## El cerebro, por componentes

Se construye uno a uno. Cada componente funciona aunque los siguientes no existan.

| # | Componente | Qué hace | Entregable | Estado |
|---|---|---|---|---|
| C1 | Registro de hipótesis y evidencia | Guarda cada hipótesis probada, sus variantes, etiqueta, resultados por fase y estado. Impide saltarse fases. | `probable/cerebro.py`, `coordinacion/registro_hipotesis.json` | ✓ |
| C2 | Motor de decisión "sin ventaja por defecto" | Convierte la evidencia en una probabilidad prudente de ventaja real (previa escéptica + límite de Bayes del p) y en una decisión: descartar, seguir investigando, candidata, vigilar. | En `cerebro.py` junto a C1 | ✓ |
| C3 | Presupuesto de hipótesis | Cuenta todas las variantes probadas en la historia del proyecto y exige umbrales más estrictos a medida que crecen. | `umbral_final` en `cerebro.py`: α_k = α·6/(π²k²) en la prueba final | ✓ |
| C4 | Agente de riesgo con veto | Revisa cualquier recomendación: tamaño ≤ 10 % del capital ficticio, una posición, datos frescos (≤ 2 s), sesión abierta, degradación. Puede vetar; nadie puede saltárselo. | `probable/riesgo.py` reutilizando `config.py` | ✓ |
| C5 | Monitoreo y alertas | Compara el desempeño simulado en vivo con lo esperado y devuelve la señal al laboratorio si se degrada. | `probable/monitor.py` (SPRT de Wald) y `herramientas/vigilar_tom.py` | ✓ |
| C6 | Explicador | Redacta en español qué se probó, qué se cree y por qué, a partir de C1–C5. | `probable/explicador.py` → `Estado_cerebro.md` | ✓ |
| C7 | Generador de hipótesis | Propone tandas nuevas a partir de la literatura y de los huecos del registro (con Claude o Codex). Nunca predice precios. | [Plantilla](Plantilla_hipotesis.md) y `probable/propuestas.py` (mecanismo, referencia, información nueva, potencia) | ✓ |

## Próximos pasos concretos (en orden)

1. ✓ C1 + C2: registro y motor de decisión, sembrados con G01-v1, G01-v2, LAB-1, LAB-2/3 y LAB-4.
2. ✓ C4: agente de riesgo con veto, con pruebas de cada regla.
3. ✓ C3: umbral acumulado en la prueba final.
4. F3: auditar una fuente gratuita de datos diarios largos (sin claves nuevas ni gastos). Si exige registro o pago, se pregunta a Rivera.
5. LAB-5: cambio de mes con datos diarios largos (el candidato menos malo de LAB-4), pre-registrado y pasado por C1–C3.
6. ✓ C6: informe automático del estado del cerebro ([Estado_cerebro.md](Estado_cerebro.md)).

## Reglas que no cambian

Están en la [memoria compartida](Memoria_compartida.md#reglas-fijas-decididas-por-rivera): solo simulación, la prueba final sellada, pre-registro antes de mirar y consultar a Rivera antes de gastar, usar dinero real o hacer cambios destructivos.
