# LAB-EX4 · ¿cuánto conviene apostar en cada señal del consejo?

Pre-registro del 23-dic-2026, subido antes de calcular. En LAB-EX1 las señales suman unos US$ 280 en 3 años sobre
US$ 12.000: el tope del consejo es 25 % del capital por señal y las dudas lo recortan más. La pregunta es de tamaño, no
de si las señales funcionan. Código: `herramientas/labex4.py`, opción `labex4`. No cambia el consejo ni ningún libro.

- **Ya visto, se declara:** en LAB-EX1 los tamaños del libro real (más grandes) dieron más que los del consejo. Esta
  prueba no puede contar como evidencia nueva; ordena el riesgo de crecer con reglas fijadas antes.
- **Qué se varía:** todos los tamaños del consejo por 1, 2, 3, 4 y 6, con sus pesos que aprenden. Con y sin defensa.
- **Caminos:** los del examen, 10.000 por combinación, 36 meses, escenarios *general*, *mercado flojo* y *todo mal*,
  ventajas *encogida* y *cero*. Se añade una cuarta, *al revés*: cada señal pierde lo que el consejo espera ganar.
- **Regla para elegir (fijada ahora):** el multiplicador más grande que cumpla, con defensa, las tres:
  1. con ventaja *cero*, en *general*, la mediana final no cae más de 2 % respecto de no usar señales;
  2. con ventaja *al revés*, en *general*, no cae más de 5 %;
  3. la caída máxima del 5 % peor de los caminos no supera la de solo SPY en ninguno de los tres escenarios.
- El resultado es una **propuesta** para Rivera: aplicarla cambia los números de diseño del consejo y se decide aparte.
- No se cobra interés por el dinero prestado; se informa la exposición bruta máxima para que se vea cuánto margen pide.
