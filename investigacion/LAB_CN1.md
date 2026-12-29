# LAB-CN1 · Juntar todas las ideas débiles en una sola decisión (protocolo)

Autor: Claude. Fecha: 29-dic-2026 (Lima), antes de correr con datos reales. Rivera: «que funcione bien su indagación y toma de decisiones principalmente».

**Por qué:** de más de 3.700 ideas ninguna pasa sola. En [LAB-WF1](LAB_WF1_resultados.md), lo que su filtro elige gana 8,3 pb más que lo que descarta, pero el costo se paga en cada operación. Si muchas ideas débiles dicen lo mismo, juntas pueden distinguir más, y las contrarias se cancelan sin pagar costo.

## Regla

1. 1.500 ideas de canasta al azar sobre las 49 industrias, 1994–2024, sin elegir ninguna a mano.
2. Cada año, cada idea pesa según qué tan claro ganó o perdió en los seis años anteriores (media dividida por su error, sin costos). Si perdió, cuenta al revés.
3. Cada día se suma lo que dicen las ideas activas y se ordenan las industrias. El objetivo es comprar las mejor vistas y vender las peor vistas, según su puesto: 100 % comprado y 100 % vendido.
4. La cartera avanza cada día una quinta parte hacia el objetivo y paga costo solo por lo que cambia.
5. Entra al cierre con lo sabido un cierre antes, igual que las demás pruebas.

## Pasa si

- gana después de costos en 2000–2024 (p < 0,05, por meses);
- es positiva en 2000–2011 y en 2012–2024; y
- en 48 mercados inventados sale p < 0,05 antes de costos en 12,5 % o menos.

Una sola corrida decide. No se cambian el paso, los seis años ni las ideas después de verla.

## Si pasa

Entra como una pieza más a escuchar, sin voto, y se anota en vivo desde ese día. No abre ninguna orden. Si no pasa, las ideas siguen juzgándose de a una.

## Límites conocidos

- Las industrias de la universidad de Dartmouth no se compran tal cual, y en 2000 operar costaba más que hoy.
- LAB-WF1 ya miró estos años con otras ideas.
- El paso de una quinta parte se eligió mirando solo mercados inventados, donde la primera versión cambiaba 133 % de la cartera por día.

```propuesta
{"id": "LAB-CN1", "mecanismo": "Muchas señales débiles y poco parecidas se refuerzan al sumarlas, y las contrarias se cancelan antes de pagar el costo, que se paga una sola vez", "referencia": "Rapach, Strauss y Zhou (2010), Out-of-Sample Equity Premium Prediction: Combination Forecasts; DeMiguel et al. (2020), A Transaction-Cost Perspective on the Multitude of Firm Characteristics; Gârleanu y Pedersen (2013)", "informacion": "opinion conjunta de 1500 reglas de canasta sobre 49 industrias, pesos con los seis anos anteriores, cartera diaria larga y corta, 2000-2024", "frecuencia": "diaria", "variantes": 1, "n_esperado": 300, "sigma": 0.02, "efecto_esperado": 0.004}
```

## Adenda C7

Objeción: «LAB-9 ya juntó señales con aprendizaje automático y dejó de servir desde 2010». Respuesta: LAB-9 decidía cuánto tener de 16 mercados con sus tendencias. Aquí se comparan industrias entre sí con reglas de días, y 2012–2024 tiene que ser positivo por separado. Otra: «L16 dice que promediar señales parecidas diluye». Por eso se mide el resultado de la suma y no se supone.

## Adenda 1 · dos correcciones a la medida (29-dic-2026, después de la primera corrida)

La primera corrida dio −0,7 % al año antes de costos y −3,1 % después: no pasa. La revisión de Codex encontró dos fallas y se repite todo con las mismas reglas y límites:

- la opinión de un día solo contaba las operaciones que ya tenían salida en los datos, así que miraba si la industria seguiría teniendo precio;
- los mercados inventados usaban 300 ideas y 12 industrias, y la prueba real 1.500 y 49. Ahora son iguales.

Vale la corrida nueva, salga lo que salga.
