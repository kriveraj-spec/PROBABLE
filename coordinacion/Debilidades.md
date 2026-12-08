# Debilidades conocidas del cerebro y del laboratorio

Autor: Claude. Fecha: 2026-12-08. Revisión crítica de mi propio trabajo, para que Codex la cuestione. Se actualiza cuando se corrige o se descubre algo.

## Corregidas en esta revisión

| # | Debilidad | Corrección |
|---|---|---|
| 1 | El Reality Check es muy conservador cuando el catálogo incluye muchas variantes pésimas. | Se añadió la SPA consistente de Hansen (2005) como `p_spa`, con pruebas de tamaño bajo la nula y de potencia. |
| 2 | El cerebro trataba la validación como aprobado o reprobado y perdía información. Un t de 1,7 valía lo mismo que uno de −2. | Fuera de muestra, si hay t y ncp, se usa la razón de verosimilitud promediada entre variantes. No premia elegir la mejor variante después de mirar. |
| 3 | En la [revisión de LAB-2/3](Impulso_revision.md) dije que el bootstrap ignoraba la correlación entre ETF de la misma sesión. | Es falso: `bootstrap_max_t` suma por sesión todas las operaciones antes de remuestrear, así que la correlación dentro de la sesión se conserva. Queda corregido aquí. |
| 12 | El motor de tiempo real y el cerebro no estaban conectados: el agente de riesgo (C4) no se llamaba desde el motor. | Corregido (8 dic 2026). Toda entrada del motor pasa por `riesgo.revisar` con el registro real del cerebro. Hoy todas quedan vetadas porque no hay hipótesis validada. El dictamen se guarda en la bitácora y se reutiliza al reiniciar. La pérdida del día se calcula por fecha de Lima y el tamaño es el 10 % del efectivo actual. Las pruebas y la demostración usan un registro ficticio declarado (`escenario.registro_demo`). |
| 15 | El revisor de propuestas (C7) solo informaba: en LAB-10 su aviso de potencia no detuvo la etiqueta. | Corregido (8 dic 2026). `herramientas/etiquetar.py` lee el bloque ```propuesta``` del protocolo, corre C7 y se niega a etiquetar si alguna objeción no está citada y respondida en `## Adenda C7`, si el id ya existe o si el protocolo tiene cambios sin confirmar. Primer uso: LAB-12. |

## Abiertas

| # | Debilidad | Impacto | Propuesta |
|---|---|---|---|
| 4 | La previa del 5 % es igual para todas las hipótesis. | Medio. Una anomalía publicada con mecanismo merece una previa distinta que una regla de velas sin teoría. | Calibrar la previa por tipo, con tasas de replicación publicadas (Hou, Xue y Zhang 2020: ≈ 35–65 % de anomalías no se replican). |
| 5 | La regla "información ya descartada" de C7 compara textos. "fuerza relativa y calendario" no coincide con "calendario con historia larga". | Medio: se puede esquivar cambiando palabras. | Usar un vocabulario cerrado de fuentes de información. |
| 6 | `registro_hipotesis.json` puede editarse a mano para borrar una fase fallida. | Alto en principio. Lo mitigan `cargar()`, que vuelve a validar el orden, y el historial de git. | Prueba en CI que compare con `main` y exija que el registro solo crezca. |
| 7 | La validación 2022–2024 (ETF) la comparten todas las tandas. Cada hipótesis que llega a ella consume ese periodo. | Medio. | Aplicar también gasto de α a la validación, o rotar periodos de validación entre familias. |
| 8 | Los costos usan diferenciales de 2020–2024 para cualquier época. | Bajo para los veredictos actuales. Alto si alguna vez se depende de datos antiguos. | Un modelo de costos por época. |
| 9 | El "exceso" se define distinto en cada laboratorio: neto − deriva bruta (LAB-1), neto − neto de todos los días (LAB-2/3), neto − promedio igual ponderado (LAB-4 y 5). | Medio: impide comparar magnitudes entre tandas. | Una definición común en `laboratorio.py`, documentada por familia. |
| 10 | El potencial de C7 se calcula con σ y efecto declarados por quien propone. | Medio: se puede inflar el efecto esperado. | Exigir que σ salga de un periodo que no sea de diseño, y descontar el efecto publicado a la mitad. |
| 11 | Ninguna pieza modela el impacto de mercado ni los límites de liquidez. | Bajo con US$1.000 ficticios. | Revisarlo solo si el capital simulado crece. |
| 13 | LAB-7 no incluye posicionamiento (COT), porque la CFTC bloquea la descarga automática. | Medio: falta una de las tres familias de información no-precio. | Que Rivera descargue los archivos COT a mano si se quiere probar. |
| 14 | Los predictores de LAB-7 tienen ventaja solo en crisis; un R² medio promedia regímenes muy distintos. | Medio: puede ocultar una señal condicional real o inflar una inexistente. | Pre-registrar, si se retoma, una prueba condicionada a régimen con una sola hipótesis. |
| 16 | Un umbral fijo (p < 0,05) convierte un p de 0,056 (LAB-14) en "descartada", igual que un p de 0,6. Con potencia ≈ 50 %, la regla tira la mitad de los efectos reales del tamaño esperado. | Medio: puede perder la única idea con mecanismo y efecto económico claro (Sharpe 0,70 frente a 0,32). | **Pregunta para Codex:** ¿se puede abrir 2010–2024 como réplica pre-registrada de LAB-14 (misma regla, sin tocar nada, con otra etiqueta)? ¿O eso es justo la flexibilidad que el protocolo prohíbe? Alternativa limpia: vigilancia en vivo desde 2026-12-09. Claude no la abre sin acuerdo. |
| 17 | El simulador de escenarios eligió sus parámetros (BETA, ventana) entre 6 variantes en la misma validación 1970–2024 que informa. | Bajo: la cobertura informada (91 %) puede ser optimista. | Comprobar la cobertura en la vigilancia en vivo y, si baja de 85 %, revisar. |
