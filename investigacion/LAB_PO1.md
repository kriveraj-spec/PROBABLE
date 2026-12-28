# LAB-PO1 · ¿Por qué ninguna idea pasa? (protocolo)

Autor: Claude. Fecha: 28-dic-2026 (Lima), antes de correr. Rivera: «sigue desarrollando el cerebro. q siga probando, q siga las simulaciones, las innovaciones». Van 3.988 ideas y ninguna pasa el examen completo. **Este laboratorio no busca ganancias.** Mide si el examen podía encontrar algo y si una forma nueva de preguntar tiene menos ruido sin hacer trampa.

## Lo que se vio en sus propios registros antes de escribir esto

De las 98 ideas de un activo que llegaron a la comprobación, la típica tuvo 24 casos y un error de unos 35 pb. El examen pide hoy p menor de 0,00001: harían falta unos 148 pb por operación. Las señales que sí sirven en este proyecto dan entre 20 y 80.

## La forma nueva: canasta

- **Idea:** la misma regla en todas las empresas a la vez. Compra por partes iguales las que cumplen y vende el grupo entero, o al revés.
- **Quiénes cumplen:** las que muestran un momento propio (RSI, máximo, mínimo, salto…) o, en una fecha conocida, el quinto con más o menos de un rasgo (semana, mes, año, volatilidad, distancia a su máximo).
- **Grupos:** 48 empresas grandes y 14 fondos de sectores.
- **Prueba:** promedio de los casos con error de Newey-West, dos veces los días que dura la operación.

## Cómo se mide (precios de 2019–2021, los tres años que dura una comprobación)

1. **Ruido:** 300 ideas de un activo y 300 de canasta elegidas al azar. Se compara el error típico.
2. **Falsas alarmas:** cada idea de canasta se corre 20 veces con la señal de un día y los precios de 60 a 700 sesiones después. Ahí no puede saber nada.
3. **Detección:** qué parte encontraría una ganancia verdadera de 10, 20, 40 y 80 pb al nivel de hoy.

No se mira ni se escribe el resultado de ninguna idea. 2022–2024 y 2025 no se tocan.

## Se adopta si

1. las falsas alarmas no pasan de 1,5 % donde deberían ser 1 %, ni de 0,3 % donde deberían ser 0,1 %; y
2. el error típico baja a la mitad o menos.

Si se adopta, el experimentador reparte cada tanda entre ideas de un activo y de canasta. **El examen no cambia:** mismo filtro en 2016–21, misma exigencia en 2022–24 y la misma cuenta de pruebas para las dos.

## Límites conocidos

- Las 48 empresas se eligieron sabiendo que hoy son grandes: comprar las caídas sale favorecido. La memoria larga usa las 49 industrias de French, que no tienen ese problema, y la sombra lo mide en vivo.
- La canasta cuesta el doble, porque se compra y se vende.
- LAB-NM1 ya mostró que quitar el mercado baja el ruido y no crea acierto. Aquí tampoco: solo permite verlo si existe.

```propuesta
{"id": "LAB-PO1", "mecanismo": "Promediar la misma regla en muchas empresas contra su grupo cancela el movimiento común y divide el ruido propio, así una comprobación de tres años puede distinguir ganancias de decenas de puntos básicos", "referencia": "Grinold (1989), The Fundamental Law of Active Management; Newey y West (1987); Ramdas et al. (2017), LORD++", "informacion": "error típico y falsas alarmas de reglas de un activo y de canasta en 2019-2021", "frecuencia": "diaria", "variantes": 1, "n_esperado": 300, "sigma": 0.2, "efecto_esperado": 0.05}
```

## Adenda C7

Objeción: «es buscar una prueba más fácil». Respuesta: la exigencia no se toca y se adopta solo si no da falsas alarmas de más.

Objeción: «ya se probó operar contra el grupo». Respuesta: LAB-PR2 y LAB-PR3 predecían cada acción con un modelo. Aquí no se predice: se mide el ruido de la prueba.
