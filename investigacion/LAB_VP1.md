# LAB-VP1 · Poner menos cuando el mercado está revuelto (protocolo)

Autor: Claude. Fecha: 28-dic-2026 (Lima), antes de correr. Rivera: «que funcione bien su indagación y toma de decisiones». Sale de la lección L-VL2: una crisis pone casi todo el ruido. **Mide el método, no qué idea gana.**

## El cambio

Hoy cada caso de una canasta cuenta igual y se apostaría lo mismo. Aquí cada caso lleva un tamaño: lo normal dividido por lo revuelto que está el grupo.

- **Revuelto:** cuánto se separan entre sí los miembros en las últimas 20 sesiones, dividido por la mediana de los tres años anteriores.
- Solo usa lo sabido la sesión anterior a la entrada. El tamaño va de un tercio a tres veces.
- Sirve para las dos cosas: indagar con menos ruido y decidir cuánto poner.

## Cómo se mide

300 canastas sorteadas, las mismas en cuatro tramos de industrias: 2004–09 y 2016–21, que traen una crisis, y 2010–12 y 2022–24, más tranquilos. En cada una se compara qué tan clara se ve una misma ganancia con tamaño y sin él, en dos supuestos: que gane igual siempre, o que gane más cuando está revuelto, que perjudica a esta idea. Falsas alarmas: 5 corridas por canasta y tramo con los precios de 60 a 700 sesiones después.

## Se adopta si

1. en los dos tramos con crisis, la ganancia se ve 10 % más clara o más, con los dos supuestos (mediana);
2. en los dos tranquilos no se ve más de 2 % peor; y
3. las falsas alarmas no pasan de 1,5 % bajo 0,01 ni de 0,3 % bajo 0,001.

Una sola prueba. No se cambian la ventana, los topes ni los límites después de ver el resultado. Si se adopta, las canastas nuevas se juzgan con ese tamaño, con la misma cuenta LORD++. Lo ya probado no se vuelve a probar.

```propuesta
{"id": "LAB-VP1", "mecanismo": "El ruido de cada caso crece con lo revuelto del grupo; poner menos en esos días reparte el riesgo parejo y deja ver ganancias menores con los mismos años", "referencia": "Moreira y Muir (2017), Volatility-Managed Portfolios; Barroso y Santa-Clara (2015), Momentum Has Its Moments", "informacion": "claridad y falsas alarmas de canastas de industrias con tamaño según la dispersión reciente del grupo, 2004-2024", "frecuencia": "diaria", "variantes": 1, "n_esperado": 300, "sigma": 0.2, "efecto_esperado": 0.05}
```

## Adenda C7

Objeción: «LAB-16 y LAB-17 ya mostraron que la volatilidad no sirve para ganar». Respuesta: ahí se cambiaba cuánto índice tener para ganar más. Aquí no se busca ganancia: se mide si el examen ve mejor.
