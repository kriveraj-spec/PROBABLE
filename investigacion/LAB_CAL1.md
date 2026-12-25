# LAB-CAL1 · ¿La certeza de la mente es honesta? (protocolo)

Escrito el 25-dic-2026, antes de correr. El consejo dice cosas como «95 % de que la ventaja sea real» y «espero +26 pb», y con
eso decide cuánto apostar en su libro ficticio. Nadie midió si esas frases se cumplen. Aquí se mide, con años viejos.

## Cómo se mide

Se repite lo que hace la mente, pero parado en el pasado. Cada ventana tiene tres tramos seguidos: **6 años para elegir, 3 años
para comprobar y 3 años de futuro**. Con la comprobación se calcula la certeza y lo esperado con la misma cuenta de
`consejo.pesar` (previa de 20 pb), y el futuro dice si se cumplió. Son 11 ventanas: la primera elige desde 1994 y la última
desde 2004. Todo termina en 2015: **no se toca nada de 2016 en adelante**.

- Datos: los de LAB-ML1 (industrias y mercado de Kenneth French, bono a 10 años del Tesoro, fechas oficiales).
- Reglas: 12 activos (`REPRESENTANTES`), los eventos con fecha conocida en esos años, desfase, duración y modo de la gramática del
  experimentador, y tres filtros (ninguno, tendencia arriba, tendencia abajo).
- Ventaja de una regla en un tramo: su media neta de costos menos la de la misma regla en días cualquiera del tramo (si esa base es
  negativa, se resta cero). Error: desvío entre raíz de n. Mínimo 18 casos para elegir y 9 en los otros tramos.

Dos maneras de llegar al consejo, y cada una tiene su veredicto:

- **Una idea:** la regla no se eligió entre muchas; solo pasó su comprobación (p < 0,05). Se parece a una señal con hipótesis
  propia, como el rebalanceo.
- **Mil ideas:** además ganó en las dos mitades del tramo de elegir, con p < 0,01 y 3 puntos más de acierto que en días
  cualquiera, y de cada causa y ventana queda solo la que más pesa. Se parece a lo que trae el experimentador.

Solo cuentan las que votarían (certeza de 80 % o más).

## La vara

La certeza habla de la ventaja verdadera, que no se ve; en el futuro se ve la ventaja con ruido. Por eso se compara con la
probabilidad **de que la media futura salga positiva** según la misma cuenta, sumando el ruido de esos tres años.

Cada causa y ventana vale 1 caso (promedio de sus reglas). El intervalo del 95 % agrupa por causa, porque las ventanas se solapan
y las reglas de un mismo evento se parecen. Las causas juntan eventos vecinos: cambio de mes, opciones, feriados.

- **Exagera:** el intervalo queda entero bajo cero en los aciertos o en los puntos básicos.
- **Se queda corta:** queda entero sobre cero en los dos.
- **No se nota diferencia:** lo demás. No es prueba de que sea honesta; el ancho del intervalo dice cuánto podría fallar.

## Qué cambia

- La mente dirá este resultado cuando hable de su certeza, salga como salga.
- Si exagera en «una idea», se busca una previa mejor entre 2,5, 5, 10, 15 y 20 pb con las ventanas que empiezan de 1994 a 1998
  (su futuro termina en 2009) y se comprueba en las que empiezan de 2001 a 2004 (su futuro empieza en 2010). Solo si mejora
  también ahí se le **propone** a Rivera. Este trabajo no cambia pesos, votos ni tamaños.
- Si se queda corta, no se sube nada.

## Lo que ya se sabe

LAB-ML1 y LAB-RT1 ya miraron estos años: el empleo y la Fed ganan ahí. Por eso el informe repite la cuenta sin esas dos causas,
solo como dato. Las señales reales del consejo además pasaron otras pruebas; esto mide la cuenta, no a cada señal.
