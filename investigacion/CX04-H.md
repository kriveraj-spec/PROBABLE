# CX04-H · Aprender cuánto SPY mantener con un presupuesto diario de pérdida

## Diez ideas antes de medir

1. Calibrar con los errores recientes el tamaño para un presupuesto de pérdida.
2. Distinguir saltos nocturnos de caídas graduales.
3. Esperar si coinciden riesgo alto y dispersión entre modelos.
4. Reducir la exposición sólo si sube la frecuencia de sorpresas negativas.
5. Permitir reentrada al vencer la última alerta de cola.
6. Estimar el coste de protección en días de recuperación perdidos.
7. Mantener una reserva que se libera cuando el riesgo se estabiliza.
8. Simular el fallo simultáneo de dos refugios antes de elegir tamaño.
9. Penalizar las salidas que se revierten en una sesión.
10. Comparar el tamaño sugerido con el de un inversor que ignora el calendario.

Elijo 1. Un pronóstico de riesgo puede mejorar sin ayudar a ganar más.
La separación entre tamaño y fecha permite detectarlo.

## Regla congelada

SPY ajustado de Stooq local, calendario NYSE, enero de 2016 a diciembre
de 2024. Retorno simple r[t] del cierre t−1 al cierre t. Para esa
exposición decidir con información hasta t−2 y ejecutar en t−1.
Escala s[t] = raíz del promedio de los 20 r² hasta t−2 inclusive.
Cada día observar incluso cuando se esperó la pérdida normalizada
−r[t]/s[t]. Cuantil 90 lineal de las últimas 126 observaciones
normalizadas ya conocidas (hasta t−2), mínimo 63 válidas. Riesgo
de pérdida q[t] = máximo entre cero y ese cuantil por s[t]. Fracción
objetivo entre 0, 25, 50, 75 y 100 %, la mayor con fracción × q ≤ 1 %.
Sin escala válida o sin historial, esperar y excluir calentamiento del
marcador. Objetivo probabilístico, no límite garantizado de pérdidas.

## Comparaciones y descarte para H y siguientes salvo enmienda previa

Las primeras 63 decisiones válidas de 2016 sirven para calibrar y quedan
fuera de las comparaciones. Referencia pasiva inicial = desviación típica
de r por fracción (serie de productos) dividida por la de r de esas 63
decisiones, acotada a [0,1]. Mantener esa compra inicial sin ajustar
por deriva. Igualación aproximada de riesgo en calibración, informar
volatilidad efectiva. Omitir también la sesión siguiente para conocer
la calibración antes de entrar. Diseño restante hasta 2021. Juicio nuevo
capital desde primer cierre de 2022 hasta último de 2024, sin retorno
que cruce diciembre. La memoria sigue aprendiendo en orden cronológico.

Coste de SPY 1,18 pb por lado, incluido inicio y liquidación. Reajustar
cada cierre a la fracción tras costes, cobrando sólo lo negociado después
de la deriva de la cartera. Efectivo al 0 %, sin deuda ni cortos.
Comparar rentabilidad acumulada neta, caída máxima de cierre, volatilidad
anualizada y peor día contra mantener SPY, referencia pasiva y no operar.
Informar decisiones por tamaño, frecuencia de pérdida >1 %, peores 5 %
de días y tasa de excedencia del cuantil a exposición completa.

Azar = 20.000 calendarios de los mismos tamaños girados circularmente
dentro de cada año por separado, desplazamientos uniformes independientes
con default_rng(26100+k) reiniciado por tramo, en orden de año y luego
sorteo. Recalcular costes y deriva. p unilateral = (1 + número que alcanza
la riqueza de la regla, tolerancia log 1e−12) / 20.001. Resolución
1/20.001 inferior a 0,05/72. Comprobar también el número de calendarios
distintos posibles. Control descriptivo de fecha sujeto a estacionariedad.

Exigir en ambos tramos ganar a SPY, al pasivo y a cero, menor caída máxima
que SPY, seguir ganando a SPY al duplicar costes y al excluir del cómputo
los cinco mejores excesos log diarios. Exigir en juicio p < 0,05/(k(k+1))
sin reiniciar la familia. Calcular p de diseño como diagnóstico. Sin ajuste
de umbrales. Por separado anotar si reduce la incidencia de pérdidas
diarias mayores de 1 % frente a SPY y frente al pasivo.

Turno 8 del presupuesto de [CX04](CX04.md). Sin entrenamiento
con el futuro, años ya explorados. Sólo simulación, sin voto en el consejo.

```propuesta
{
  "id": "CX04-H",
  "mecanismo": "Aprender cuánto SPY mantener con un presupuesto diario de pérdida",
  "informacion": "Cuantil de pérdidas normalizadas conocidas con dos cierres de separación y comparación pasiva equiparada en calibración",
  "referencia": "investigacion/CX04.md",
  "frecuencia": "diaria",
  "variantes": 1,
  "n_esperado": 1000,
  "sigma": 0.01,
  "efecto_esperado": 0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». La consulta de memoria
no aportó una expectativa fundada. Se prueba por encargo para aprender
y descartar. El tamaño y la escala de C7 son sólo supuestos de planificación.
