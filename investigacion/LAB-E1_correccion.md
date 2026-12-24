# LAB-E1 · Corrección del calendario (23-dic-2026): recálculo con las fechas verificadas

Pre-registro: `investigacion/LAB-E1_preregistro.md`. Acciones: mercado total (Kenneth French). Bonos: bono a la par a 10 años con la curva del Tesoro. Fechas: archivo de la BLS.

**Veredicto: ROBUSTA (H1 y H2 pasan).** Años con neto positivo: 14 de 22.

| prueba | eventos | acierto vs base | neto medio | p |
|---|---:|---|---:|---:|
| H1 vs cualquier día (tendencia alcista) | 174 | 59 % vs 50 % | +21.3 pb | 0.0003 |
| H2 vs viernes sin informe | 174 | 59 % vs 46 % | +21.3 pb | 0.0001 |

## Descriptivo

| variante | eventos | acierto vs base | neto medio | p |
|---|---:|---|---:|---:|
| sin_filtro | 255 | 55 % vs 50 % | +6.5 pb | 0.0678 |
| tendencia_bajista | 81 | 46 % vs 50 % | -25.4 pb | 0.8057 |
| mantener_2 | 174 | 58 % vs 51 % | +20.2 pb | 0.0114 |
| 1994-2003 | 75 | 63 % vs 50 % | +26.3 pb | 0.0029 |
| 2004-2015 | 99 | 57 % vs 49 % | +17.5 pb | 0.0103 |

## Año por año (H1)

| año | eventos | acierto | neto medio |
|---|---:|---:|---:|
| 1994 | 5 | 20 % | -35.2 pb |
| 1995 | 12 | 50 % | -11.1 pb |
| 1996 | 8 | 38 % | -5.1 pb |
| 1997 | 10 | 100 % | +72.3 pb |
| 1998 | 7 | 57 % | +11.7 pb |
| 1999 | 8 | 88 % | +70.6 pb |
| 2000 | 6 | 83 % | +115.4 pb |
| 2001 | 4 | 75 % | +9.4 pb |
| 2002 | 5 | 80 % | +78.0 pb |
| 2003 | 10 | 40 % | -16.9 pb |
| 2004 | 9 | 44 % | -29.3 pb |
| 2005 | 9 | 33 % | +12.6 pb |
| 2006 | 10 | 60 % | +4.1 pb |
| 2007 | 8 | 50 % | +34.5 pb |
| 2008 | 3 | 33 % | -126.9 pb |
| 2009 | 10 | 60 % | +45.1 pb |
| 2010 | 7 | 86 % | +68.3 pb |
| 2011 | 8 | 38 % | -53.9 pb |
| 2012 | 9 | 67 % | +29.0 pb |
| 2013 | 11 | 73 % | +98.2 pb |
| 2014 | 9 | 56 % | -11.6 pb |
| 2015 | 6 | 67 % | +35.3 pb |

## Qué cambió y cómo leerlo

- Calendario corregido según la auditoría de Codex (PR 243): 1997-07-03, 2000-01-07 y 2003-01-10; 1998-11-05 excluido (publicado a las 13:30 tras una filtración); los informes en Viernes Santo ya no pasan al lunes. Ver la adenda 2 del pre-registro.
- Es una corrección de robustez hecha con el resultado original ya visto, no una prueba nueva. El original sigue en `LAB-E1_resultado.md` (180 eventos, 60 %, +20,2 pb).
- Con el calendario corregido la pista se mantiene: 174 eventos, 59 % de aciertos, +21,3 pb. Este recálculo usa la **regla 1** (tendencia medida al cierre de entrada, D−1), igual que el pre-registro. Con la **regla 2**, la que sigue la sombra desde el 23-dic (tendencia un día antes, D−2), la revisión independiente del PR 246 da 103/174 ganancias y +19,5 pb (`investigacion/revision_m03.json`), sin p calculado. Las fechas coinciden.
- El p de H1 y H2 es de la **media** (sorteo de medias contra la base), no del porcentaje de aciertos.
