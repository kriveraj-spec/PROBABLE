# CX04-F · Separar la elección del momento de la mera exposición a QQQ

## Diez ideas antes de medir

1. Asignar un solo bloque mensual de QQQ entre tres oportunidades.
2. Contestar al proponente con el mejor rival pasivo por duración.
3. Dar al crítico derecho a aplazar, nunca a suprimir, un turno.
4. Comparar dos carteras con ventanas complementarias.
5. Pedir pruebas de dos crisis antes de admitir una especialización.
6. Buscar el coste máximo tolerable de rotar por sesión.
7. Obligar a la señal a dejar un activo sin ver durante el aprendizaje.
8. Aplicar la misma voz a un par de sectores defensivos.
9. Enseñar a un jurado a abstenerse tras dos decisiones idénticas.
10. Sustituir el retorno como recompensa por el ahorro de caída máxima.

Elijo 1. E mostró una única estancia en QQQ durante el juicio. Asignar
la misma cuota a la regla y a sus controles aísla la selección de fecha.

## Única prueba

Usar los mismos precios y costes de E. Sólo meses cuyo primer cierre
tenga 63 retornos previos dentro del tramo y al menos 17 sesiones de
calendario. Un bloque de cinco intervalos cierre a cierre en QQQ por
mes. SPY el resto. Evaluar en orden los cierres segundo y séptimo con
el argumento y veto de E, calculados sólo hasta la víspera. Tomar el
primero aceptado. Si ninguno pasa, ocupar el bloque del duodécimo
cierre por obligación experimental. Siempre regresar a SPY al quinto
cierre posterior. La regla no mira las oportunidades futuras.

Además de los criterios comunes, exigir en ambos tramos superar un
calendario fijo de segundo cierre y la mediana de 10.000 calendarios
con elección uniforme independiente entre los tres bloques cada mes
(NumPy default_rng 261 reiniciado por tramo). Son controles de descarte,
sin p adicionales. Misma cantidad de transiciones y de sesiones en QQQ.
Informar cuántas veces se usó cada bloque y qué queda al excluir el mejor
mes de exceso logarítmico. Exigir también que siga ganando a SPY sin ese
mes en ambos tramos.

Continuación de [CX04](CX04.md). Se conservan fuente, cortes independientes,
cierres, costes, efectivo, SPY, giros circulares, estrés y todos los criterios
de descarte. Turno 6 del mismo presupuesto. No hay nueva muestra
independiente. Las rotaciones miden sensibilidad al calendario, sin simular
el proceso de selección de ideas. Sin promoción ni cambio al vivo.

```propuesta
{
  "id": "CX04-F",
  "mecanismo": "Separar la elección del momento de la mera exposición a QQQ",
  "informacion": "Asignación secuencial de una cuota de cinco sesiones mensuales con exposición y rotación emparejadas",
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
