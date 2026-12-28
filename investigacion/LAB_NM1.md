# LAB-NM1 · Quitarle el mercado a cada apuesta (protocolo)

Autor: Claude. Fecha: 28-dic-2026, escrito antes de correr.

## Por qué

El [maestro](MAESTRO.md) vio que dos de cada tres errores en vivo, o más, van con el resto del mercado moviéndose al revés. Los aciertos también van con él, así que no es un defecto suelto: es que la apuesta entera depende del mercado. Rivera pidió: «corrigue ese error del 70%».

Hay una corrección directa: apostar por el activo **contra** el mercado. Si se compra AAPL y se vende a la vez la parte de SPY que se mueve con ella, una caída general ya no tumba la apuesta. Queda por ver si, sin ese golpe, el alumno acierta algo y si alcanza para pagar dos operaciones en vez de una.

## Qué se compara

El mismo alumno (autoaprendiz v2, 29 rasgos, un paso por hora) recorre 2016–2024 en orden de reloj, a dos horas, con los activos de la liga:

- **Como hoy:** aprende y apuesta si el activo sube o baja.
- **Corregido:** aprende y apuesta si el activo le gana o pierde a su parte de mercado, `r − β·r de SPY`. β sale de las 60 sesiones anteriores, nunca del mismo día. SPY queda fuera porque es la cobertura.

Costo del corregido: el del activo más |β| veces el de SPY.

## Prueba

Se juzga 2022–2024 por sesiones, con el bootstrap de siempre. Holm sobre dos:

- **H1, acierta:** su acierto supera al de repartir al azar las mismas veces «gana» y «pierde».
- **H2, paga:** gana tras costos.

Además se describe, en los dos alumnos: qué parte de los errores es común a todos los activos, cuánto varía cada apuesta y la peor sesión.

## Qué pasa después

- **Pasan las dos:** se propone como competidor en la sombra de la liga.
- **Solo H1:** la corrección sirve para entender, no para ganar; el maestro la muestra y no se opera.
- **Ninguna:** el error del mercado se puede tapar, pero debajo no hay acierto. Se guarda y no se afina con estos años.

Lo que espero antes de ver nada: los errores comunes bajarán mucho, porque la cobertura los quita por construcción, y H2 no pasará, porque LAB-PR2 y LAB-PR3 ya vieron que elegir el activo acierta poco más de 50 % y cuesta más de lo que da.

## Adenda C7

2022–2024 ya se usó en LAB-54, 55, PR1, PR2 y PR3, así que aun pasando haría falta el vivo. Lo nuevo es el objetivo que aprende el alumno: el residuo contra su β en activos de tipos distintos (índices, sectores, bonos, oro, cobre y acciones), no el puesto dentro de un grupo de acciones.

```propuesta
{"id": "LAB-NM1", "mecanismo": "A dos horas la mayor parte de lo que se mueve un activo es el mercado entero, que el alumno no anticipa; al cubrirlo queda lo propio del activo, donde la reacción lenta a su volumen y a sus noticias puede dejar algo que aprender", "referencia": "Blitz, Huij y Martens 2011 (Residual Momentum, J. Empirical Finance); Avellaneda y Lee 2010 (Statistical arbitrage in the US equities market, Quantitative Finance)", "informacion": "residuo a dos horas de cada activo contra su beta de SPY, aprendido en línea con velas, volumen y contexto", "frecuencia": "2 horas", "variantes": 1, "n_esperado": 753, "sigma": 0.0012, "efecto_esperado": 0.00015}
```
