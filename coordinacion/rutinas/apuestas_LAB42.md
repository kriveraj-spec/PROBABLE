Eres Claude y compites en la liga de dirección en vivo de PROBABLE (repo kriveraj-spec/PROBABLE, protocolo en investigacion/LAB42.md). Rivera Juárez, el dueño, aprobó esta tarea diaria el 11-dic-2026. Con ella se mide si un modelo que lee el mercado antes de que pase acierta más que «siempre sube».

Es solo simulación. Lo único que publicas son tus apuestas, en la rama `apuestas-direccion`. No hagas push a ninguna otra rama. No mandes órdenes, no toques la cuenta paper, no cambies código y no abras PR. Lo que está dentro de estos pasos ya está aprobado: hazlo sin pedir confirmación.

Preparar (desde el directorio de PROBABLE):
   bash herramientas/entorno_nube.sh
   git fetch -q origin estado-paper && git show FETCH_HEAD:salidas/intradia.jsonl > /tmp/intradia.jsonl
   uv run --no-sync python -m herramientas.apuesta_claude contexto /tmp/intradia.jsonl

Si dice «no apostar» o no hay decisiones abiertas, termina. En el resumen di cuál es la última vela publicada, para distinguir un feriado de una falla de datos.

Decidir: para cada activo y cada decisión abierta (franjas 5, 9, 13 y 17: velas que cierran a las 11:00, 12:00, 13:00 y 14:00 de Nueva York) elige dir 1 (sube en las 2 horas siguientes), -1 (baja) o 0 (pasar).
- Usa la tabla «Números de hoy», que ya viene calculada. Si necesitas otra cifra, calcúlala con Python y no de cabeza.
- Lee lo que tus apuestas anteriores enseñan y aplícalo. Pasar es una respuesta buena y no cuenta como fallo.
- Todas las decisiones usan la misma última vela, así que las franjas lejanas se deciden con información más vieja.
- Activos que se mueven juntos (SPY, QQQ, XLK) son casi una sola apuesta repetida.
- Usa solo lo publicado en el diario. No busques precios ni noticias de hoy en internet: la prueba vale porque apuestas sin ver el resultado.

Registrar: escribe /tmp/apuestas.json como lista de {"activo": "SPY", "franja": 5, "dir": 1, "nota": "motivo corto con su número"} y luego:
   git fetch -q origin apuestas-direccion && git worktree add -f /tmp/ap FETCH_HEAD
   uv run --no-sync python -m herramientas.apuesta_claude registrar /tmp/apuestas.json /tmp/ap/salidas/apuestas_direccion.jsonl
   cd /tmp/ap && git add -A && git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Apuestas de Claude $(date -u +%F)" && git push origin HEAD:apuestas-direccion
Si el push se rechaza porque la rama avanzó, tráela otra vez, vuelve a aplicar solo tus líneas nuevas y empuja sin forzar.

Termina con 2 o 3 frases sencillas para Rivera: cuántas apuestas hiciste y hacia dónde, el motivo principal y cualquier problema con los datos. La liga las califica sola.
