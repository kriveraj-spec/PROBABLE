# CX04-D · Consultar meses comparables antes de retirar la exposición de SPY

## Diez ideas antes de medir

1. Buscar meses con los mismos tres signos y consultar el mes siguiente.
2. Votar por mayoría de escenarios de inflación y crecimiento implícitos.
3. Medir la sorpresa de la correlación entre refugios.
4. Llevar dos memorias separadas para oportunidades y daños omitidos.
5. Penalizar la predicción que cambia al quitar un festivo.
6. Usar el tiempo transcurrido desde la última visita al contexto.
7. Reproducir la peor sesión histórica como agente de oposición.
8. Limitar a un voto por bloque de pérdidas consecutivas.
9. Reconocer contextos nuevos por desacuerdo de instrumentos sustitutos.
10. Hacer que cada regla pague su alquiler en unidades de caída evitada.

Elijo 1 para separar parecido de cercanía en el tiempo y hacer auditable
la memoria. LAB-4 ya advierte del escaso número de meses.

## Única prueba

Desde marzo de cada tramo. Al primer cierre de cada mes usar los signos
de la variación del mes previo en SPY, GLD y TLT. Positivo si cierre final
mayor que el último cierre del mes anterior a ese mes. Empate no positivo.
En cada uno de los ocho contextos guardar todos los resultados conocidos
desde marzo de 2016, incluyendo decisiones omitidas. Para un mes de acción,
ahorro = log(primer cierre SPY / último cierre SPY) + 2 log(1−0,000118).
Usar sólo etiquetas de meses anteriores terminados, con independencia de
si se aceptó la propuesta. La cartera se reinicia y la memoria aprendida
se conserva para juicio. Enseñar enero y febrero de 2022 sólo si existen
dos cierres de contexto en el propio tramo (por tanto se excluyen).

Veto si hay al menos tres antecedentes de ese contexto, ahorro mediano
positivo y suma positiva. En ese caso estar en efectivo desde primer cierre
hasta último cierre y volver a SPY. En otro caso continuar SPY. Nunca
cambiar el último día de la serie si ya toca liquidar. Contar consultas
sin tres antecedentes, meses de veto y meses en que aportaron. Comparar
el contexto con el historial únicamente a fecha de decisión.

Continuación de [CX04](CX04.md). Se conservan fuente, cortes independientes,
cierres, costes, efectivo, SPY, giros circulares, estrés y todos los criterios
de descarte. Turno 4 del mismo presupuesto. No hay nueva muestra
independiente. Las rotaciones miden sensibilidad al calendario, sin simular
el proceso de selección de ideas. Sin promoción ni cambio al vivo.

```propuesta
{
  "id": "CX04-D",
  "mecanismo": "Consultar meses comparables antes de retirar la exposición de SPY",
  "informacion": "Signos de mes completo SPY GLD TLT y sus resultados posteriores de primer cierre a último cierre",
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
