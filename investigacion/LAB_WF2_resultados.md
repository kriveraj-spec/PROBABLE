# LAB-WF2 · resultados

Generado por `herramientas/labwf2.py`. Plazos de 20, 40 y 60 sesiones. Netos de costos y sin lo que da un día cualquiera.

2907 ideas al azar; cada año eligió entre 2 y 73.

| Grupo | Operaciones | pb por operación | p | 2000–11 / 2012–24 | Contra no elegidas | p | Años a favor |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Todo (decide)** | 9614 | +33.3 | 0.0689 | +34.3 / +32.3 | +44.6 | 0.0227 | 15/25 |
| Un activo | 3641 | +104.6 | 0.0013 | +76.4 / +127.8 | +110.6 | 0.0006 | 15/24 |
| Canasta | 5973 | -24.8 | 0.9400 | +0.9 / -50.2 | -12.5 | 0.7838 | 10/25 |

**No pasa.**

## Control después de ver el resultado: 48 mercados inventados

`python -m herramientas.labwf2 azar`: el mismo estudio con precios sin memoria, donde nadie puede ganar más que un día cualquiera.

| Grupo | Precios reales | Precios inventados | Falsas alarmas (debían ser 5 %) |
|---|---:|---:|---:|
| Todo | +33,3 pb | +27,4 pb | 40 % |
| Un activo | +104,6 pb | +78,4 pb | 50 % |
| Canasta | −24,8 pb | −5,9 pb | 0 % |

La ganancia aparente es de la medida, no del mercado. Al restar el promedio de una ventana corta, entrar después de una baja parece bueno aunque no lo sea, y el filtro elige justo esas ideas. Con plazos de 1 a 5 sesiones casi no pasa: la misma cuenta en LAB-WF1 da −0,1 pb contra lo no elegido y ninguna falsa alarma en 24 mercados, así que aquel resultado se mantiene.
