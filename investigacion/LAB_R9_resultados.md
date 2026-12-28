# LAB-R9 · resultados: dólar y yen en los días de pago de Japón

Generado por `herramientas/labr9.py` con el protocolo de `investigacion/LAB_R9.md` (subido antes de la corrida). En pb por operación, con costos. «Exceso» resta además lo que da el mismo día de la semana sin pagos.

| idea | años | casos | exceso | neto | gana | p |
|---|---|---:|---:|---:|---:|---:|
| G1 vender a las 09:55 | 2004–2009 | 421 | -0.10 | +1.58 | 54.4 % | 0.5653 |
| G1 vender a las 09:55 | 2010–2015 | 418 | -1.30 | +0.54 | 50.5 % | 0.9970 |
| G1 vender a las 09:55 | **2004–2015, decide** | 839 | -0.70 | +1.06 | 52.4 % | 0.9685 |
| G1 vender a las 09:55 | 2016–2024, ya visto por el autor | 635 | +0.77 | +1.79 | 58.7 % | 0.0193 |
| G2 comprar a las 03:00 | 2004–2009 | 366 | +2.99 | +2.80 | 57.7 % | 0.0163 |
| G2 comprar a las 03:00 | 2010–2015 | 365 | +5.62 | +8.84 | 64.7 % | 0.0000 |
| G2 comprar a las 03:00 | **2004–2015, decide** | 731 | +4.30 | +5.81 | 61.1 % | 0.0000 |
| G2 comprar a las 03:00 | 2016–2024, ya visto por el autor | 534 | +4.34 | +4.22 | 65.7 % | 0.0000 |

## Veredicto (Holm al 5 % sobre dos)

- G1 vender a las 09:55: **no pasa**
- G2 comprar a las 03:00: **PASA**; barra dura (p < 0.0009): sí

## Antes de costos (pb; solo describe)

| idea y años | casos | bruto | costo | salta el stop |
|---|---:|---:|---:|---:|
| G1 vender a las 09:55 · 2004–2009 | 421 | +3.62 | 2.05 | 16.6 % |
| G1 vender a las 09:55 · 2010–2015 | 418 | +1.83 | 1.29 | 11.7 % |
| G1 vender a las 09:55 · 2016–2024 | 635 | +2.30 | 0.51 | 16.1 % |
| G2 comprar a las 03:00 · 2004–2009 | 366 | +4.84 | 2.05 | 0.0 % |
| G2 comprar a las 03:00 · 2010–2015 | 365 | +10.13 | 1.29 | 0.0 % |
| G2 comprar a las 03:00 · 2016–2024 | 534 | +4.73 | 0.51 | 0.0 % |

## Datos

- USD/JPY por minuto, precio de venta (HistData); días hábiles de la bolsa de Japón
