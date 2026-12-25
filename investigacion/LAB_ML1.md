# LAB-ML1 · Memoria larga: ¿lo que la mente encontró aguanta en 1994–2015, y qué más hay ahí?

Pre-registro del 25-dic-2026, subido antes de bajar un solo precio de los que usa. Pedido de Rivera (24-dic): «sigue
desarrollando la mente de probable con todo lo posible que le puedas meter». Código: `probable/memoria_larga.py` y
`herramientas/labml1.py`, opción `labml1` del flujo Laboratorio.

**El problema:** la mente lleva 2.388 experimentos y ninguno pasa su prueba estricta. Parte de la causa es que comprueba
con tres años (2022–24): unos 20–36 eventos por idea. Con tan pocos, hasta un efecto real se confunde con suerte.

**Datos:** retornos diarios de Kenneth French (mercado, empresas pequeñas, 12 y 49 industrias) y bono a la par a 10 años
con la curva del Tesoro, 1993–2024. Fechas de la Fed, el Tesoro y la BLS. Todo oficial y gratis. 2025+ sigue sellado.
No existen los ETF y acciones exactos tan atrás: cada uno se cambia por su industria (`APODOS`). Un activo sin sustituto,
o cuyo sustituto se movió distinto a él en 2016–24 (correlación diaria menor que 0,6), no se juzga con estos años.

## Parte A · Volver a juzgar lo que ya pasó el diseño (no relaja el criterio)

- Ideas: las 64 que pasaron el diseño 2016–21 hasta el 24-dic, en el orden en que se probaron. Sin los metaanálisis.
- Para cada una: la misma regla en 1994–2015 contra 40.000 sorteos de días cualquiera, costos incluidos.
- Las dos muestras que la idea no vio (2022–24 y 1994–2015) se juntan en una sola p con el método de Fisher.
- Nivel: **el mismo LORD++ al 5 %**, contando las 64 desde la primera. Una idea sin sustituto usa solo su p de 2022–24.
- **Confirmada** si la p conjunta ≤ nivel y, además, en cada una de las dos muestras gana neto de costos y acierta más
  que en días cualquiera, y en 1994–2015 hubo al menos 40 eventos.
- Aviso: la pista de empleo (SPY/DIA/IWM contra bonos) ya se miró en 1994–2015 con LAB-E1. No es nueva: si se confirma,
  solo dice que el método reconoce lo que ya se sabía.
- Una idea de acción (p. ej. SBUX) juzgada con su industria habla del mecanismo, no de esa empresa.

## Parte B · Buscar en los 22 años viejos y comprobar en 2016–24

- Fechas: todas las que la mente conoce más las que llevaba días proponiendo sin respuesta: cupones del Tesoro
  (15 de feb, may, ago y nov), quincena de los planes 401k (día 15), pago de dividendos del SPY (último día hábil de ene,
  abr, jul y oct), vencimiento trimestral de futuros y opciones, inicio del silencio de recompras (10 sesiones antes
  del fin de trimestre), cierre fiscal japonés (último día hábil de marzo) y fin de año (último día hábil).
- Sustitutos de SPY, IWM, XLK, XLE, XLF, XLV, XLP, XLU, XLB, XLI, XLY y TLT; mismas entradas, días y jugadas de la
  mente; filtros: ninguno, tendencia arriba y tendencia abajo.
- Diseño 1994–2015: **una sola idea por fecha**, la de z más alto (media del evento menos media de días cualquiera, entre
  su error), con neto > 0 en 1994–2004 y en 2005–2015 y al menos 20 eventos.
- Verificación 2016–2024, una vez: p contra 40.000 sorteos, **Holm al 5 %** entre las fechas. Pasa si además gana neto y
  acierta más que en días cualquiera.
- Fed, empleo, subastas y fin de mes ya se conocían en 2016–24: si pasan, no cuentan como hallazgo nuevo.

## Qué cambia según el resultado

- Lo confirmado o lo que pase queda como **candidata** de la mente (sombra y su libro ficticio). No entra al consejo, ni
  al libro paper, ni a nada en vivo sin la revisión de Rivera.
- Lo que falle en 1994–2015 (p > 0,5 con 40 eventos o más) se le baja a la mente: deja de seguir esa pista.
- Pase lo que pase, la mente aprende a hacer sola esta segunda comprobación cada noche.

Debilidades: los mercados cambiaron en 22 años; los costos de hoy son menores que los de entonces; los sustitutos no son
operables; las ideas parecidas no son pruebas independientes.

## Adenda 1 (25-dic-2026, después de la primera corrida y antes de la segunda)

La primera corrida confirmó 5 de 64: dos del informe de empleo (ya conocidas por LAB-E1) y tres que compran acciones
contra bonos tres sesiones antes de una subasta larga. Al revisarlas apareció una duda: la subasta larga suele ser en
miércoles y tres sesiones antes es viernes, el día del informe de empleo. En 128 de 386 fechas viejas (33 %) y 28 de 132
de 2022–24 (21 %) caen el mismo día. Pueden ser **ecos** del empleo, no una señal nueva. Además LAB-SUB1 ya enseñó que hay
que exigir que la subasta estuviera anunciada al entrar.

Regla que se agrega, que **solo puede quitar** confirmaciones:

- A cada idea confirmada se la vuelve a medir, en las dos muestras, sin los casos cuya tenencia incluye un día de la Fed o
  de empleo (salvo que ese sea su propio evento) y, si es de subastas, solo con las anunciadas hasta el día de entrada
  (`announcemt_date` del Tesoro).
- Sigue confirmada si gana neto en las dos y la p conjunta de esa medición es menor que 0,05. Si no, queda como «eco».
- Un eco no suma nivel a LORD++: para las siguientes cuenta como no rechazada.
- En la lista de la Fed, dos fechas seguidas (15 y 16 de septiembre de 2003) son una sola reunión: queda la última.

**Vale la segunda corrida, dé lo que dé.** La parte B no cambia (0 de 17 pasan).

## Adenda 2 (25-dic-2026, después de la segunda corrida y antes de la tercera)

La revisión general de errores (LAB-AUD1) encontró un fallo que también toca a este estudio: la historia decidía el filtro
y el sentido de 5 sesiones con el mismo cierre al que entra. En vivo ese cierre todavía no existe. La segunda corrida usó
esa regla y por eso **deja de valer**.

Antes de escribir esto ya vi los p corregidos de 2016–24 en LAB-AUD1, así que esa parte no es ciega. Los de 1994–2015 no.

- Se repite todo con el filtro y el sentido mirados una sesión antes de entrar (`retraso=1`), en los dos tramos y en la
  prueba de eco. Mismas 64 ideas, mismo orden, mismas semillas y mismos umbrales.
- Una idea que con la regla corregida no pasa el diseño completo de 2016–21 queda como «regla vieja» y se suelta. Gasta su
  prueba en LORD++ igual que las demás.
- La corrección solo puede bajar de nivel: ninguna idea sube por ella.
- La parte B se repite entera con la regla corregida: su búsqueda también usaba filtros.
- LAB-RT1 decidía con el cierre anterior desde el principio y no se repite por esto. Sí cambia a quién reta: si una idea
  deja de estar confirmada, su reto queda solo como antecedente.

**Vale la tercera corrida, dé lo que dé.** Las dos anteriores quedan en la historia de Git.
