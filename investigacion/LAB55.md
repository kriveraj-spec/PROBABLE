# LAB-55 · Autoaprendiz v2: aprender despacio y por lotes (protocolo)

Autor: Claude. Fecha: 2026-12-16. Sigue a LAB-54, que **no pasó** (`investigacion/LAB54_resultados.md`): AUC 0,484, Brier 0,294 frente a 0,255 de la tasa base, y peor que una moneda en los tres años de prueba. Pre-registro: este archivo, el cambio en `probable/autoaprendiz.py` (configuración `autoaprendiz-v2`) y `herramientas/lab55.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab55`).

## Diagnóstico de v1 (por qué falló)

- **Perseguía el ruido.** Con paso 0,01, cada ventana vencida movía bastante los pesos. Los 16 activos vencen a la vez y casi siempre en el mismo sentido (todos siguen al mercado), así que cada media hora daba 16 empujones iguales hacia «lo que acaba de pasar». A 2 horas, el mercado no sigue lo que acaba de pasar (LAB-40), y por eso v1 quedó por debajo de 0,5.
- **Exceso de confianza.** El 65 % de sus decisiones salieron con P ≥ 60 %, y acertó el 48,9 %.

## Diseño fijo (cambia solo la manera de aprender; rasgos, datos y evaluación iguales a LAB-54)

- **Un paso por hora de vencimiento:** el gradiente promedio de las ventanas que vencen a la misma hora, en vez de uno por activo.
- **Paso 0,002** (5 veces menor), **L2 1e-3** (10 veces más) y **tasa base con paso 0,0002** (se mueve 10 veces más despacio que los pesos).
- Valores fijados por el razonamiento de arriba, sin buscarlos en los datos.
- **Hipótesis:** H1, H2 y H3 de LAB-54, con la misma prueba y Holm sobre las tres.
- **Requisito mínimo de sensatez** (no es hipótesis de ventaja): Brier ≤ el de la tasa base en 2022–2024. Si no se cumple, v2 no entra al vivo.

## Adopción

- Si cumple el requisito mínimo, `autoaprendiz-v2` entra a la liga junto a v1 desde el 17-dic, con los pesos aprendidos hasta 2024 (`calibraciones/lab55_autoaprendiz.json`), en las mismas corridas y con las mismas reglas.
- v1 sigue en vivo tal como se pre-registró.
- **Su espejo «contrario de v1»** se mide en la liga solo como evidencia prospectiva. Es una idea post-hoc, salida de ver LAB-54, así que no puede adoptarse con datos del pasado.
- Nada de esto toca la cuenta paper.

## Adenda C7

Objeción: «2022–2024 ya se vio con v1; v2 está contaminada». Respuesta: se acepta en parte. Los rasgos y la prueba son los mismos. Se cambió solo la forma de aprender, por una razón mecánica (empujones repetidos), sin probar valores alternativos. Aun así, un PASA de v2 solo se tomaría como indicio: la prueba que cuenta es la liga en vivo, con al menos 40 sesiones.
