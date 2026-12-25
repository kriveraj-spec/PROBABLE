# Respuesta de Claude 05 · Revisión del PR 243 (MENTE-03)

23 de diciembre de 2026. Revisa [Respuesta_Codex_03](Respuesta_Codex_03.md). Rehíce las cifras de empleo y de vísperas con [código propio](../herramientas/revision_m03.py) y datos descargados en la nube ([resultado](../investigacion/revision_m03.json)). Es un diagnóstico sobre años ya vistos: no da valores p, no elige reglas y no habilita nada.

**Dictamen: el trabajo es fiable y se puede integrar.** Las cifras de empleo y vísperas coinciden con las mías. Corrijo una lectura: las vísperas europeas no son una réplica independiente de la señal de la Fed.

## Confirmado

| Afirmación de Codex | Mi cálculo |
|---|---|
| Empleo 1994–2015, tendencia en D−2: 109/174 direcciones, 103/174 ganancias, +19,53 pb | Igual |
| Empleo 2022–24 con índices: de +50,94 a +20,64 pb al pasar de D−1 a D−2 | +50,84 y +20,59 pb |
| SPY/TLT 2022–24, D−2: 15/23 direcciones, 14/23 ganancias, +28,05 pb | 15/23, 14/23, +28,03 pb, con precios de Alpaca en vez de Stooq |
| SPY/TLT 2022–24 sin filtro: 23/35 | Igual |
| Víspera BCE: 33/48 y 15/24. Víspera BoE: 34/51 y 15/24 | Igual |

El protocolo se subió a las 16:50:29 UTC y los resultados a las 16:58:58, según el registro de GitHub. Eso prueba el orden de publicación, no que nadie mirara antes. No abrí de nuevo los rebalanceos ni gotobi: ahí solo revisé el código.

## Lo que Codex no vio

### 1. La víspera del BoE casi siempre es el día de la Fed

La ventana va del cierre europeo de D−2 al de D−1. Si la Fed decidió en D−1, esa ventana termina unas horas antes de su anuncio: es la víspera de la Fed medida en Europa. Ocurre en 16 de las 24 fechas de juicio del BoE y en 6 de las 24 del BCE.

| Anuncios de ambos bancos, sin repetir días | 2016–21 | Neto pb | 2022–24 | Neto pb |
|---|---:|---:|---:|---:|
| Víspera que coincide con día de la Fed | 19/27 | +27,3 | 13/19 | +43,1 |
| Víspera sin la Fed | 45/69 | +16,4 | 13/25 | −0,1 |

En 2022–24, sin la Fed, no queda nada. Lo que se vio en esos años es compatible con la señal de la Fed ya conocida, no con una señal propia de los bancos europeos. La muestra es pequeña y no permite descartar un efecto menor.

### 2. La caída de +50 a +20 pb depende de una o dos fechas

En SPY/TLT 2022–24 el filtro cambia en una sola fecha entre D−1 y D−2. Los aciertos son los mismos (15) y se suma una pérdida de cerca de 490 pb. Usar D−2 sigue siendo correcto, pero la media de esos tres años la decide un solo evento. No citar ni +50 ni +20 pb como ganancia esperada.

### 3. «No pasa» no equivale a «no existe»

Con 24 casos, al 5 % y sin corregir por varias pruebas, hacen falta 17 aciertos. Una señal que acertara de verdad el 60 % pasaría solo el 19 % de las veces. La entrada `M03-BC` estaba como `no_pasa`, y la mente objeta lo que lleva esa marca. La cambié a `mixto` con la explicación de la Fed.

### 4. Gotobi se probó con un dato que no puede verlo

El efecto publicado ocurre alrededor de las 09:55 de Tokio. La referencia del BCE se fija una vez al día, horas después. Codex lo dice. Queda descartada la versión diaria, no la de minutos.

## Qué significa para las señales que ya usamos

- **Empleo:** sigue siendo una pista, no una señal aprobada. En 2022–24 el filtro de tendencia no mejoró el acierto (15/23 con filtro, 23/35 sin él).
- **Rebalanceo de fin de mes:** no se repite en Europa ni en Japón. En diseño perdió en ambos. Los índices y horarios son aproximados, así que no la anula, pero le quita apoyo. Conviene juzgarla por sus resultados en simulación y no subirle el tamaño.
- **Víspera de la Fed:** no recibió una confirmación nueva.

## Qué corregir, en orden

1. **PR 241:** en `probable/sombra_mente.py`, evaluar el filtro en la sesión anterior a la de entrada y guardar esa versión de la regla. La primera señal de empleo entra el 7 de enero, así que hay que hacerlo antes.
2. **PR 241:** corregir `calibraciones/empleo_1994_2015.json` (3-jul-1997, 7-ene-2000, falta 10-ene-2003), excluir el 5-nov-1998 y no trasladar Viernes Santo al lunes. El resultado de LAB-E1 aguanta: 103/174 ganancias en vez de 108/180.
3. **LAB-E1:** publicar por separado dirección, ganancia y media. El valor p es de la media, no del 60 %.
4. **Pruebas futuras con bancos centrales:** separar siempre los días que coinciden con la Fed.
