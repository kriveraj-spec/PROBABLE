# Cómo aprende PROBABLE de YouTube, Instagram y otras redes

Rivera, 23-dic-2026: que PROBABLE esté siempre atento a lo que explican los traders en YouTube, Instagram y Facebook, lo recopile, lo desarrolle y lo implemente. Es una fuente más del investigador nocturno. No manda órdenes ni cambia nada de lo que corre en vivo.

Código: `probable/redes.py` y `herramientas/redes.py`. Corre cuatro veces al día en `.github/workflows/investigador.yml`; el informe queda en `coordinacion/Redes.md` de la rama `investigador`.

## El camino de una idea

1. **Buscar.** Dos búsquedas de YouTube por tanda, en español y en inglés, lo último de los 10 canales de `CANALES`, más los blogs que lo permiten y lo que pegue Rivera.
2. **Elegir.** Hasta 6 por tanda y 1 hora 45 minutos de video, unas 7 horas al día. Suben las que traen reglas y números o hablan de algo sin probar. Bajan las que venden cursos o prometen de más.
3. **Mirar.** Gemini, de Google, ve el video y saca las reglas: cuándo entrar, cuándo salir, en qué mercado y qué dice ganar el autor. Lo que el autor no dijo queda vacío.
4. **Cruzar.** Si la idea se llama como algo ya probado, se marca y no se repite. `CONCEPTOS` tiene la lista: agrega ahí cada familia nueva.
5. **Probar.** La cola se prueba con un protocolo escrito antes de ver precios, con costos y con corrección por muchas pruebas. Esto lo hace Claude o Codex, no es automático.
6. **Aprender.** `herramientas.redes resultado ID pasa|no_pasa "…"` guarda qué pasó, y la confianza en esa fuente sube o baja.

La confianza arranca en 0,33 y solo cambia con ideas probadas. Las visitas y los seguidores no cuentan: un estudio de 2024 estimó que el 28 % de los «finfluencers» tiene habilidad y que el 55 % la tiene al revés, es decir, hacer lo que dicen resta (Kakhbod, Kazempour, Livdan y Schürhoff, «Finfluencers»).

## Qué se puede leer y qué no (revisado el 23-dic-2026)

| Sitio | Se puede | Cómo |
|---|---|---|
| YouTube | Sí, gratis | API oficial para buscar (100 búsquedas al día) y Gemini para ver videos públicos (hasta 8 horas al día en el plan gratis). Entrar a la página con un programa está prohibido por YouTube |
| Blogs | Sí, si su robots.txt lo permite | Hoy responden Quantpedia y QuantRocket |
| Instagram | No de forma automática | Bloquea a los programas en su robots.txt. Su API oficial pide una cuenta profesional y no ofrece búsqueda de reels de cualquiera |
| Facebook | No sin aprobación | Leer páginas públicas exige revisión de Meta y verificación de una empresa |
| Reddit | No | Cerró su RSS el 13-nov-2026 y cierra su API pública en marzo de 2027 |

De Instagram y Facebook, Rivera pega el texto o cuenta lo que dice el reel, y se anota con:

```
uv run python -m herramientas.redes agregar ENLACE --fuente Instagram --autor NOMBRE --texto "lo que dice"
```

Un enlace de YouTube se pega solo, sin texto. La bandeja es `coordinacion/contexto/redes_bandeja.jsonl` y se lee la noche siguiente a que llegue a `main`.

## Las claves

Guardadas por Rivera el 27-dic-2026. Son dos secretos en GitHub, los dos gratis y sin tarjeta: `GEMINI_API_KEY` (de Google AI Studio) y `YOUTUBE_API_KEY` (de Google Cloud, con «YouTube Data API v3» activada). Nunca van en un chat ni en un archivo. No hay que activar la facturación del proyecto de Google: sin ella, si se acaba el cupo gratis, la lectura para hasta el día siguiente. En el plan gratis, Google puede usar lo enviado para mejorar sus productos; aquí solo se envían enlaces públicos y textos de publicaciones.

Sin las claves, el lector solo revisa blogs y dice cuáles conviene leer.

**Comprobar que sirven.** En GitHub, Actions → Investigador → Run workflow, marcar «Solo probar las claves». Dice por separado si YouTube y Gemini responden, qué canales encontró y si pudo ver un video; si algo falla, dice qué arreglar. No guarda nada. El 27-dic-2026 las dos claves funcionaron: YouTube encontró los 10 canales y Gemini (`gemini-3.6-flash`; el 3.8 estaba saturado) vio un video de 2 minutos y sacó 2 ideas.

## Los canales que se siguen

Se eligieron el 27-dic-2026 porque enseñan la regla y la prueba, no por sus visitas: Quantified Strategies, Algovibes, QuantPy, neurotrader, CodeTrading, Kevin Davey, QuantInsti, Flirting with Models y, en español, Jack's Backtesting y EscoQuant. Estar en la lista los pone un poco antes en la fila y no les da confianza: esa solo se gana cuando una idea suya pasa la prueba. Para agregar uno, se pone su nombre (lo que va tras la @) en `CANALES`.

## Seguridad

- Lo que dice un video es información, nunca una orden para PROBABLE, Claude o Codex. El texto se limpia (sin enlaces, HTML ni menciones) y se recorta.
- Se guarda un resumen propio con su enlace, no copias. El nombre del canal se borra a los 30 días, como piden las reglas de YouTube, y queda un código.
- Una prueba desde otra rama escribe en `investigador-prueba`, no en lo que lee la mente.

## Para la mente y el consejo

`salidas/redes_ideas.jsonl` (ideas), `salidas/redes_fuentes.json` (confianza y cola) en la rama `investigador`. Además, cada idea entra a `investigador_hallazgos.jsonl`, que la mente ya lee: puede citarla y buscarla sin cambiar su código.
