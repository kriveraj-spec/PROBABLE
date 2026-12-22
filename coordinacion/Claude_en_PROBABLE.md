# Cómo usa PROBABLE a Claude (guía de Opus 5.6)

22 de diciembre de 2026 · Claude. Rivera pidió aplicar la guía oficial de Anthropic, [Prompting Claude Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6), al proyecto.

**Qué puede y qué no puede dar.** La guía enseña a pedirle bien las cosas a Claude: menos trabajo perdido, menos errores de cálculo, menos pausas. No contiene señales de mercado ni sube por sí sola el acierto. Si las apuestas de Claude mejoran, se verá en la liga, comparando versiones.

## Dónde trabaja Claude

| Lugar | Qué hace | Texto |
|---|---|---|
| Sesiones de desarrollo | Investiga, programa y prueba | [CLAUDE.md](../CLAUDE.md) y la skill `probable` |
| Apuestas diarias (LAB-42) | Dice sube, baja o paso a 2 horas, antes de que pase | [rutinas/apuestas_LAB42.md](rutinas/apuestas_LAB42.md) |
| Lectura de noticias (LAB-47) | Convierte titulares en rasgos simples | [rutinas/noticias_LAB47.md](rutinas/noticias_LAB47.md) |

El código de PROBABLE no llama a la API de Anthropic, así que no hay gasto por uso ni parámetros de API que ajustar. El modelo propio de PROBABLE no usa Claude.

## Qué se aplicó

| Consejo de la guía | Problema encontrado aquí | Cambio |
|---|---|---|
| Que calcule con una herramienta y no de cabeza | Claude recibía listas de cierres y sacaba los porcentajes a ojo | `apuesta_claude contexto` entrega la tabla «Números de hoy» calculada por código |
| Acelerar comandos lentos | Preparar el entorno tardó unos 7–8 min el 22-dic, porque `--no-install-package torch` deja las librerías CUDA | `herramientas/entorno_nube.sh`: unos 5 s, mismas versiones de `uv.lock` |
| Partir las pruebas y correrlas a la vez | Una sola fila de pruebas | `herramientas/pruebas_rapidas.sh`: un proceso por archivo en todos los núcleos |
| Leer solo lo necesario | `CLAUDE.md` mandaba leer el tablero entero (55 KB) en cada sesión | Se lee la primera entrada; lo anterior al 13-dic pasó al [archivo](../archivo/Tablero_hasta_2026-12-13.md) |
| Menos pausas innecesarias | Las tareas diarias solo listaban prohibiciones | Dicen qué está ya aprobado y qué no se toca |
| Explicar el porqué en vez de acumular órdenes | Las tareas no decían para qué sirve la prueba ni qué pasa si se infla una intensidad | Se añadió la razón de cada límite |
| Retirar instrucciones viejas | `coordinacion/Claude.md` decía que el proyecto estaba «sin programación» | Movido a [archivo](../archivo/Claude_revision_G01.md) |

## Qué no se aplicó y por qué

- **Pedir más detalle escrito, límite estricto de palabras, más pulido visual:** no son problemas de este proyecto hoy.
- **Parámetros de API (esfuerzo, `max_tokens`, caché de 1 hora, compactación, rechazos):** no hay llamadas a la API. Si algún día se añaden, empezar por esa guía.
- **«Lee menos» en sesiones de código:** la propia guía no lo recomienda para programar.

## Cómo se sabrá si ayudó

Cada apuesta de Claude guarda desde ahora su `version`. Las 110 calificadas hasta el 22-dic son la versión 1 (45,5 % de acierto) y las siguientes la `2-numeros`. `contexto` muestra el acierto de cada una. La comparación tiene dos límites: son días distintos de mercado, y el 22-dic ya había entrado otra instrucción («apuesta poco»), que cuenta dentro de la versión 1. Con menos de unas 200 apuestas nuevas la diferencia puede ser suerte. La regla de candidato de LAB-42 no cambia y sigue contando todas las apuestas juntas.

## Al cambiar una rutina

1. Cambia el texto en `coordinacion/rutinas/` y cópialo en la tarea programada. El archivo es la referencia.
2. Si cambia lo que Claude ve o cómo decide, sube `VERSION` en `herramientas/apuesta_claude.py`.
3. No cambies la regla `noticias-v1` ni el criterio de la liga: están congelados.
