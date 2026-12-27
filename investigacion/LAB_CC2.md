# LAB-CC2 · ¿Comprar cuando el índice vuelve a máximos? Otros países, antes de 1991 (protocolo)

Autor: Claude. Fecha: 27-dic-2026, escrito después de ver LAB-CC1 y antes de bajar estos datos.

## Por qué

En [LAB-CC1](LAB_CC1_resultados.md) ningún momento pasó. El que más se acercó fue **nuevo máximo**: comprar cuando el índice hace su primer máximo de un año tras tres meses sin ninguno. Ganó a un día cualquiera en 1927–57, 1958–89 y en los cuatro mercados de 1991–2024 (+2,3 % a seis meses, p 0,040; hacía falta 0,025). Se le da **una** prueba más, con años y países que nadie aquí ha mirado.

## Prueba única

- **Datos:** índices mensuales de bolsa de la OCDE en FRED (`SPASTT01` por país), 1960–1990, sin EE. UU. Entran los países de la lista del código con todos los meses de 1960 a 1991. Son promedios del mes y no incluyen dividendos; como se compara contra otro mes cualquiera del mismo país, los dividendos casi se cancelan.
- **Señal:** el promedio del mes es el más alto de 12 meses y en los tres meses anteriores no hubo ninguno. Se compra al promedio del mes siguiente y se mantiene seis meses. Regla y plazo vienen de LAB-CC1 y no se tocan.
- **Vara:** rendimiento tras la señal menos el de un mes cualquiera del mismo país en 1960–1990. La p se calcula como en LAB-CC1: 5.000 saltos del calendario, iguales para todos los países, y error por semestre.
- **Pasa** si p < 0,05 y gana en más de la mitad de los países. Hacen falta ocho países como mínimo.

## Qué pasa después

- **Pasa:** «nuevo máximo» queda como candidata. Se propone que PROBABLE la anote en vivo, sin órdenes. No vota sin el sí de Rivera.
- **No pasa:** se cierra y queda solo la ficha descriptiva.

## Adenda C7

Se parece al seguimiento de tendencia, que LAB-8 vio funcionar hasta 2009 y perder en 2010–2024. Si pasa, dirá que existió en más países, no que siga pagando hoy; eso solo lo dirá el vivo.

```propuesta
{"id": "LAB-CC2", "mecanismo": "Los inversores toman el máximo previo como ancla y tardan en aceptar buenas noticias cuando el precio lo alcanza; al superarlo, la subida continúa durante meses", "referencia": "George y Hwang 2004 (The 52-Week High and Momentum Investing, J. Finance); Li y Yu 2012 (Investor attention, psychological anchors, and stock return predictability, JFE)", "informacion": "primer máximo anual tras tres meses sin ninguno en índices mensuales de otros países, 1960–1990", "frecuencia": "mensual", "variantes": 1, "n_esperado": 300, "sigma": 0.12, "efecto_esperado": 0.023}
```
