# Fechas públicas de flujos, 2016–2024

Cada fila de [flujo_fechas_publicas.csv](flujo_fechas_publicas.csv) enlaza su fuente primaria. Horario de Nueva York (`America/New_York`, con cambio estacional). Solo eventos públicos. Estas horas representan el calendario previsto y no acreditan el instante de recepción de noticias, el precio de ejecución ni el volumen de flujos.

## Reembolso trimestral del Tesoro

Los 36 miércoles corresponden a los [Quarterly Refunding Statements](https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/quarterly-refunding-archives/official-remarks-on-quarterly-refunding-by-calendar-year). Para cada uno se contrastó la fecha del comunicado con el [aviso previo en las estimaciones de financiación](https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/quarterly-refunding-archives/quarterly-refunding-financing-estimates-by-calendar-year), que especifica el miércoles y las 08:30. El evento excluye las estimaciones del lunes, la subasta y la liquidación.

Identificadores de los avisos previos por trimestre, en orden cronológico. Se añaden a `https://home.treasury.gov/news/press-releases/`, como en [jl0334](https://home.treasury.gov/news/press-releases/jl0334).

| Año | T1 | T2 | T3 | T4 |
| --- | --- | --- | --- | --- |
| 2016 | jl0334 | jl0445 | jl0532 | jl0599 |
| 2017 | jl0718 | sm0068 | sm0138 | sm0197 |
| 2018 | sm0268 | sm0375 | sm445 | sm535 |
| 2019 | sm593 | sm672 | sm743 | sm808 |
| 2020 | sm893 | sm997 | sm1077 | sm1172 |
| 2021 | jy0011 | jy0158 | jy0302 | jy0452 |
| 2022 | jy0575 | jy0755 | jy0902 | jy1063 |
| 2023 | jy1231 | jy1453 | jy1662 | jy1851 |
| 2024 | jy2054 | jy2304 | jy2506 | jy2688 |

## Reconstitución Russell US

El evento es el cierre del viernes de implementación, a las 16:00, antes de la apertura del índice recompuesto el lunes. Se excluyen el día de clasificación y las listas preliminares. Se usó el aviso de contingencia de NYSE en 2016 y comunicaciones de FTSE Russell en 2017–2024. Conviene conservar las fechas individuales. En 2018 fue el 22 de junio aunque el mes tuvo cinco viernes.

## Futuros mensuales VX

Desde la raíz, `python -m investigacion.flujos01.vx` descarga los 108 CSV de Cboe en `salidas/flujo_01/vx/`. Cada URL termina con la fecha de vencimiento, como en [marzo de 2024](https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_2024-03-20.csv). El cálculo posterior usa solo la caché local. Los primeros archivos contienen filas anteriores al periodo que se excluyen del cálculo.

La huella SHA-256 de los 108 CSV originales concatenados en orden de vencimiento, sin añadir separadores, es `499ce28c573acf32fa4796926b6f8fad6263c0f9a14db376e048216df9b2f507`.

Según las [especificaciones de Cboe](https://www.cboe.com/tradable_products/vix/vix_futures/specifications), el vencimiento mensual cae 30 días antes del tercer viernes del mes siguiente. Si el miércoles resultante o ese viernes es festivo, se adelanta una sesión. En la muestra esto da tres martes, 19 de marzo de 2019 y 15 de marzo de 2022 por Viernes Santo, y [18 de junio de 2024 por Juneteenth](https://cdn.cboe.com/resources/product_update/2024/Reminder-Juneteenth-Holiday-Closure-Impact-on-VIX-Options-and-VX-Futures.pdf). Las 108 fechas coinciden con la última fila del respectivo contrato.

Se forman 107 pares. Diciembre de 2024 sólo sirve como segunda pata. Para cada T se buscan las liquidaciones diarias (`Settle`) de ambas patas en T−5 y T−1 según sesiones NYSE. Se excluyen las cotizaciones duplicadas, no positivas, ausentes o de otro contrato. La ganancia bruta en USD es 1.000 veces la diferencia entre la variación del segundo contrato y la del primero. El coste supuesto suma 210 USD por cuatro ejecuciones. Ambos importes se dividen por 1.000 veces la suma de liquidaciones iniciales y se multiplican por 10.000 para obtener puntos básicos sobre nocional bruto. La liquidación diaria es una referencia que puede diferir del precio negociable. El cálculo omite financiación de garantías e impacto variable.
