# LAB-E1 · Réplica adversaria independiente

[Protocolo](../LAB_M03.md) · [Calendario BLS auditado](empleo.md) · [Cálculo](../../herramientas/replica_e1.py) · [Resultados por año y huellas](replica_e1.json)

**Se reproduce el 60 % publicado.** Son 108 ganancias netas sobre 180 eventos, con media neta de +20,19 puntos básicos (pb) por par. Antes de costes acertó la dirección relativa 114 veces. Los dos únicos contrastes reproducen los de [#241](https://github.com/kriveraj-spec/PROBABLE/blob/4d36e9721b758ff016ccb6c87dcb9b6d1f04fc7d/investigacion/LAB-E1_preregistro.md). Contra todos los días elegibles, incluidos los propios eventos, la base ganó 1.824/3.668 y el p fue 6/20.001. Contra viernes sin empleo, 265/570 y p de 1/20.001. Ambos p contrastan **la media del retorno**, sin probar directamente la mejora del acierto. El remuestreo con reposición tampoco preserva regímenes o dependencia temporal.

## Correcciones prioritarias

1. El filtro original necesita el cierre de entrada D−1 antes de poder decidir. Al fijarlo en D−2 se conoce antes de entrar. Los resultados cambian especialmente en 2022–24. La media móvil conserva las 50 últimas observaciones comunes. En los diagnósticos cada fecha de filtro, entrada y salida exige el día NYSE correspondiente, sin trasladar festivos. El filtro propio de SPY usa su calendario con TLT.
2. Siete anuncios de la réplica original saltan al lunes siguiente. El calendario corregido comienza en febrero de 1994 según la adenda, incorpora enero de 2003, corrige dos nombres de archivo y excluye el adelanto de noviembre de 1998. Se omiten los nueve Viernes Santos de todo el período. Los diagnósticos son descriptivos, sin p adicionales.
3. El [mercado agregado de French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html) cubre más empresas que SPY. El bono sintético a diez años se revalúa diariamente a la par con veinte pagos semestrales, curva plana a la tasa del día y devengo de 1/252 incluso en fines de semana. La [metodología del Tesoro](https://home.treasury.gov/policy-issues/treasury-borrowing/interest-rate-statistics/treasury-yield-curve-methodology) describe cotizaciones indicativas hacia las 15:30 de Nueva York. La bolsa normalmente cierra a las 16:00. [TLT](https://www.ishares.com/us/products/239454/ishares-20-year-treasury-bond-etf) cubre plazos superiores a veinte años. La comparación cambia duración, universo, horarios y costes a la vez. El cargo modelado por par es de 8,36 pb en el sustituto y 5,18 pb en SPY/TLT. Faltan préstamo, financiación y ejecución observados.

### Diagnósticos con fechas corregidas

Medias netas por evento en pb. Las dos últimas columnas cuentan signos positivos y ganancias netas del par sintético con filtro D−2. Todas las cifras se refieren al diferencial acciones menos bonos.

| Tramo | Sin filtro | Filtro D−1 | Filtro D−2 | D−2 doble coste | Signos | Ganancias |
|---|---:|---:|---:|---:|---:|---:|
| 1994–2015 | +6,46 | +21,28 | +19,53 | +11,17 | 109/174 | 103/174 |
| 2016–21 | +19,49 | +37,66 | +39,58 | +31,22 | 42/55 | 41/55 |
| 2022–24 | +8,14 | +50,94 | +20,64 | +12,28 | 14/22 | 13/22 |

En 1994–2015, 15 de 22 años tuvieron media positiva. Al retirar cualquier año queda entre +14,23 y +23,25 pb. Los tres mayores aportes netos acumulados (2013, 2000 y 1997) explican el 69,4 % del total. Sin los tres quedan +7,13 pb sobre 146 anuncios, **−1,24 pb al duplicar costes**. En 2022–24 la media al omitir un año queda entre +14,60 y +25,46 pb. Quitar tres años vaciaría ese tramo.

### ¿El sustituto exagera frente a los ETF?

En las fechas comunes con filtro D−2 del mercado agregado, subestima la media de los ETF en los tres tramos, incluso en bruto. En la muestra anterior a 2016 también registra dos aciertos menos. No se puede extrapolar la comparación a los años sin precios de ambos ETF.

| Período disponible | N | Sustituto neto pb | SPY/TLT neto pb | Diferencia pb | Dirección sustituto / ETF | Ganancias sustituto / ETF |
|---|---:|---:|---:|---:|---:|---:|
| 2005–15 | 87 | +23,97 | +40,06 | −16,09 | 56 / 58 | 51 / 54 |
| 2016–21 | 55 | +39,58 | +50,01 | −10,43 | 42 / 42 | 41 / 41 |
| 2022–24 | 22 | +20,64 | +28,10 | −7,46 | 14 / 14 | 13 / 13 |

Con el **filtro propio de SPY en D−2**, los ETF acertaron en bruto 56/84, 42/55 y 15/23 respectivamente. Tras costes ganaron 52/84, 41/55 y 14/23, con medias de +41,39, +48,24 y +28,05 pb. En 2022–24 sin filtro ya acertaban 23/35 y rendían +24,86 pb. Hay pocos casos y los años 2016–24 se usaron para descubrir la pista. No representan una validación prospectiva.

## Reproducción

Incidencia de implementación. En la primera ejecución de los diagnósticos se calculó la media después de reindexar al NYSE. Un único festivo del Tesoro anulaba hasta 50 observaciones posteriores. Se corrigió el orden para preservar la media original de 50 cierres comunes y exigir la fecha exacta sólo en la ventana de decisión. Esto mantiene los dos contrastes originales. Se repitió la ejecución sin conexión y el JSON resultó idéntico.

Desde la raíz ejecutar `python -m herramientas.replica_e1 C:\dev\PROBABLE\datos`. Requiere los archivos locales de French y los cierres de Stooq de SPY y TLT desde el 25-feb-2005. Se usa el campo Close tal como se conserva, sin certificación independiente de cada ajuste corporativo. Falta TLT diario en la caché de Alpaca. Ambos lectores se detienen en 31-dic-2024. Las curvas del Tesoro se consultan por año y quedan en `salidas/mente03/us/`. Con la caché completa no hay descargas. El JSON agregado sale en esa carpeta y sirve para contrastar el archivo publicado. Las pruebas sintéticas se ejecutan con `python -m pytest -q tests/test_replica_e1.py`.
