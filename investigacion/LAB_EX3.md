# LAB-EX3 · ¿se gana su puesto la defensa de tendencia? (1928–2015)

Pre-registro del 23-dic-2026, subido antes de calcular. Sale de LAB-EX1: la defensa (medio SPY si la media 50 está bajo
la 200) costó US$ 930 de media a 3 años en caminos de 2016–2024 y protegió en crisis. Decidirlo con esos mismos años
sería elegir mirando la respuesta, así que se prueba con años que la cuenta no usó. Código: `herramientas/labex3.py`.

- **Datos:** mercado total de EE. UU. de Kenneth French, diario, 1926–2015. No es SPY: el índice no se podía comprar tal
  cual y antes de 1993 no había ETF.
- **Regla:** la de la cuenta, sin cambios (`lab75.pesos_base`, cierres hasta el día anterior). Lo no invertido rinde
  cero, como en la cuenta. Costo: el de SPY por lo que se mueve.
- **La vara justa:** la defensa tiene menos mercado en promedio, así que se compara con **estar siempre invertido en la
  misma proporción media** (y no solo con el 100 %). Si no gana a eso, elegir cuándo bajar no aporta: solo es tener menos.
- **Pasa** si su rendimiento diario medio supera al de la proporción fija con p < 0,05 (bootstrap por bloques de 63
  sesiones, 10.000 réplicas, una cola) y con signo positivo en al menos dos de tres épocas: 1928–1965, 1966–1995,
  1996–2015. La proporción fija es la media de la defensa en cada época.
- **Descriptivo:** contra 100 % invertido en ventanas de 3 años: diferencia final por US$ 12.000, caída máxima y peor 5 %.
- Si no pasa, se propone a Rivera quitarla o dejarla solo como cinturón, diciendo cuánto cuesta. No se prueban otras
  medias ni otros umbrales aquí. No cambia ningún libro.
