# LAB-VL2 · La vía larga, solo con canastas (protocolo)

Autor: Claude. Fecha: 28-dic-2026 (Lima), antes de correr y **después de ver [LAB-VL1](LAB_VL1_resultados.md)**.

## Por qué otra prueba

LAB-VL1 no se adoptó: pedía bajar el error al 65 % en las dos formas. Las canastas llegaron a 57 %; las ideas de un activo, a 76 %. Quedarse ahora solo con las canastas sería cambiar la regla con el resultado a la vista. Por eso se vuelve a medir con ideas nuevas y otros años.

## La prueba

Solo canastas. 300 ideas sorteadas con otra semilla, en dos tramos:

- **2016–24** contra 2022–24, los años donde se usaría.
- **2004–12** contra 2010–12, años que LAB-VL1 no miró.

## Se adopta si en los dos tramos

1. las falsas alarmas con nueve años no pasan de 1,5 % bajo 0,01 ni de 0,3 % bajo 0,001; y
2. el error típico baja al 65 % o menos.

Es la última prueba de esta idea. Si falla en uno de los tramos, se cierra. Si se adopta, las ideas de un activo siguen como hoy y las canastas que elige sola van por la vía larga: se buscan en 1994–2015 y se comprueban una vez en 2016–24, con la misma cuenta LORD++. Las que pida Rivera van por el camino de siempre. Lo demás es igual que en [LAB-VL1](LAB_VL1.md).

```propuesta
{"id": "LAB-VL2", "mecanismo": "En una canasta el error viene de muchos casos repartidos en el tiempo, así que baja con la raíz de los años; en un activo solo, una crisis dentro de la ventana lo sube", "referencia": "Harvey, Liu y Zhu (2016), … and the Cross-Section of Expected Returns; Ramdas et al. (2017), LORD++", "informacion": "error típico y falsas alarmas de canastas de industrias comprobadas en nueve años frente a tres, 2004-2012 y 2016-2024", "frecuencia": "diaria", "variantes": 1, "n_esperado": 300, "sigma": 0.2, "efecto_esperado": 0.05}
```

## Adenda C7

Objeción: «es repetir hasta que salga». Respuesta: usa ideas nuevas y años nuevos, exige lo mismo en los dos tramos y es la última.

## Adenda 1 · mismas ideas en los dos tramos (28-dic-2026, antes de repetir)

Codex encontró un error de medida al revisar el PR 319: la primera corrida saltaba las ideas con pocos casos en tres años, pero las aceptaba en nueve. Comparaba grupos distintos de ideas. Ahora solo entran las que tienen casos suficientes en los dos tramos, y se miden esas mismas. Semilla, número de ideas y límites no cambian. El resultado que vale es el de esta repetición, salga lo que salga.
