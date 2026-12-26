# CX04-C · Recordar si salir de SPY evitó pérdidas en episodios completos

## Diez ideas antes de medir

1. Jurado de los cinco episodios previos de A, incluso los ignorados.
2. Invalidar la señal si un único día explica sus ganancias.
3. Exigir que dos carteras independientes confirmen el ahorro.
4. Dar más peso a la peor oportunidad de rebote perdida.
5. Separar la experiencia de meses con y sin festivo.
6. Medir tiempo hasta recuperar el coste de un veto.
7. Cobrar al pronosticador el coste de cambiar de opinión.
8. Recordar por separado caídas lentas y saltos nocturnos.
9. Simular un asesor que llega siempre una sesión tarde.
10. Jubilar los recuerdos posteriores a un cambio de correlación.

Elijo 1 para saber si aprender de acciones omitidas evita vetos dañinos.

## Única prueba

Cada racha contigua de salidas propuestas por A es un episodio. Si
comienza en el cierre i y termina al volver en j, su ahorro logarítmico
es log(SPY_i/SPY_j) + 2 log(1−0,000118). Calificar también los vetos
ignorados. Sólo se conoce al cierre j y puede usarse desde j+1. Sin
historial al comenzar cada tramo. Al inicio de cada racha, ir a efectivo
durante toda ella sólo si hay cinco episodios completos anteriores, al
menos tres ahorros positivos y suma positiva. Revaluar en la próxima
racha. Mientras tanto SPY. El estrés doble recarga costes sin cambiar
las decisiones, como en A. Informar número de episodios, aceptados,
ignorados y pérdidas evitadas. Sin cambiar ventana o umbral después.

Continuación de [CX04](CX04.md). Se conservan fuente, cortes independientes,
cierres, costes, efectivo, SPY, giros circulares, estrés y todos los criterios
de descarte. Turno 3 del mismo presupuesto. No hay nueva muestra
independiente. Las rotaciones miden sensibilidad al calendario, sin simular
el proceso de selección de ideas. Sin promoción ni cambio al vivo.

```propuesta
{
  "id": "CX04-C",
  "mecanismo": "Recordar si salir de SPY evitó pérdidas en episodios completos",
  "informacion": "Beneficio relativo de los cinco últimos vetos de A cerrados en sombra",
  "referencia": "investigacion/CX04.md",
  "frecuencia": "diaria",
  "variantes": 1,
  "n_esperado": 30,
  "sigma": 0.01,
  "efecto_esperado": 0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». No hay estimación
fundada. El escenario de potencia es ilustrativo. Prueba de falsación por
encargo, con presupuesto explícito y sin derecho a voto.
