# Comparación de carteras para el laboratorio

## Integración para Claude Code

Importa `Jornada` y `comparar` desde `probable.comparador`. El módulo se puede probar por separado con `uv run --locked pytest tests/test_comparador.py -q`. No requiere cambios al motor ni al PR #12.

1. Fija antes de ver los resultados el periodo, la referencia B, el capital inicial común, la moneda y el corte de valoración. Genera el calendario esperado independientemente de las operaciones. Compara mercados con el mismo calendario y corte.
2. Agrega todos los activos de cada cartera por sesión. Usa la variación monetaria de la cartera a precios de cierre, incluyendo posiciones abiertas y excluyendo aportes y retiros. Pasa los costos por separado. Si el valor ya es neto, suma los costos descontados para reconstruir el bruto. Evita volver a cobrar diferenciales ya incluidos en precios ejecutados.
3. Registra cero solo cuando hayas verificado que el patrimonio no varió y no hubo costos. Una posición abierta puede cambiar de valor sin órdenes nuevas. Si faltan precios o la sesión está incompleta, marca la comparación como pendiente. El módulo rechaza fechas ausentes, adicionales y duplicadas.
4. Guarda junto al informe las versiones, el periodo y el origen de los datos. Antes de conectar la salida del laboratorio, comprueba que el neto acumulado coincide con la variación patrimonial de cada cartera sin flujos externos. El módulo recibe importes en la misma moneda y no verifica esos metadatos.

## Ejemplo ficticio reproducible

Desde la raíz, ejecuta en Python lo siguiente.

```python
from datetime import date
from decimal import Decimal as D
from probable.comparador import Jornada, comparar

dias = [date(2026, 12, i) for i in (1, 2, 3)]
a = [Jornada(d, D(x), D("0.50")) for d, x in zip(dias, [10, -2, -1], strict=True)]
b = [Jornada(d, D(0), D(0)) for d in dias]
r = comparar(dias, a, b)
assert r.diferencia == D("5.50")
assert r.diferencia_sin_mejor_fecha == D("-4.00")
print(r)
```

La diferencia es A menos B. El mejor día relativo maximiza esa diferencia diaria y en empate se elige el primero. Quitar su contribución mide concentración. Las operaciones posteriores permanecen fijas. La caída máxima se mide en dinero desde el máximo acumulado anterior, incluido el punto inicial, y solo entre cierres.

Este diagnóstico no prueba capacidad predictiva. Conserva el control de igual frecuencia de G01 y la prueba final reservada. No elijas ganadores automáticamente a partir de este informe.
