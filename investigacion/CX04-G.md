# CX04-G · Permitir abstención y separar los meses activos del mérito de elegir el día de cambio

## Diez ideas antes de medir

1. Retirar el turno obligatorio de F y juzgar los cambios voluntarios.
2. Repartir el presupuesto no usado entre los restantes meses.
3. Asignar cada propuesta a un espejo que la acepta con una semana de retraso.
4. Exigir dos argumentos distintos antes de consumir un cambio.
5. Comprar una segunda opinión pagando su rotación simulada.
6. Bloquear la entrada si el crítico se equivocó sólo en días extremos.
7. Ofrecer al crítico una declaración explícita de incertidumbre.
8. Registrar el desacuerdo entre tres calendarios de cierre.
9. Estimar cuántas decisiones dependen de un mismo máximo de precios.
10. Distinguir récord nuevo de repetición de un trimestre alcista.

Elijo 1 por el predominio de bloques obligatorios en F. Sirve para
falsar el aporte directo de sus decisiones voluntarias. Se conoce que
hubo sólo tres meses voluntarios en juicio. La pregunta se eligió con
esa información. Sin inferencia confirmatoria ni búsqueda de otra ventana.

## Única prueba

Reproducir F idéntica, salvo que al rechazar las dos primeras ocasiones
se permanece en SPY todo el mes. Un único contraste de decisión, turno 7,
alfa 0,05/56. Sustituir sólo la condición de p sobre giros de CX04 por
una p condicional al calendario de meses elegidos. Publicar también los
giros como diagnóstico. Mantener los requisitos comunes, exigir además
al menos 12 meses activos por tramo y ventaja sobre SPY al retirar
el mejor mes. El mínimo de 12 es una barrera de diversidad, sin pretender
que exista potencia suficiente. La prueba ya es inelegible por muestra.
No se hereda la cuota obligatoria ni los controles de descarte de F.

En cada mes activo colocar cinco intervalos consecutivos al azar entre
el segundo cierre inclusive y el penúltimo cierre de salida inclusive,
de forma independiente y uniforme. Mismo número de transiciones. Enumerar
el producto cartesiano hasta 100.000 calendarios. Por encima, 100.000
sorteos con semilla 26107 reiniciada y corrección +1. Conservar empates
a 1e−12 en log riqueza. Sin meses activos, calendario único, p=1.
Exigir resolución suficiente. El contraste describe si el día fue favorable,
condicionado a los meses, no si se supo seleccionar los meses. Esta enmienda
rige desde G y no modifica ninguna cifra ni veredicto anterior.

Continuación de [CX04](CX04.md). Se conservan fuente, cortes independientes,
cierres, costes, efectivo, SPY, giros circulares, estrés y todos los criterios
de descarte. Turno 7 del mismo presupuesto. No hay nueva muestra
independiente. Las rotaciones miden sensibilidad al calendario, sin simular
el proceso de selección de ideas. Sin promoción ni cambio al vivo.

```propuesta
{
  "id": "CX04-G",
  "mecanismo": "Permitir abstención y separar los meses activos del mérito de elegir el día de cambio",
  "informacion": "Calendario condicional de exposición voluntaria de cinco sesiones a QQQ",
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
