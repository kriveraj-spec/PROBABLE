# LAB-AN1 · El análisis del gráfico, paso a paso y con nota por paso (protocolo)

Escrito el 28 de diciembre de 2026, antes de correr nada con precios reales. Pedido de Rivera (28-dic, 13:43 de Lima): «no es necesario mejorar el dibujo si no el analizes con lo q te expliqué», y a las 13:44: «el posible grafico, porcentaje de crediilidad y q se deberia hacer ahora». Lo que explicó está en [LAB-DB2](LAB_DB2.md): primero en días, con la tendencia «como una serpiente»; luego a qué se parece «del mismo grafico» y «que es lo que deberia tocar»; al final, si en 15 minutos «ha ido subiendo o bajando».

## Qué se sabe antes de empezar

Esto no parte de cero, y 2022–2024 ya se miró con ideas parecidas:

- LAB-DB2: los altos y bajos, los tramos parecidos y los 15 minutos no mejoraron el dibujo ni el rumbo.
- LAB-PL1: los planes con niveles perdieron 7 pb cada uno, aunque sus probabilidades eran ciertas.

Lo esperado es que tampoco dé ventaja. Se hace porque Rivera quiere la lectura razonada, y porque nadie ha medido **qué paso de la lectura falla** ni cuánto creerle a cada combinación. Pasar aquí no bastaría para operar: haría falta que se repita en vivo.

## La lectura, al cierre de cada sesión

1. **Tendencia.** La serpiente de LAB-DB2 (un giro cuenta cuando el precio se alejó tres movimientos diarios normales del extremo). Sube si sus dos últimos altos y sus dos últimos bajos van subiendo; baja si los dos van bajando; si no, no opina.
2. **Tramos parecidos.** Los 15 tramos pasados del mismo activo más parecidos en sus últimas 60 sesiones, con la tendencia de 60 sesiones para el mismo lado, ya terminados y separados al menos 10 sesiones. Opina si el 60 % o más fue después para el mismo lado.
3. **Qué debería tocar.** Con el lado de los pasos 1 y 2, el objetivo y el nivel que desmiente la lectura salen de `probable/plan.py` (LAB-PL1), y sus probabilidades, de los caminos simulados sin rumbo.
4. **Los 15 minutos.** Opinan si la última sesión se movió al menos un cuarto de lo normal y sus dos últimas horas fueron para el mismo lado.
5. **Conclusión.** Sube o baja según los pasos 1 y 2. Espera si se contradicen, si no dicen nada o si los 15 minutos van en contra.

**Credibilidad.** Lo que se acertó las otras veces que salió la misma combinación de pasos, acercado a la base (apostar a ese lado cualquier día) cuando hubo pocas sesiones distintas: hacen falta 250 para creerle la mitad. Cada caso que vence la corrige.

**Posible gráfico.** Cómo siguieron los tramos parecidos que terminaron hacia el lado de la lectura y los que no.

Los umbrales (60 %, un cuarto, 250) se fijaron a mano y no se tocan después de mirar.

**Altos y bajos.** A las 13:57 Rivera añadió «bajos mas bajos y altos mas altos», con capturas. La lectura nombra las cuatro formas: los dos suben, los dos bajan, se ensancha (altos más altos y bajos más bajos) o se cierra. También avisa cuando el precio rompe apenas su último alto o bajo y cierra de vuelta. Eso último ya se probó como señal y no pasó ([LAB-R1](LAB_R1_resultados.md)), así que aquí describe y no vota. Se agregó antes de ver ningún resultado: la primera corrida se canceló mientras bajaba las velas. No cambia los pasos, los umbrales ni las pruebas; solo suma una tabla sin prueba.

## Examen

79 activos, velas SIP diarias y de 15 minutos, 2016–2024; 2025 en adelante sigue sellado. Se lee cada cierre de 2022–2024 sin ver lo que sigue y se mira qué pasó 10 sesiones después.

- **H1:** seguir la conclusión (cuando no dice esperar) gana más que comprar siempre **y** más que repartir al azar los mismos lados. Vale la peor p.
- **H2:** la lectura rinde más cuando los 15 minutos van a favor que cuando van en contra.
- **H3:** el precio toca primero lo que debía más veces de lo que decía la simulación sin rumbo.
- **H4:** la credibilidad se equivoca menos (Brier) que la base.

Holm sobre 4 al 5 %. Cada sesión vale una observación; bootstrap circular en bloques de 20 sesiones, semilla 81229. Sin costos: si no gana sin ellos, tampoco con ellos.

Además, sin prueba: la nota de cada paso frente a repartir al azar sus mismos lados, qué paso apuntó mal primero cuando la conclusión falló, y si la credibilidad dicha se cumple.

## Ensayo previo con precios inventados

- Sin nada que leer (4 mundos de 12 activos): ninguna de las 16 pruebas pasó. Decir siempre «sube» era mala vara para calificar un paso, porque castigaba decir «baja» en mundos que subían: por eso cada paso se compara con repartir al azar sus mismos lados.
- Con una tendencia escondida que continúa (2 mundos): la tendencia y los tramos parecidos sacaron entre 7 y 10 puntos sobre el azar, H3 pasó en los dos y H4 en uno; H1 en ninguno. Un patrón así se nota en las notas por paso aunque no gane a comprar siempre.

## Adopción

La lectura se muestra en la app pase o no, con la nota medida de cada paso y su credibilidad al lado de la base. No vota en el consejo ni abre operaciones: qué hacer ahora lo sigue diciendo `probable/trader.py`. Un paso que pase entra a la lista de candidatos a vigilar en vivo, no al consejo.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierta para H1, como mostró el ensayo. La nota por paso junta miles de lecturas y sí notó un patrón débil. Por eso «no pasa» se leerá como «no demostrado», y no hay gasto ni operación detrás.

```propuesta
{"id": "LAB-AN1", "mecanismo": "Los inversores ajustan sus carteras poco a poco y miran los mismos altos, bajos y niveles; si es así, la tendencia, lo que siguió a tramos parecidos del mismo activo y su confirmación en 15 minutos dirían hacia dónde va y qué nivel toca primero en las diez sesiones siguientes", "referencia": "Moskowitz, Ooi y Pedersen 2012 (Time series momentum, J. Financial Economics); Lo, Mamaysky y Wang 2000 (Foundations of Technical Analysis, J. Finance)", "informacion": "velas SIP de 79 activos: lectura por pasos, con nota separada para tendencia, tramos parecidos, niveles y 15 minutos", "frecuencia": "diaria", "variantes": 4, "n_esperado": 750, "sigma": 0.1, "efecto_esperado": 0.01}
```

## Corrección del 28 de diciembre, después de ver el resultado

La revisión de Codex encontró que H3 comparaba dos cosas distintas. Lo que pasó se contaba desde el cierre, con huecos incluidos; la probabilidad simulada, en cambio, dejaba fuera los futuros que abrían ya pasado un nivel, porque así se usa en los planes de LAB-PL1. Ahora la simulación también cuenta desde el cierre. Se repite el estudio con los mismos datos y umbrales: solo puede cambiar H3 y la base del paso «qué debería tocar». No es una prueba nueva, y el primer resultado queda en el historial de Git.

Resultado de la repetición: H3 pasa de −0,5 a −0,3 puntos (p de 0,71 a 0,64) y sigue sin pasar. Todo lo demás queda igual. El registro conserva la cifra original, porque lo ya registrado no se reescribe.
