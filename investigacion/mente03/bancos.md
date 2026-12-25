# Calendario de decisiones programadas de política monetaria

[Fechas de anuncio](bancos.csv) en hora civil de Fráncfort y Londres, de
2016 a 2024. Son **72 decisiones del BCE y 75 del Banco de Inglaterra**.
Siete coinciden, de modo que hay 140 fechas distintas. La misma jornada
puede entrar en dos pruebas. No sumar esas muestras como independientes.
La fecha sirve para identificar la víspera. El anuncio siempre llega
después del cierre de la sesión local anterior.

## Reconstrucción

Se usó el día de la decisión del Consejo de Gobierno del BCE que figura
en los calendarios de reservas. La primera jornada de mantenimiento suele
ser posterior. En el BoE se usó el día del anuncio del MPC, que puede ser
posterior al último día de deliberación. Los calendarios se contrastaron
con las rectificaciones que se indican abajo. El CSV conserva las fechas
civiles sin trasladarlas por festivos y separa los anuncios por institución.
Se ordenó por día y banco, eliminando la repetición del 16 de diciembre de
2021 entre dos calendarios consecutivos del BCE.

| Año | Calendario Fráncfort | Calendario Londres | BCE | BoE | Coinciden |
|---|---|---|---:|---:|---:|
| 2016 | [BCE](https://www.ecb.europa.eu/press/pr/date/2015/html/pr150622.en.html) | [BoE](https://www.bankofengland.co.uk/news/2015/september/mpc-publication-dates-for-2016-and-provisional-dates-for-2017) | 8 | 11 | 0 |
| 2017 | [BCE](https://www.ecb.europa.eu/press/pr/date/2016/html/pr160914.en.html) | [BoE](https://www.bankofengland.co.uk/news/2016/september/mpc-announcement-dates-for-2017-and-2018) | 8 | 8 | 1 |
| 2018 | [BCE](https://www.ecb.europa.eu/press/pr/date/2016/html/pr160914.en.html) | [BoE](https://www.bankofengland.co.uk/news/2017/september/mpc-dates-for-2018-and-provisional-dates-for-2019) | 8 | 8 | 1 |
| 2019 | [BCE](https://www.ecb.europa.eu/press/pr/date/2018/html/ecb.pr180711.en.html) | [BoE](https://www.bankofengland.co.uk/news/2018/september/monetary-policy-committee-dates-for-2019) | 8 | 8 | 0 |
| 2020 | [BCE](https://www.ecb.europa.eu/press/pr/date/2019/html/ecb.pr190809~2d8ae717fa.en.html) | [BoE](https://www.bankofengland.co.uk/news/2019/september/monetary-policy-committee-dates-for-2020) | 8 | 8 | 0 |
| 2021 | [BCE](https://www.ecb.europa.eu/press/pr/date/2020/html/ecb.pr200610_1~caa2fc0a02.en.html) | [BoE](https://www.bankofengland.co.uk/news/2020/september/monetary-policy-committee-dates-for-2021) | 8 | 8 | 1 |
| 2022 | [BCE](https://www.ecb.europa.eu/press/pr/date/2021/html/ecb.pr210723_2~239a7dab27.en.html) | [BoE](https://www.bankofengland.co.uk/news/2021/september/monetary-policy-committee-dates-for-2022) | 8 | 8 | 2 |
| 2023 | [BCE](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.pr220718~d71242334a.en.html) | [BoE](https://www.bankofengland.co.uk/news/2022/september/monetary-policy-committee-dates-for-2023) | 8 | 8 | 2 |
| 2024 | [BCE](https://www.ecb.europa.eu/press/pr/date/2023/html/ecb.pr230915~1f29267423.en.html) | [BoE](https://www.bankofengland.co.uk/news/2023/september/mpc-confirmed-dates-for-2024) | 8 | 8 | 0 |
| Diseño 2016–21 | | | 48 | 51 | 3 |
| Juicio 2022–24 | | | 24 | 24 | 4 |

## Excepciones y disponibilidad

- **BCE**. Hora de Fráncfort (`Europe/Berlin`) a las 13:45 hasta junio de
  2022 y a las 14:15 a partir del 21 de julio de 2022 según el
  [aviso del 27 de junio](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.pr220627~73acedf868.en.html). No confundir con el
  inicio de la rueda de prensa. El 10 de abril de 2019 fue miércoles,
  los demás anuncios programados cayeron en jueves. La reunión del 20
  de enero de 2022 se trasladó al 3 de febrero según la
  [rectificación de septiembre de 2021](https://www.ecb.europa.eu/press/govcdec/otherdec/2021/html/ecb.gc210924~d4310aa44a.en.html).
  Se excluyeron las actuaciones extraordinarias del
  [18 de marzo de 2020](https://www.ecb.europa.eu/press/pr/date/2020/html/ecb.pr200318~152e1c740f.en.html)
  y el [15 de junio de 2022](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.pr220615~2aa3900e0a.en.html).
- **BoE**. Jueves a las [12:00 de Londres](https://www.bankofengland.co.uk/monetary-policy)
  (`Europe/London`), salvo las 07:00 del 7 de mayo, 6 de agosto y 5 de
  noviembre de 2020 según el [apéndice de UKMPD, p. 5](https://www.bankofengland.co.uk/-/media/boe/files/working-paper/2023/measuring-monetary-policy-in-the-uk-ukmpd-appendix.pdf#page=5)
  y el [aviso de agosto](https://www.bankofengland.co.uk/news/2020/july/boe-statement-august-monetary-policy-report-and-financial-stability-report).
  Se retiró el 13 de octubre de 2016 al
  [cambiar la frecuencia del comité](https://www.bankofengland.co.uk/news/2016/may/confirmation-of-changes-to-the-mpc-meeting-schedule).
  El calendario de 2018 confirmó el 1 de noviembre entre dos fechas
  provisionales. En marzo de 2020 se conservó el
  [anuncio ordinario del 26](https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2020/march-2020)
  y se excluyeron los extraordinarios del 11 y 19. En septiembre de 2022 se
  pasó del 15 al 22 por el [aviso del 9](https://www.bankofengland.co.uk/news/2022/september/mpc-announcement-postponed).

La revisión comprueba calendarios, horas comunicadas y cambios conocidos.
No acredita el primer instante en que cada participante recibió la noticia.
Los calendarios vigentes en las páginas oficiales pueden contener enmiendas
y no constituyen una colección de instantáneas originales.

## Procedencia y límites de uso

Cronología propia para investigación personal sin fines comerciales. El
[BCE, Fráncfort](https://www.ecb.europa.eu/services/disclaimer/html/index.en.html) permite reutilizar su información
con atribución. Aquí se seleccionaron sus fechas relevantes y se
normalizaron a ISO. Se consultaron también avisos públicos del
[Banco de Inglaterra](https://www.bankofengland.co.uk/legal) para verificar fechas y
horarios. Sus condiciones permiten la consulta y uso personal o interno no
comercial. Esta cronología recoge hechos de calendario, sin copiar textos,
tablas de las entidades, series financieras ni datos de terceros. No se
atribuye una licencia abierta al material del BoE.
