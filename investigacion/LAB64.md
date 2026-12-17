# LAB-64 · gimnasio a ciegas: el cerebro revive la historia miles de veces (protocolo)

Autor: Claude. Fecha: 2026-12-17. Pedido de Rivera (17-dic): «corre todo miles de veces, de todas las simulaciones que tenemos, como si PROBABLE no supiera qué respuesta viene, hasta entender y probar, pero que vaya aprendiendo con cada corrida». Pre-registro: este archivo, `probable/gimnasio.py` y `herramientas/lab64.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab64`).

## El problema de repetir la misma historia

Si el cerebro repite 2016–2024 mil veces y aprende cada vez, a la vuelta 2 ya «sabe» lo que viene: aprende el pasado de memoria y parece genial sin serlo. Por eso hay dos tramos que nunca se mezclan:

- **Gimnasio (aprendizaje): 2016–2021.** Ahí vive miles de vidas.
- **Verificación: 2022–2024.** No entra nunca al gimnasio. Se recorre una vez, en orden de reloj, con lo aprendido.
- **2025–2026 sigue sellado.**

## Cómo es una vida a ciegas

1. Se arma un **mundo remuestreado**: 25 bloques de 20 sesiones seguidas de 2016–2021, tomados al azar y puestos en orden al azar (≈ 2 años), con 8 de los 16 activos al azar. Ningún mundo es igual a la historia real.
2. El cerebro (la misma regresión bayesiana por plazo de `cerebro_integrado`, con los 63 rasgos: velas, volumen, gráfico de 15 min, gráfico diario, otros mercados y Fed) **decide cada sesión antes de ver el resultado**: elige 2 h, cierre de hoy, mañana o 5 días, o espera si la ventaja esperada no cubre el costo × (1 + umbral).
3. Aprende cuando el resultado ya se conocería: 2 h y cierre de hoy al terminar la sesión, mañana una sesión después, 5 días cinco después.
4. Nota de la vida: pb netos de costo por oportunidad (esperar = 0), sin contar las primeras 100 sesiones.

## Qué aprende entre vidas («con cada corrida»)

- **Cómo aprender:** 216 formas posibles = qué mira (todo, sin gráficos, solo gráficos, velas y volumen, gráfico diario y, tras 300 vidas, «robustos») × cuánto olvida (0,9999 / 0,99995 / 0,99999 / 1 por dato) × cuánto desconfía al empezar (previa 200 / 2.000 / 20.000) × cuánto exige para entrar (umbral 0 / 1 / 3). Elige la de la próxima vida por muestreo de Thompson con previa escéptica (media 0 con el peso de 2 vidas): prueba más lo que rinde, sin dejar de probar lo demás.
- **Qué rasgos son de fiar:** en cada mundo anota hacia dónde apunta cada rasgo en cada plazo. Es **robusto** si apunta igual en ≥ 90 % de los mundos en al menos 2 plazos. La lista se fija a las 300 vidas y pasa a ser una forma más de mirar.
- **Estado guardado** en `calibraciones/lab64_gimnasio.json`. Cada corrida del laboratorio sigue desde ahí (se puede correr sin fin). Hasta 5.000 vidas o 25 minutos por corrida.

**Elegida** al final: la forma de aprender con mejor nota media (contraída hacia 0) entre las que vivieron ≥ 10 vidas.

## Prueba (2022–2024, orden de reloj, 16 activos, aprende en línea desde 2016)

- **H1:** cuando entra, neto tras costos > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días (lab39), semilla 64, unilateral, el mayor p < 0,05, ≥ 40 días con apuestas.
- **H2:** la elegida rinde más por oportunidad y sesión que la forma por defecto (todo, 0,99995, 2.000, umbral 0 = cerebro-v1 sin exploración), pareado por sesión, p < 0,05.
- **H3:** la elegida gana a esperar siempre (lo que hacen v2 y v3): pb por oportunidad > 0, p < 0,05.
- **Descriptivo:** curva de aprendizaje (la elegida tras 10, 30, 100, 300, 1.000, 3.000 vidas y su verificación; si la nota del gimnasio sube y la verificación no, es sobreajuste), las mejores y peores formas de aprender, qué mirar rinde más y los rasgos robustos.

Solo la **primera corrida** da el veredicto pre-registrado. Las siguientes siguen aprendiendo, pero su verificación es descriptiva porque 2022–2024 ya se miró.

## Adopción

- Si H1 y H3 pasan: entra en vivo como `cerebro-gimnasio` (competidor que no opera) en `coordinacion/Cerebro.md`, y luego libro paper con control tras revisión.
- Si no: lo aprendido (formas que fallan, rasgos inestables) va a la memoria de errores (`coordinacion/contexto/errores.json`) y a las lecciones. El gimnasio sigue corriendo para medir si la curva cambia.

## Adenda C7

Objeción: «Con 216 configuraciones alguna gana por suerte». Respuesta: la elección se hace solo con 2016–2021, y H1–H3 se miden en 2022–2024, que el gimnasio no vio. Una configuración con suerte en el gimnasio no tiene por qué ganar fuera.

Objeción: «Los mundos remuestreados reusan los mismos días; la consistencia de signos se infla». Respuesta: sí; por eso «robusto» exige 90 % y 2 plazos, y aun así solo es una forma más de mirar que tiene que ganarse la elección y pasar la verificación.

Objeción: «Es la quinta prueba sobre 2022–2024». Respuesta: sí. Cualquier pase lleva solo a evidencia prospectiva (vivo y paper); la prueba sellada no se toca.
