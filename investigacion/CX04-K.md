# CX04-K · Escoger tamaño con una memoria de cinco carteras que aprenden aunque se haya esperado

## Diez ideas antes de medir

1. Comparar cinco tamaños con pérdidas y costes observados en cada contexto.
2. Estimar cuánto tarda en compensarse la venta al volver a entrar.
3. Penalizar el consejo cuando el riesgo previsto sube después de la caída.
4. Mantener una reserva independiente para errores simultáneos en varios activos.
5. Clasificar como no resuelta la elección entre tamaños de coste indistinguible.
6. Auditar el tamaño elegido contra un asesor que sólo cambia el día de cobro.
7. Comparar modelos que olvidan por tiempo con otros que olvidan por episodios.
8. Recordar si el dolor proviene de una sesión extrema o de muchas pequeñas.
9. Hacer que una caída simulada active una segunda opinión en vez de una venta.
10. Favorecer el tamaño más barato si los escenarios de riesgo discrepan.

Elijo 1 para que la cartera pueda decidir esperar y también observar el coste
de esa espera. Aprender sin operar evita dejar de recibir ejemplos cuando
la política se vuelve conservadora.

## Regla congelada

Usar H con sus fechas, pronóstico q, datos, calibración, costes y controles.
En cada sesión t clasificar el q ya conocido en tres grupos, hasta 1 %,
más de 1 hasta 2 % y más de 2 %. El proponente es el tamaño de H.
El crítico simula cinco carteras de peso diario constante 0, 25, 50, 75 y
100 %. Se inician en 2016 y se sigue puntuando incluso en efectivo.
Rentabilidad diaria de cada sombra = cambio de riqueza neta con deriva
y rebalanceo a ese peso, sin liquidación terminal en el aprendizaje.
Se observa aunque se eligiera otro tamaño. Utilidad por día = logaritmo
del factor neto menos dos veces la pérdida simple que exceda el 1 %,
o sin penalización si no se excede. El número dos es un supuesto de
aversión, no un parámetro ajustado.

Para decidir en t, recuperar las últimas 126 observaciones como máximo
del mismo grupo, sólo hasta t−2 inclusive. No usar días sin q. Con menos
de 20, usar H. En otro caso promediar la utilidad por tamaño y restar
1,18 pb por la distancia absoluta al peso objetivo anterior (antes del
primer objetivo, cero). Elegir la mayor puntuación, empate al menor
tamaño. La memoria y el objetivo previo continúan entre tramos, pero
la cartera evaluada vuelve a comenzar en efectivo y paga sus costes.
La penalización de preferencia del crítico no se deduce de la riqueza.
No usar la decisión de hoy para modificar retroactivamente la de ayer.

Un contraste de juicio. Umbral 0,05/132, resolución 1/20.001. Conservar
todos los criterios de H e informar por grupo días, tamaño medio, esperas
y pérdidas brutas evitadas al esperar. Comparar con H descriptivamente
en las mismas fechas, sin elegir entre políticas. No optimizar la utilidad.

Turno 11 del presupuesto de [CX04](CX04.md). Sin entrenamiento
con el futuro, años ya explorados. Sólo simulación, sin voto en el consejo.

```propuesta
{
  "id": "CX04-K",
  "mecanismo": "Escoger tamaño con una memoria de cinco carteras que aprenden aunque se haya esperado",
  "informacion": "Resultado alternativo de cinco tamaños constantes agrupados por riesgo previo de H",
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
