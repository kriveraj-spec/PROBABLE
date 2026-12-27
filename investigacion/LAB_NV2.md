# LAB-NV2 · Los días de Fed, empleo e inflación, ¿se mueven más de lo normal? (protocolo)

Autor: Claude. Fecha: 27-dic-2026 (Lima), antes de correr. Sale de LAB-NV1: juntar todas las publicaciones sin resultados no mejoró, pero en su tabla descriptiva los bonos se movieron fuerte el 49–52 % de los días de Fed, empleo e inflación de 2022–2024, contra 32 % normal. Como esa pista se vio después, se comprueba en años que no se miraron.

## Regla

- **Años:** 1994–2015, ninguno usado en LAB-NV1.
- **Activos:** la bolsa de Estados Unidos (Kenneth French, en lugar de SPY, QQQ, IWM y DIA) y un bono del Tesoro a 10 años a la par (en lugar de TLT e IEF).
- **Fechas:** las oficiales ya guardadas de la Fed (reuniones programadas), empleo e inflación. Se conocen de antemano.
- **Día fuerte y vara:** iguales a LAB-NV1.
- **Medida:** días fuertes en la fecha menos la vara, en puntos. Seis pruebas: 2 activos por 3 fechas.
- **p:** 20.000 calendarios inventados, moviendo cada fecha a una sesión sin evento de las 10 anteriores o posteriores. Una cola.

## Pasa cada una si

p < 0,05/6 y la diferencia es de 5 puntos o más.

## Adopción

La que pasa le pone número a la expectativa de esa fecha en sus fondos: la diferencia de 1994–2015, encogida con 50 casos ficticios. Las demás se cuentan sin número. Avisa de riesgo; no vota ni cambia tamaños.

## Límites conocidos

- El bono a 10 años no es TLT, que se mueve más, pero se compara cada uno con su propia volatilidad.
- Con el tiempo cambia qué dato importa: por eso se sigue calificando en vivo.

```propuesta
{"id": "LAB-NV2", "mecanismo": "En esas fechas todos reciben a la vez el dato que fija las tasas; el precio se ajusta ese día y no antes", "referencia": "Fleming y Remolona (1999), Price formation and liquidity in the U.S. Treasury market; Savor y Wilson (2013), How much do investors care about macroeconomic risk?", "informacion": "días de Fed, empleo e inflación de 1994–2015 y cierres diarios de la bolsa y del bono a 10 años", "frecuencia": "mensual", "variantes": 6, "n_esperado": 176, "sigma": 0.45, "efecto_esperado": 0.1}
```

## Adenda C7

Objeción: «la pista salió de mirar 26 clases». Respuesta: por eso se prueba en 22 años aparte y con el umbral dividido entre seis.

Objeción: «en crisis todo se mueve más». Respuesta: cada fecha se compara con sesiones de las mismas semanas.
