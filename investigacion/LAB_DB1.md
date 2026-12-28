# LAB-DB1 · ¿Puede PROBABLE dibujar cómo seguirá el gráfico y aprender de cada fallo? (protocolo)

Escrito el 28 de diciembre de 2026, antes de ver ningún resultado con precios reales. Pedido de Rivera (28-dic, 7:22 de Lima): que PROBABLE tenga «su modelo predictivo de como riia los graficos», que compare «respecto a cierto porcentaje como se mueve», «y cuando no se mueva asi o parecido analizar q fallo y seguir asi muchisimas veces, como q el creara las distintas posibilidades para luego comparar».

## Qué es nuevo

LAB-PV1 preguntó qué precios se tocarán; LAB-53 simula caminos y solo califica dónde terminan. Aquí se juzga **la forma entera del recorrido**, vela a vela, se le pone causa a cada fallo y se prueba si corregirse con esos fallos mejora el siguiente dibujo.

## Cómo dibuja

- 79 activos, velas SIP de 15 minutos, 2016–2024. 2025 en adelante sigue sellado. Solo sesiones enteras.
- **Sesión siguiente:** las 26 velas siguientes, vistas a las 10:30, 12:30, 14:30 y 16:00 de Nueva York. **Semana siguiente:** cinco sesiones, cuatro puntos por sesión, vistas al cierre.
- Los recorridos se miden en «movimientos normales» del activo para ese plazo, ya corregidos por lo agitado que va hoy.
- 12 dibujos típicos (k-medias de recorridos reales y sus espejos, solo hasta 2019). Prever es repartir probabilidad entre los 12.

## Quién opina

1. Bases, que no miran el dibujo: `frecuencia` (qué salió siempre, por hora y activo) y `riesgo` (red que solo ve agitación y volumen).
2. Formas que sí lo miran: `lineal` y `red` (51 rasgos: últimas 26 velas, 120 días, velas, volumen, SPY, los demás activos y calendario), `parecidos` (los 500 gráficos pasados más parecidos) y `mezcla`.
3. `aprendiz`: junta a todos y, cuando se conoce cada resultado, corrige cuatro perillas: confianza en cada experto, dibujos que salen más, y tamaño y rumbo de cada activo.

Aprende en 2016–2019. En 2020–2021 elige una base, una forma, el freno de cada red y una de 12 maneras de corregirse. Vuelve a aprender hasta 2021 y **se juzga una vez en 2022–2024**.

## Cómo se mide

- **Error:** la sorpresa, −log de la probabilidad que le dio al dibujo que ocurrió.
- **Parecido:** porcentaje de velas que quedaron a medio movimiento normal o menos del dibujo. Acierto si llega a 70 %. Es para entenderlo, y siempre junto a un dibujo al azar y una línea quieta, porque una línea quieta ya se parece bastante.
- **Qué falló:** se repite el examen sabiendo de antemano una sola cosa (la noche, el mercado, el tamaño o el rumbo). La causa es la que más baja el error; si ninguna baja 30 %, fue algo propio.

## Pruebas

- **H1:** a una sesión, la forma elegida se sorprende menos que la mejor base.
- **H2:** lo mismo a una semana.
- **H3:** a una sesión, el aprendiz que se corrige se sorprende menos que el mismo aprendiz congelado en 2021, sin correcciones.
- **H4:** a una sesión, seguir el rumbo medio del dibujo gana más que comprar siempre. Es dirección disfrazada; se espera que no pase.

Cada sesión vale una observación. Bootstrap por bloques circulares de 10 sesiones, semilla 81228, unilateral, Holm sobre 4 al 5 %. H1 a H3 deben superar un margen de 0,2 %. No se cambian rasgos, dibujos ni umbrales después de mirar.

El margen sale de ensayos con precios inventados al azar, antes de tocar datos reales: sin nada que leer en el gráfico, la forma elegida ya mejoraba 0,03 % con p menor de 0,01, y corregirse, hasta 0,08 % (0,27 % en una versión anterior).

## Adopción (sin órdenes, en un PR que revisa Rivera)

- H1, H2 o H3 pasan con 1 % o más: esa parte entra como lectura del gráfico.
- Pase o no, PROBABLE puede dibujar cada día, anotarlo antes y calificarse, como práctica y sin voto en el consejo. Si H1 no pasa, debe decir que sus probabilidades salen de lo que suele ocurrir y no de haber leído el dibujo.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: la σ de 0,1 es prudente. En los ensayos con precios al azar, una mejora diez veces menor que el 1 % exigido ya salía con p menor de 0,01 antes de poner el margen. No hay gasto ni operación detrás, y un «no pasa» se leerá como «no demostrado».

Objeción: «2022–2024 ya se miró muchas veces». Respuesta: nunca con la forma entera del recorrido, y todo se elige en 2020–2021. La práctica diaria lo confirma o lo desmiente.

```propuesta
{"id": "LAB-DB1", "mecanismo": "La volatilidad se agrupa y los gráficos de activos que siguen al mercado comparten recorrido; si las prisas se absorben en horas, la forma de lo que viene dependería de la forma de lo que pasó", "referencia": "Lo, Mamaysky y Wang 2000 (Foundations of Technical Analysis, J. Finance); Herbster y Warmuth 1998 (Tracking the best expert, Machine Learning)", "informacion": "velas SIP de 15 minutos de 79 activos: forma entera del recorrido a una sesión y a una semana", "frecuencia": "intradía", "variantes": 4, "n_esperado": 740, "sigma": 0.1, "efecto_esperado": 0.01}
```
