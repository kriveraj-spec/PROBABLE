# LAB-QC1 · Qué comprar: una mezcla de acciones grandes contra el índice (protocolo)

Autor: Claude. Fecha: 28-dic-2026, escrito antes de bajar los datos.

## Por qué

Rivera pidió seguir con el aprendizaje. [LAB-CC1](LAB_CC1_resultados.md) mostró que esperar un buen momento sale peor que comprar ya, así que la pregunta que queda es **qué** comprar. PROBABLE no la ha probado con las características de las empresas: solo con gráficos, industrias y las acciones perdedoras de enero.

## La mezcla

Un cuarto en cada grupo de empresas **grandes**, comprando solamente y ajustando cada mes:

- **baratas** (mucho valor en libros frente al precio),
- **rentables** (mucha ganancia frente a su capital),
- **prudentes** (crecen poco en activos),
- **con impulso** (las que más subieron en doce meses, sin contar el último).

Son los grupos de las carteras 2×3 de Kenneth French, ponderados por tamaño. Regla fija: no se elige ni se ajusta nada con estos datos. Cada grupo descuenta un costo mensual: 0,08 % el de impulso, que cambia mucho, y 0,02 % los otros tres.

## Prueba única

- **Examen:** 1994–2024 en EE. UU., Europa, Japón y Asia-Pacífico sin Japón, un cuarto por región. Empieza después de los artículos de valor e impulso (1992 y 1993). 2025 en adelante sigue sellado.
- **Vara:** rendimiento mensual de la mezcla menos el del mercado de la misma región, en dólares.
- **p:** 5.000 remuestreos por bloques de 12 meses, a una cola. Sin ventaja real aprueba 5,3 % de las veces (3.000 series inventadas); 6,5 % si los meses se parecen un poco entre sí.
- **Pasa** si se cumple todo: p < 0,05; ventaja positiva en 2010–2024; ventaja en al menos tres de las cuatro regiones; y sigue siendo positiva al descontar que la mezcla se mueva más que el mercado (beta).

Se describe sin decidir: EE. UU. 1963–1993, cada grupo por separado, la peor racha contra el índice, la peor caída, cuántas veces gana en uno, tres y cinco años, y el costo doble.

## Qué pasa después

- **Pasa:** se prueba con los fondos que de verdad se pueden comprar y se propone a Rivera una cuenta de práctica. Nada se activa sin su sí.
- **No pasa:** se guarda la lección y no se prueban otras mezclas con estos años.

## Adenda C7

El mecanismo es conocido y publicado, así que la prueba es retrospectiva: los artículos de rentabilidad e inversión son de 2013 y 2015 y ya vieron parte de estos años. Por eso 2010–2024 tiene su propia condición. Se parece a LAB-16 (bajo riesgo) y LAB-SR1 (rotación de sectores) solo en que compara grupos con el mercado; la información es otra: las cuentas de las empresas.

```propuesta
{"id": "LAB-QC1", "mecanismo": "Los inversores pagan de más por empresas que crecen rápido y de menos por las baratas, rentables y prudentes, y tardan en incorporar las buenas noticias; quien aguanta ir distinto al índice cobra esa diferencia", "referencia": "Fama y French 2015 (A five-factor asset pricing model, JFE); Asness, Moskowitz y Pedersen 2013 (Value and Momentum Everywhere, J. Finance); Novy-Marx 2013 (The other side of value, JFE)", "informacion": "cuentas de las empresas (valor en libros, rentabilidad, crecimiento de activos) e impulso de doce meses en empresas grandes de cuatro regiones", "frecuencia": "mensual", "variantes": 1, "n_esperado": 372, "sigma": 0.01, "efecto_esperado": 0.0013}
```
