# LAB-WF1 · ¿Su manera de elegir ideas gana de verdad? (protocolo)

Autor: Claude. Fecha: 28-dic-2026 (Lima), antes de correr. Rivera: «sigue con todos los hilos». Una idea suelta casi nunca junta casos para probarse sola (LAB-PO1). Pero su método sí se puede probar entero: ¿lo que pasa su primer filtro sigue ganando después?

## Regla

- **Datos:** la memoria larga, 1994–2024 (industrias de French, mercado y bono a 10 años). 2025+ sellado.
- **Ideas:** 3.000 al azar de su gramática, mitad de un activo (12 representantes) y mitad de canasta.
- **Cada año de 2000 a 2024:** elige las que pasan su filtro con los seis años anteriores: 18 casos o más, ganan neto en las dos mitades y p menor de 0,01. Sigue todas el año siguiente, por partes iguales.
- **Medida:** pb por operación, neto de costos y sin lo que da un día cualquiera con la misma regla. Se promedia por mes y se prueba con los meses (Newey-West, tres meses).

## Pasa si

1. lo elegido gana con p < 0,05; y
2. gana más que las ideas no elegidas en los mismos meses, con p < 0,05; y
3. es positivo en 2000–2011 y en 2012–2024.

Un activo y canasta por separado solo se informan.

## Adopción

Si pasa, lo que supere el filtro se seguirá como una sola cartera en su registro simulado, con una prueba única hacia adelante. Si no pasa, superar el primer filtro no cuenta como señal en ninguna parte. No cambia LORD++, órdenes ni votos.

## Límites conocidos

- Las ideas y filtros se escribieron conociendo la historia. El sorteo es al azar, pero la gramática no es ciega.
- El costo es el de hoy; en 2000 operar era más caro.
- El filtro real también exige 3 puntos más de acierto que un día cualquiera. Aquí no se pide.

```propuesta
{"id": "LAB-WF1", "mecanismo": "Si algunas fechas y momentos dejan ganancias que duran, elegirlas con seis años de pasado debe dejar una cartera que gane el año siguiente; si lo elegido era suerte, no quedará nada", "referencia": "McLean y Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?; White (2000), A Reality Check for Data Snooping", "informacion": "proceso completo de elección de ideas de fechas y momentos, repetido cada año con el pasado, 1994-2024", "frecuencia": "mensual", "variantes": 1, "n_esperado": 300, "sigma": 0.01, "efecto_esperado": 0.0015}
```

## Adenda C7

Objeción: «LAB-70 y LAB-MC1 ya elegían a los mejores». Respuesta: elegían estrategias de gráficos o cuentas, en 2016–2024. Aquí se examina el método del experimentador, con sus ideas, en 25 años.

Objeción: «son miles de ideas». Respuesta: se juzga una sola cartera por año, una vez.
