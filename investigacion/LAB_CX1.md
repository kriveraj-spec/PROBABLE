# LAB-CX1 · ¿Avisa algo que acciones y bonos caigan juntos? 1962–2015

Escrito el 25 de diciembre de 2026, antes de bajar los datos. Desarrolla la idea central del PR 261 de Codex (CX04). Allí, salir de SPY cuando los refugios caen juntos protegió en 2022–24 y costó en 2016–21. Nueve años traen un solo mercado de ese tipo. Los años setenta, 1987, 1994 y 2008 no se han mirado con esta regla.

## Pregunta

Cuando acciones y bonos vienen perdiendo a la vez, ¿las sesiones siguientes son peores que otras?

**Mecanismo:** si suben los rendimientos por inflación, los bonos dejan de amortiguar y quien mide su riesgo tiene que vender ambos. Puede durar días. En contra: es una regla de tendencia corta, y ese tipo de regla ya falló (L4).

## Reglas

Se decide con cierres hasta la víspera de la operación, igual que en CX04. Sin parámetros buscados: 20 sesiones y correlación mayor que cero vienen de Codex.

- **H1 (sin oro):** acciones y bono a 10 años pierden en 20 sesiones y la correlación de sus 20 retornos es positiva. Se pasa a letras del Tesoro. En otro caso, acciones.
- **H2 (copia de CX04-B):** pierden acciones, bono y oro, y la correlación entre oro y bono es positiva. Antes de 2004 no hay fondo de oro, así que se usan las mineras de oro de Kenneth French. Es un sustituto imperfecto: también son acciones.

## Datos

Mercado de EE. UU., letras y mineras de oro de Kenneth French. Rendimiento a 10 años DGS10 de FRED, convertido en el retorno de un bono a la par. Todo gratuito. Se juzga 1962–2015. 2016–2024 se informa aparte porque la idea nació ahí. No se lee nada de 2025 en adelante.

**Cambio de fuente, sin haber visto ningún resultado (25-dic):** FRED no respondió al servidor. El rendimiento se toma del informe H.15 de la Reserva Federal, que es el origen de DGS10. No cambia ninguna regla.

## Juicio

Dos pruebas de una cola, corregidas juntas por Holm al 5 %. p es la parte de los giros circulares del calendario de salidas que iguala o supera al real: mismas salidas, mismos días fuera, mismos costos.

- **Mixto (avisa, pero no paga):** supera Holm, gana al azar en 1962–88 y en 1989–2015, y lo sigue haciendo sin sus cinco mejores salidas.
- **Pasa:** además le gana a no salir nunca en las dos mitades con 5 pb por lado, y reduce la peor caída.
- **No pasa:** lo demás.

Aunque pase, solo sería candidata a defensa en sombra. No cambia pesos, órdenes ni el libro. No se probarán otros plazos si falla.

## Potencia

Supuesto, no medido: con unos 1.000 días fuera y 1,1 % de variación diaria, el error es de unos 3,5 pb por día. Se detectaría en 8 de cada 10 casos una diferencia de 9 a 10 pb por día o más. Un efecto menor puede existir y no verse.

```propuesta
{
  "id": "LAB-CX1",
  "mecanismo": "Con inflación los bonos dejan de amortiguar y quien controla su riesgo vende acciones y bonos a la vez durante varios días",
  "informacion": "Mercado, letras y mineras de oro de Kenneth French y rendimiento DGS10 de FRED, 1962-2015",
  "referencia": "investigacion/CX04.md del PR 261",
  "frecuencia": "diaria",
  "variantes": 2,
  "n_esperado": 1000,
  "sigma": 0.011,
  "efecto_esperado": 0.001
}
```
