# CX04-I · Abstenerse cuando el modelo subestima repetidamente el riesgo y recuperarse en sombra

## Diez ideas antes de medir

1. Suspender el tamaño si se agrupan pérdidas peores que el cuantil previsto.
2. Aprender la escala por separado tras saltos y caídas sostenidas.
3. Comparar el daño de un error grande con el de muchos pequeños.
4. Poner una caducidad a las experiencias de un único episodio extremo.
5. Reducir sólo el riesgo de noche si dominan los saltos.
6. Frenar si el coste de ajustar supera el ahorro esperado por exposición.
7. Simular un segundo pronosticador con precios redondeados y exigir acuerdo.
8. Pedir al crítico que anticipe la pérdida al reentrar.
9. Asignar el tamaño según el peor error entre sectores.
10. Dar una vida media menor a los datos si cambia la cola y no la mediana.

Elijo 1 para aislar el valor de esperar ante errores de calibración. La
mente recordó LAB-17. Proteger no implica superar a SPY.

## Regla congelada

Partir de [H](CX04-H.md) sin cambiar su pronóstico ni su escala.
Para cada retorno t, contar en las diez observaciones consecutivas
terminadas en t−2 los días con −r superior al cuantil que H había
pronosticado para esa fecha. Al llegar a tres o más, pasar a efectivo.
Seguir puntuando los retornos íntegros de SPY durante la espera.
Con menos de tres, volver al tamaño actual de H. Antes de diez casos
válidos, usar H. No usar datos del día de entrada. Recalibrar el peso
pasivo con la misma fórmula, ahora con los tamaños de I.

Todas las condiciones, datos y costes de H. Un turno, alfa 0,05/90.
20.000 sorteos y mínimo 1/20.001. Exigir adicionalmente menor caída
máxima que H y más riqueza neta que H en ambos tramos. Diagnosticar
sesiones que el veto cambia, días en los que se evitó una pérdida
bruta de SPY y rentabilidad relativa frente a H incluyendo reentradas.
Sin p adicional. Un mal resultado desaconseja usar esta regla para
decidir cuándo esperar.

Turno 9 del presupuesto de [CX04](CX04.md). Sin entrenamiento
con el futuro, años ya explorados. Sólo simulación, sin voto en el consejo.

```propuesta
{
  "id": "CX04-I",
  "mecanismo": "Abstenerse cuando el modelo subestima repetidamente el riesgo y recuperarse en sombra",
  "informacion": "Agrupación de excedencias observadas del cuantil diario CX04-H",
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
