# LAB-63 · venta en corto del día (FINRA) como pieza del cerebro (protocolo)

Autor: Claude. Fecha: 2026-12-17. Segunda mejora aprobada por Rivera («haz todo fusionándolo con lo que tenemos»): información que no está en el precio, a plazos de días y en muchos activos a la vez. Pre-registro: este archivo, `probable/cortos.py` y `herramientas/lab63.py` se fusionan antes de la corrida (`laboratorio.yml`, opción `lab63`).

## Por qué esta fuente

- **Opciones (put/call, SKEW):** el archivo histórico gratuito de put/call de Cboe termina en 2019, y la prima de varianza ya se probó (LAB-7). Además, este contenedor no llega a cdn.cboe.com.
- **Flujos de ETF:** sin fuente gratuita con historia.
- **Venta en corto diaria de FINRA:** es gratuita y diaria, cubre los 16 activos y tiene historia consolidada desde agosto de 2018 (`CNMSshvolAAAAMMDD.txt`). La literatura dice que más venta en corto anticipa rendimientos algo menores (Boehmer, Jones y Zhang 2008; Diether, Lee y Werner 2009).

Limitación conocida: cubre solo el volumen fuera de bolsa, y buena parte del «corto» es cobertura de creadores de mercado (por eso el cociente ronda el 50 %). Por eso se usa la sorpresa frente a lo normal del activo, no el nivel.

## Señal

Para cada activo y día: cociente = volumen corto / volumen total. z = (cociente − media de las 60 sesiones previas) / su desvío, sin incluir el día. Con z > 1 el cerebro dice **baja**; con z < −1, **sube**; en otro caso no opina. FINRA publica hacia las 18:00 de Nueva York, así que se entra al **cierre de la sesión siguiente** y se sale 1 o 5 sesiones después.

## Prueba (ago-2018 a 2024, se juzga 2022–2024)

- **H1 (1 sesión)** y **H2 (5 sesiones, sin solapar: señales de un día de cada 5):** el neto tras costos es > 0 **y** supera a «siempre comprar» en las mismas ventanas. Bootstrap por días (semilla 63, unilateral); el mayor de los dos p entra en Holm sobre los 2 plazos (α 0,05).
- Si FINRA da menos del 90 % de los días, no se corre.
- **Descriptivo:** por activo.

## Adopción

- Si alguna pasa: la sorpresa de cortos entra al cerebro en vivo como rasgo diario (se baja el archivo cada tarde y se usa al día siguiente) y compite en la liga en sombra, tras revisión.
- Si no pasa: queda en la memoria de errores y no se usa.

## Adenda C7

Objeción: «El corto de FINRA está dominado por creadores de mercado y no informa». Respuesta: es posible; por eso se mide la sorpresa frente a cada activo, y el resultado lo decide la prueba.

Objeción: «Entrar al día siguiente pierde parte de la señal». Respuesta: es lo único que se puede hacer en vivo sin mirar adelante.
