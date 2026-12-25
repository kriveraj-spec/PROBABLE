# CX04-E · Permitir que QQQ sustituya a SPY sólo con liderazgo resistente y riesgo bajista comparable

## Diez ideas antes de medir

1. Eliminar las dos mejores sesiones del aspirante y exigir que aún gane.
2. Rotar por número de semanas ganadas en vez de magnitud.
3. Valorar la alternativa por su peor racha mientras SPY retrocede.
4. Exigir al sustituto un historial de recuperación más breve.
5. Penalizar los pares que sólo ganan de noche.
6. Aplicar un veto si un activo contiene casi toda la exposición del otro.
7. Pedir que un índice de igual ponderación apoye el cambio.
8. Girar sólo cuando se contradigan dirección y amplitud.
9. Cobrar por adelantado un mes simulado de rotaciones fallidas.
10. Exigir que las pérdidas al cambiar sean inferiores a las de no cambiar.

Elijo 1 porque la concentración en pocos días destruyó dos resultados.
El segundo investigador objeta con riesgo bajista y el árbitro exige
costes cubiertos. Se mantiene la inversión para evitar el coste de quedarse
fuera que se vio en D.

## Única prueba

Mismos tramos independientes. Añadir QQQ ajustado de Stooq local.
Comprar SPY de inicio. En el primer cierre de cada mes con 63 retornos
anteriores disponibles en ese tramo, usar esos 63 hasta el cierre previo.
Proponente suma log(1+rQQQ)−log(1+rSPY) quitando las dos mayores
diferencias. Debe superar la fricción logarítmica de pasar de SPY a QQQ
y volver. Crítico veta si la raíz de la media de min(r,0)² de QQQ supera
1,25 veces la de SPY usando las 63 sesiones completas. Si supera ambos
filtros mantener QQQ, en otro caso SPY hasta próxima decisión. Sólo
se opera un cambio de posición. QQQ a 3 pb por lado como supuesto
conservador, SPY 1,18. Giros sobre la secuencia de activos, cobro de
compra y venta por separado en cada cambio y también en los extremos.
Estrés doble sobre posiciones fijas. Añadir como diagnóstico QQQ pasivo
y número de cambios. No atribuir a selección una ganancia explicable por
exposición fija. Sin optimizar umbrales.

Continuación de [CX04](CX04.md). Se conservan fuente, cortes independientes,
cierres, costes, efectivo, SPY, giros circulares, estrés y todos los criterios
de descarte. Turno 5 del mismo presupuesto. No hay nueva muestra
independiente. Las rotaciones miden sensibilidad al calendario, sin simular
el proceso de selección de ideas. Sin promoción ni cambio al vivo.

```propuesta
{
  "id": "CX04-E",
  "mecanismo": "Permitir que QQQ sustituya a SPY sólo con liderazgo resistente y riesgo bajista comparable",
  "informacion": "Exceso trimestral sin sus dos mejores días frente a semidesviación bajista y costes de rotación",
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
