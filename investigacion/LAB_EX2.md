# LAB-EX2 · ¿ayuda revisar todos los plazos antes de cada señal del consejo?

Pre-registro del 23-dic-2026, subido antes de calcular y antes de abrir el resultado de LAB-EX1. Rivera (23-dic): «q
siempre chequee elas temporalidades y los mas altos y bajos osea q le haga un analisis ta todas las temporalidades antes
de comprar o vender y hacer el trade». Código: `herramientas/labex2.py`, opción `labex2` del flujo Laboratorio.

**Lo que se hace sí o sí:** el consejo mira los plazos el día de cada entrada y lo deja anotado (`tipo: revision` en
`salidas/consejo.jsonl`). **Lo que se prueba aquí:** si esa mirada debe poder frenar la operación.

- Señales: las que mandan en el consejo (rebalanceo en 4 pares, víspera de la Fed, empleo con filtro), 2016–2024.
- Lectura: `probable.temporalidades.analizar` con barras diarias cerradas hasta la sesión anterior a la entrada: día,
  semana y mes de cada activo que se compra o se vende. No se usan plazos de horas o minutos: estas señales se deciden
  con cierres y duran de uno a cinco días; los plazos cortos los prueba LAB-CM2 en las cuentas que operan intradía.
- **Freno A (tendencia):** no operar si más de la mitad de las lecturas (activo × plazo) van en contra.
- **Freno B (extremos):** no operar si más de la mitad de las lecturas compran a menos de 10 % del máximo reciente o
  venden a menos de 10 % del mínimo.
- Medida: cuánto cambia la suma de resultados netos, con cada señal al tamaño actual del consejo, al saltarse las
  frenadas. Azar: 10.000 veces se frena la misma cantidad de operaciones de cada señal, elegidas a la suerte.
- **Pasa** el freno que mejore en 2016–21 y en 2022–24 y tenga p < 0,025 en el conjunto (dos frenos). Si no pasa, la
  lectura se anota y se cuenta, sin frenar nada.
- Además entra al examen final como una pieza más: el cerebro con cada freno en los caminos *general* y *costos dobles*,
  ventaja encogida. Es descriptivo.

Aviso previo: son unas 230 operaciones; solo un efecto grande se vería. El rebalanceo va, por diseño, contra lo que
hizo el mes, así que el freno A puede quitarle justo lo que lo hace funcionar.

## Adenda 1 (23-dic-2026, después de la primera corrida y antes de la segunda)

La revisión automática del PR 249 encontró un error: en el rebalanceo, el lado que se compra se decidía con el cierre
del mismo día de entrada, un dato que a las 13:30 todavía no existe. En vivo el consejo usa los cierres de hasta ayer.
Se corrige el código para que sea igual al vivo y se repite la corrida con el mismo plan, las mismas reglas y la misma
semilla. **Vale la segunda corrida, dé lo que dé**; si el freno B ya no pasa, se quita del consejo.
