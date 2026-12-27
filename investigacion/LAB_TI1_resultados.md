# LAB-TI1 · Todo integrado, con lo que no sale del gráfico (resultados)

Generado por `herramientas/labti1.py` con el protocolo de `investigacion/LAB_TI1.md`, escrito antes de la corrida.

1,042 semanas juzgadas, de 2005-01-07 a 2024-12-20. Neto y ventaja en volatilidades semanales; las semanas sin actuar valen cero.

| modelo | actúa | acierta | ese lado cualquier semana | compra | neto | p | sobre cualquier semana | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| todo | 418 | 61.5 % | 58.0 % | 98 % | +0.0173 | 0.142 | +0.0023 | 0.469 |
| solo gráfico | 350 | 58.9 % | 56.9 % | 92 % | +0.0174 | 0.131 | +0.0067 | 0.361 |
| solo lo de fuera | 440 | 61.4 % | 58.4 % | 100 % | +0.0078 | 0.356 | -0.0087 | 0.704 |

Con todo menos solo gráfico: -0.0001 por semana (p 0.509). Neto por mitades: 2005–2014 +0.0097, 2015–2024 +0.0249.

**H1 (gana más que una semana cualquiera): no pasa. H2 (lo de fuera del gráfico suma): no pasa. Veredicto: NO PASA.**

## Descriptivo, no decide

| modelo | actúa | acierta | ese lado cualquier semana | compra | neto | p | sobre cualquier semana | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| acciones contra efectivo | 257 | 62.3 % | 58.8 % | 98 % | +0.0267 | 0.079 | +0.0061 | 0.397 |
| acciones contra bonos | 161 | 60.2 % | 56.7 % | 98 % | +0.0080 | 0.319 | -0.0015 | 0.561 |
| solo gráfico | 350 | 58.9 % | 56.9 % | 92 % | +0.0174 | 0.131 | +0.0067 | 0.361 |
| solo noticias | 442 | 62.0 % | 58.3 % | 100 % | +0.0268 | 0.061 | +0.0104 | 0.263 |
| solo miedo | 139 | 53.2 % | 58.5 % | 100 % | -0.0121 | 0.841 | -0.0175 | 0.908 |
| solo crédito y tasas | 393 | 61.8 % | 58.3 % | 100 % | -0.0022 | 0.566 | -0.0168 | 0.824 |
| solo empleo semanal | 113 | 49.6 % | 56.6 % | 87 % | -0.0099 | 0.917 | -0.0133 | 0.955 |
| solo posiciones | 240 | 63.3 % | 58.3 % | 100 % | +0.0221 | 0.018 | +0.0132 | 0.086 |
| solo fechas | 456 | 61.0 % | 58.4 % | 100 % | +0.0136 | 0.179 | -0.0036 | 0.612 |
| todo menos gráfico | 440 | 61.4 % | 58.4 % | 100 % | +0.0078 | 0.356 | -0.0087 | 0.704 |
| todo menos noticias | 349 | 59.6 % | 57.7 % | 96 % | +0.0083 | 0.319 | -0.0037 | 0.616 |
| todo menos miedo | 446 | 61.9 % | 57.8 % | 96 % | +0.0243 | 0.063 | +0.0088 | 0.318 |
| todo menos crédito y tasas | 374 | 60.7 % | 58.0 % | 98 % | +0.0210 | 0.091 | +0.0076 | 0.334 |
| todo menos empleo semanal | 434 | 63.8 % | 58.3 % | 100 % | +0.0296 | 0.027 | +0.0134 | 0.206 |
| todo menos posiciones | 443 | 61.6 % | 57.9 % | 97 % | +0.0286 | 0.038 | +0.0130 | 0.232 |
| todo menos fechas | 444 | 61.9 % | 58.0 % | 98 % | +0.0300 | 0.032 | +0.0141 | 0.201 |

| convicción | veces | dijo | acertó |
|---|---:|---:|---:|
| 50 a 55 % | 93 | 54.5 % | 59.1 % |
| 55 a 60 % | 321 | 56.2 % | 62.9 % |
| 60 a 100 % | 4 | 61.8 % | 0.0 % |

| año | actúa | neto por semana |
|---|---:|---:|
| 2005 | 1 | +0.009 |
| 2006 | 2 | +0.004 |
| 2007 | 19 | +0.028 |
| 2008 | 3 | +0.021 |
| 2009 | 10 | -0.018 |
| 2010 | 9 | -0.009 |
| 2011 | 14 | +0.015 |
| 2012 | 4 | +0.030 |
| 2013 | 2 | +0.019 |
| 2014 | 6 | -0.001 |
| 2015 | 10 | +0.052 |
| 2016 | 4 | +0.015 |
| 2017 | 25 | +0.072 |
| 2018 | 42 | -0.095 |
| 2019 | 36 | +0.108 |
| 2020 | 50 | -0.043 |
| 2021 | 67 | +0.099 |
| 2022 | 15 | -0.030 |
| 2023 | 25 | +0.064 |
| 2024 | 74 | +0.006 |

Fuentes: Kenneth French, Tesoro de EE. UU., FRED, Fed de San Francisco y CFTC. Solo se publican agregados.
