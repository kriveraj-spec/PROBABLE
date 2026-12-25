# LAB-E1 · Auditoría del calendario del informe de empleo

El [CSV](empleo.csv) recoge las fechas oficiales de publicación de *The Employment Situation* del Bureau of Labor Statistics (BLS), en hora de Nueva York. Hay 372 fechas únicas, una por mes de publicación de enero de 1994 a diciembre de 2024, repartidas en 264 anteriores a 2016, 72 de diseño y 36 de juicio. Son 362 viernes, nueve jueves y un martes. El archivo contiene fechas de comunicado. La posibilidad de entrar antes de cada uno es una cuestión adicional.

## Diferencias con los calendarios del proyecto

Se comparó contra [el calendario del PR 241](https://github.com/kriveraj-spec/PROBABLE/blob/4d36e9721b758ff016ccb6c87dcb9b6d1f04fc7d/calibraciones/empleo_1994_2015.json) y [EMPLEO en main](https://github.com/kriveraj-spec/PROBABLE/blob/25b4104a328d2a24055d8295f4bf5e22ca425079/probable/calendario.py). En 2016–24 las 108 fechas coinciden. Antes de 2016 hay dos fechas desplazadas y dos ausencias. Una de las ausencias queda fuera del intervalo elegido en la adenda del PR.

| Fecha oficial | Hallazgo | Evidencia |
|---|---|---|
| 1994-01-07, 08:30 EST | La adenda de LAB-E1 comienza en febrero. No contar enero en la réplica literal. | [Comunicado conservado por la Fed de St. Louis](https://fraser.stlouisfed.org/files/docs/releases/bls/bls_employnews_199312.pdf) |
| 1997-07-03, 08:30 EDT | El nombre del archivo apunta al 9 de julio. La cabecera indica jueves 3. | [BLS, USDL 97-218](https://www.bls.gov/news.release/history/empsit_070997.txt) |
| 2000-01-07, 08:30 EST | El nombre del archivo apunta al 19 de enero. La cabecera indica viernes 7. | [BLS, USDL 00-06](https://www.bls.gov/news.release/history/empsit_01192000.txt) |
| 2003-01-10, 08:30 EST | Falta dentro de la muestra. | [BLS, USDL 03-05](https://www.bls.gov/news.release/history/empsit_01102003.txt) |

## Horario, revisiones y negociación

- El horario de referencia es 08:30 de Nueva York. El **5 de noviembre de 1998** la publicación oficial fue a las **13:30 EST**, adelantada desde el 6 a raíz de una filtración. La [inspección del Departamento de Trabajo](https://www.oig.dol.gov/public/reports/oa/1999/09-99-007-11-001s.htm) documenta acceso accidental el día 4. Mantener la fecha real en el calendario y excluirla de una prueba que presupone conocimiento al cierre anterior. Es la única discrepancia entre los 336 registros de los anuarios de 1997–2024 y el CSV final. Véase la nota 2 del [histórico del BLS, página 2](https://www.bls.gov/bls/histreleasedates.pdf#page=2).
- La nota 1 del mismo histórico confirma el aplazamiento del 5 al 19 de enero de 1996. El [BLS también reprogramó](https://www.bls.gov/bls/updated_release_schedule.htm) el 4 de octubre y el 1 de noviembre de 2013 al 22 de octubre y el 8 de noviembre, respectivamente. Las tres fechas finales ya figuran bien en el PR.
- Las horas oficiales de embargo no certifican la recepción efectiva de cada participante. El [BLS documentó](https://www.bls.gov/bls/statement122008.htm) una divulgación accidental unos 25 segundos antes para los suscriptores de una agencia el 5 de diciembre de 2008. No cambia el cierre bursátil previo.
- Al cruzar con el calendario NYSE de `pandas_market_calendars`, nueve informes coinciden con Viernes Santo y no tienen cierre bursátil ese día. Son 1994-04-01, 1996-04-05, 1999-04-02, 2007-04-06, 2010-04-02, 2012-04-06, 2015-04-03, 2021-04-02 y 2023-04-07. Trasladarlos al lunes incorpora el fin de semana. Además, el cierre fue a las 13:00 en 1996-07-05, 1997-07-03, 2002-07-05, 2003-07-03, 2008-07-03 y 2014-07-03. No se desplaza ningún dato en el CSV.
- Una fecha histórica corregida no demuestra que el calendario estuviera disponible antes de la operación simulada. Los anuarios pueden incorporar cambios. No se dispone aquí de todas las versiones originales con sello temporal de publicación.

## Reproducción y procedencia

1. Del [histórico de fechas de publicación del BLS](https://www.bls.gov/bls/histreleasedates.pdf#page=2) tomar en la tabla de empleo los meses de referencia de diciembre de 1993 a noviembre de 1996. El año de publicación de la última columna es el siguiente. Confirmar las 36 fechas y horas en las cabeceras de los PDF del BLS archivados en FRASER. El patrón es `https://fraser.stlouisfed.org/files/docs/releases/bls/bls_employnews_AAAAMM.pdf`, con el mes **de referencia**.
2. Leer las filas de *Employment Situation* de los anuarios del BLS desde [1997](https://www.bls.gov/schedule/1997/home.htm) hasta [2024](https://www.bls.gov/schedule/2024/home.htm), sustituyendo el año en la ruta. Antes de 2008 omitir la fila adicional del enero siguiente. Verificar las 336 horas de calendario de 08:30 y sustituir la excepción de noviembre de 1998 indicada arriba. Contrastar 1997–2000 con la tabla histórica del paso 1 y las discrepancias con las cabeceras enlazadas. No se verificó individualmente el instante efectivo de difusión de los 336 comunicados.
3. Ordenar por fecha de publicación y comprobar 372 meses distintos. En ASCII, con encabezado `fecha`, salto LF tras cada línea y sin BOM, la huella SHA-256 es `095ca02a556678b4879c090736e7223d1ec5d822f0a06711086fca0697c43d80`.

Datos de calendario del U.S. Bureau of Labor Statistics, [dominio público](https://www.bls.gov/bls/linksite.htm). No se redistribuyen las copias de los boletines. Esta revisión no consultó cotizaciones.
