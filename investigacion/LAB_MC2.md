# LAB-MC2 · miles de cuentas en todos los mercados: cripto, memecoins y el resto del mundo (protocolo)

Autor: Claude. Fecha: 2026-12-28. Escrito y subido antes de bajar los datos.

Rivera (28-dic): «quiero que esté en todo lado, en todos los mercados, o memecoins, o coins, o lo que sea». Es LAB-MC1 en otros mercados: el mismo sorteo de caminos, las mismas lecturas, salidas y forma de elegir. No se ajusta nada para que salga mejor.

## Los dos mundos

| | cripto | global |
|---|---|---|
| mercados | 25 coins contra el dólar: 10 grandes, 6 memecoins (DOGE, SHIB, PEPE, WIF, BONK, TRUMP) y 9 más | 24 fondos: petróleo, gas, plata, cobre, granos, mineras de oro, dólar, euro, yen, 7 de países, 3 de bonos y 5 de sectores; SPY es la vara |
| vara | BTC | SPY |
| horario | las 24 horas, de medianoche a medianoche de Nueva York | sesión normal |
| a la baja | no: Alpaca no lo permite | sí |
| aprende | 2021–2022 | 2016–2021 |
| examen | 2023–2024 | 2022–2024 |
| velas de 5 min | Binance, contra USDT | Alpaca SIP |
| cuentas | 2.000 caminos, 500 monedas, 500 libres y 250 monedas libres | igual |

Cada 20 sesiones se elige el 1 % con mejor pasado: 20 caminos y 5 monedas.

## El costo de verdad

- **Cripto:** 0,25 % de comisión al comprar y otro tanto al vender (Alpaca, primer nivel), más la mitad de la diferencia entre compra y venta de cada coin, medida en Alpaca, y 1 pb por lado de deslizamiento. Entrar y salir cuesta al menos 0,62 %.
- **Global:** la mitad de la diferencia entre compra y venta y el mismo deslizamiento.
- La medición es la de `calibraciones/mercados.json`, hecha antes y sin mirar ganancias. Nunca se cobra menos que el supuesto de siempre (5 pb por lado en cripto, 2 en un fondo sin medir).
- Es la diferencia de hoy aplicada a años pasados. En las coins chicas, antes era seguramente mayor: el resultado sale algo mejor de lo que habría sido.

Algunos fondos pasan minutos sin negociarse. Ahí la orden se ejecuta al primer precio que aparece, no al último visto.

## La prueba

Las mismas tres de LAB-MC1, en cada mundo por separado: las elegidas ganan aparte de la vara (H1), ganan dinero tras costos (H2) y superan a las monedas elegidas igual (H3). Bootstrap por bloques de 5 sesiones, unilateral, semilla 281226. **Un mundo pasa solo si cumple las tres al 2,5 %**, porque son dos mundos. Todo lo demás es descriptivo. No se buscarán variantes si no pasa. 2025 en adelante sigue sellado.

## Lo que ya se sabe que está torcido

- **Las coins de hoy son las que sobrevivieron.** Comprar cualquiera de ellas en el pasado parece mejor de lo que fue. H1 lo corrige solo en parte, por BTC; H3 lo corrige mejor, porque las monedas al azar compran las mismas coins.
- PEPE empieza en mayo de 2023, BONK en diciembre de 2023 y WIF en marzo de 2024. TRUMP nació en 2025: no tiene historia y solo entra en vivo.
- USDT no es exactamente un dólar y Binance no es Alpaca. A estos plazos la diferencia es pequeña frente al costo.

La primera corrida de cripto (28-dic) calculó todo y se cayó al escribir el informe, por un nombre repetido en el código. No mostró ningún resultado. Se corrigió y se repite sin tocar las reglas.

Después de ver los resultados de los dos mundos (no pasan), la revisión del código encontró un fallo: cuando un mercado pasaba minutos sin negociarse, el stop se medía con precios de antes de la compra y el cupo se liberaba antes de la venta. Se corrigió y se repiten los dos mundos con las mismas reglas. Vale lo que salga de la repetición, pase o no pase, y aquí quedan los números de la primera vez: coins +4,15 pb por sesión tras costos (p 0,135), otros mercados −0,22 (p 0,913). En la repetición casi nada cambió: coins, lo mismo con dos decimales; otros mercados, −0,21 (p 0,906).

## En vivo

Corren las 24 horas las de cripto y con la bolsa las globales, en la rama `cuentas`, desde que se fusione, pase o no pase: Rivera pidió que practique en todos los mercados. No mandan órdenes ni autorizan dinero. Hacen falta al menos 60 sesiones para concluir algo, con las mismas tres pruebas.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: cierto. Con dos años de examen en cripto solo se vería una ventaja grande, así que «no pasa» querrá decir «no se demostró», no «no existe». Se corre porque Rivera pidió practicar en todos los mercados y las cuentas en vivo necesitan saber qué esperar de cada lectura.

```propuesta
{"id": "LAB-MC2", "mecanismo": "En cripto operan muchos particulares que persiguen el precio y el mercado no cierra; si eso deja patrones que duran más de lo que cuestan, las cuentas que los capturan deberían seguir ganando después de ser elegidas", "referencia": "Liu y Tsyvinski 2021 (Risks and Returns of Cryptocurrency, Review of Financial Studies); White 2000 (A Reality Check for Data Snooping, Econometrica)", "informacion": "persistencia de 2.000 caminos de hasta dos noches elegidos cada 20 sesiones en 25 criptos 2021–2024 y en 24 fondos de materias primas, divisas, bonos, países y sectores 2016–2024, frente a 500 monedas", "frecuencia": "diaria", "variantes": 2, "n_esperado": 731, "sigma": 0.003, "efecto_esperado": 0.0003}
```
