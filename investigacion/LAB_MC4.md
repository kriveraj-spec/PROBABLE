# LAB-MC4 · más dinero y dinero prestado, ¿cuándo conviene? (protocolo)

Autor: Claude. Fecha: 2026-12-29. Escrito y subido antes de correr.

Rivera (28-dic, 20:39 de Lima): «tiene que seguir aprendiendo y mejorando PROBABLE, para que sea más certero, meterle mayor cantidad de dinero, más ganancias, más apalancamiento». Esto mide, solo en simulación, qué pasa con las mismas cuentas de LAB-MC1 y LAB-MC2 cuando ponen más.

## Los cuatro tamaños

- **1x:** solo el dinero propio. **2x y 3x:** cada operación el doble o el triple de grande, desde el primer día.
- **Escalera:** empieza en 1x. Sube a 2x si las 120 sesiones anteriores ganan tras costos con un estadístico t de 1 o más, y a 3x con 2 o más. Si deja de ganar, baja. Decide antes de cada sesión.

Los costos crecen igual que el tamaño. El dinero prestado paga 8 % al año. Todo se reinvierte. Si a una cuenta le queda menos del 10 % de lo que puso, quebró: se cierra y no vuelve.

## La prueba

En cada mundo (bolsa, coins, otros mercados), una sola cuenta reparte su dinero entre las elegidas cada 20 sesiones, con las fechas de examen ya fijadas. Se mide cuánto crece por sesión, en logaritmo, que castiga las caídas grandes.

- **H1:** la escalera gana dinero.
- **H2:** la escalera crece más que quedarse en 1x.

Bootstrap por bloques de 5 sesiones, unilateral. Pasa un mundo si cumple las dos al 1,67 % (son tres mundos). Se anota la p mayor del mejor mundo. Lo demás es descriptivo: cuántas cuentas ganan, cuántas quiebran y con cuánto termina la del medio. No se prueban otros umbrales ni ventanas.

## Lo que ya se sabe que está torcido

- Las cuentas elegidas no pasaron sus pruebas, y estos años ya se miraron. Prestar no crea ventaja: multiplica la que haya, también si es negativa. Lo esperable es que 2x y 3x empeoren a casi todas.
- Se mira cada cuenta al cierre. Dentro del día la caída pudo ser mayor y un bróker cerraría antes: las quiebras reales serían más.
- Alpaca no presta para coins y deja dormir posiciones de acciones con 2x como mucho. El 3x y el de coins son solo para comparar.
- El préstamo se cobra también por lo que se cierra el mismo día, que en la práctica no paga. Es poco.

## Adenda C7

```propuesta
{"id": "LAB-MC4", "mecanismo": "Si lo que gana una cuenta dura, subir el tamaño solo después de que gane pone más dinero cuando la ventaja existe y menos cuando no; si es suerte, la escalera sube justo antes de que se acabe", "referencia": "Kelly 1956 (A New Interpretation of Information Rate); Thorp 2006 (The Kelly Criterion in Blackjack, Sports Betting and the Stock Market)", "informacion": "tamaño 1x, 2x, 3x y escalera según las 120 sesiones anteriores, con préstamo y quiebra, en las cuentas elegidas cada 20 sesiones de LAB-MC1 y LAB-MC2", "frecuencia": "diaria", "variantes": 3, "n_esperado": 750, "sigma": 0.004, "efecto_esperado": 0.0005}
```
