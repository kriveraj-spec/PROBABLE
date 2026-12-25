# LAB-M03 · Auditoría de empleo, réplica internacional y una idea nueva

Registro del 23-dic-2026. Inicio en main 25b4104. Se leyeron las reglas y
las conclusiones públicas previas de #239 y #241, la memoria y los calendarios.
Sin calcular retornos nuevos. Se publica antes de cruzar fechas con precios.
Sólo investigación privada retrospectiva, sin órdenes ni datos de 2025+.

```propuesta
{
 "id":"LAB-M03",
 "mecanismo":"Los importadores con facturas en dólares en fechas gotobi necesitan comprar divisas. Se prueba si la presión persiste a escala diaria.",
 "referencia":"https://www.jstage.jst.go.jp/article/jafee/19/0/19_57/_html/-char/en",
 "informacion":"Vencimientos comerciales japoneses en múltiplos de cinco y dirección diaria USD/JPY",
 "frecuencia":"eventos",
 "variantes":5,
 "n_esperado":300,
 "sigma":0.01,
 "efecto_esperado":0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». No hay estimación fiable
para la ventana diaria. Cero expresa falta de expectativa demostrada.
Se ejecuta por encargo como falsación. No se habilita adopción. Sigma de
100 pb es un escenario de planificación. La mente consultada no tiene
antecedente directo. No repetir 81–83, PD1 ni los otros descartes.

## Auditoría, dos contrastes de reproducción, ninguna selección

Reproducir H1 y H2 de [#241](https://github.com/kriveraj-spec/PROBABLE/blob/4d36e9721b758ff016ccb6c87dcb9b6d1f04fc7d/investigacion/LAB-E1_preregistro.md)
con código independiente, fechas del commit y su desplazamiento a la
siguiente sesión común, incluso si eso causa un sesgo. Reconstruir desde
1993 mercado total estadounidense de French (Mkt−RF + RF), bono a 10
años con cupón semestral de la tasa previa, 20 pagos, devengo previo/252,
curva del Tesoro. Intersección de cierres. Entrada D−1 si el índice está
sobre la media de 50 incluyendo ese cierre, salida D. Coste 8,36 pb por
par. Muestra 1994–2015. Dos p sobre la media neta con 20.000 remuestreos
y +1, semilla 20261222 consecutiva, contra todos y contra viernes sin
anuncio. Son verificaciones de cifras ajenas, sin decisión nueva.

Diagnósticos sin p ni elección de parámetros. Corregir fechas por BLS,
desde febrero de 1994, sin mover festivos a otro día, excluir publicación
adelantada del 5-nov-1998, requerir sesión común anterior NYSE real y
tendencia al cierre D−2. Mostrar también fechas corregidas con filtro
original, sin filtro, por año, exclusión de cada año y del mejor trío,
doble coste. Comparar proxy y SPY/TLT a igual fecha y filtro del proxy
y separar el comportamiento con filtro propio SPY en su calendario.
Cierres históricos ajustados locales Stooq en intersección disponible
hasta 2015. En 2016–21 y 2022–24 repetir como diagnóstico ya visto con
ETF diarios disponibles. Coste SPY+TLT 5,18 pb. Informar diferencias de
media y acierto, distinguiendo acierto bruto de ganancia neta.
No contar 2016–24 como confirmación nueva. Sin atribuir al ETF datos
anteriores a su existencia. Sin forzar identidad entre versiones de datos.

## Familia única de cinco pruebas nuevas

2016–21 diseño y 2022–24 juicio, sin optimizar. Por cada prueba una
diferencia de aciertos brutos sobre las mismas observaciones. Empate
cuenta como fallo. Estimar p unilateral invirtiendo en bloque el signo de
la suma de diferencias de cada mes bajo simetría e independencia mensual.
Separar las cinco de diseño (diagnóstico) y las cinco de juicio (decisión).
100.000 sorteos con +1 por contraste y semilla 20261223 reiniciada,
enumerar hasta 16 meses no nulos. Holm en cada tramo sobre cinco incluso
con ausencias (p=1). Veredicto sólo si gana en aciertos y tiene media
neta positiva en ambos, Holm <0,05 en juicio, 18 casos y ≥80 % de cobertura
en cada tramo. Mostrar neto, doble coste y años, sin nuevos contrastes.
Una ventana exige ambos extremos en su tramo. La historia de la señal
puede precederlo. Sin imputar, sin buscar variantes ni permutar el signo.

1. BCE y 2. BoE. Fechas programadas, sin urgencias, con aplazamientos
oficiales. Largo mercado europeo French en USD la sesión completa anterior,
de cierre D−2 a cierre D−1. Calendarios XETR y LSE respectivamente. Salida
antes del anuncio incluso con publicación temprana. Control de acierto y
retorno de otras vísperas del mismo día de semana del anuncio y mes, fuera
de ambas agendas, media por evento. Coste supuesto 6 pb por vuelta.
Es una prueba de deriva regional previa con datos diarios, más temprana
que la de la Fed. El BoE se prueba en Europa, sin atribuirla al FTSE.
Informar coincidencias y resultados sin fechas compartidas.

3. Europa y 4. Japón. Adaptar LAB-74 a acciones French europeas y
japonesas en moneda local (convertir desde USD con tipos diarios del BCE)
y bono local a 10 años. Euro AAA de cupón cero BCE, rendimiento continuo,
o JGB del MOF con aproximación a la par como arriba, incluso a tasas negativas.
En Europa usar EUR como moneda del inversor, no cubrir países individuales.
Calendarios XETR y JPX. En cierre M−6 medir la diferencia de rentabilidad
simple de acciones y bono contra el último cierre del mes anterior. En M−5
tomar el lado contrario hasta M, último día del mes. Empate de señal
abstención. Control acciones menos bonos siempre largo. Coste supuesto
12 pb por par. En día sin cotización oficial requerida, omitir el caso.
Son aproximaciones con índices, horarios no sincrónicos y sin préstamo observado.

5. Gotobi. Días 5, 10, 15, 20, 25 y 30 si existen, trasladados al hábil
JPX previo cuando sean inhábiles, una vez por fecha. Largo USD frente
a JPY desde referencia BCE del día natural anterior hasta la de la fecha
objetivo (JPY/EUR dividido por USD/EUR). Para lunes permitir viernes.
Sólo si hay ambas referencias y el día anterior de cotización es hábil
JPX. Control otras fechas JPX de igual mes y día semanal sin gotobi y con
iguales requisitos. Coste supuesto 3 pb total, sin devengo. Esta ventana
incluye el fixing japonés de 09:55 y mide persistencia diaria. No permite
juzgar el movimiento de minutos ni negociar la referencia informativa.
Si falta un control se excluye la fecha, se mantiene en el denominador.
Lo mismo para los bancos. No mezclar fuentes según lo que rindan.
Datos públicos oficiales y ficheros de investigación locales, sin publicar
datos de precios. Si una fuente no está disponible, registrar el hueco.

## Orden de ideas nuevas, previo al cruce

1. Importadores japoneses con pagos gotobi. Relación directa con demanda
de dólares, calendario denso y cruce público. Única idea nueva ejecutada.
2. Plata en Londres a las 12. Los miembros con órdenes vinculantes de
clientes al benchmark liquidan el saldo. Buscar reversión tras la fijación.
3. Depósitos fiscales semiweekly de nómina en EE. UU. El empleador debe
transferir fondos miércoles o viernes salvo ajustes. Presión de venta en
instrumentos de caja antes del plazo.
4. Pensiones japonesas el 15 de mes par, anticipado a hábil. El pagador
debe entregar yenes. Posible repatriación previa, no garantizada.
5. Entrega anual obligatoria de derechos europeos de carbono. Compras
de emisores deficitarios antes del límite. Muy pocos vencimientos.

Reportar casos de calendario y sensibilidad binomial exacta de planificación
contra 50 %, potencia 80 %, alfa unilateral 1 % y número teórico de casos
2022–24. No usar resultados para elegir ganador. Al comparar dos tasas
estimadas y con dependencia la potencia efectiva puede ser menor.
