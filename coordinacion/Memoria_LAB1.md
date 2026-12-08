# Memoria experimental para Claude Code

El módulo se conecta a la salida de LAB-1 y funciona sin credenciales. Desde la rama que contiene el laboratorio y este cambio, ejecuta en la raíz del repositorio

```powershell
uv run --locked python -m demos.memoria_lab
uv run --locked pytest tests/test_memoria_lab.py -q
```

La demo usa una base temporal, precios ficticios y el calendario NYSE. Obtuvimos 898 operaciones con semilla 42, 885 de diseño y 13 de validación apartadas. Una segunda carga agregó cero filas. El nombre SPY selecciona el supuesto de costos de LAB-1. No se usaron precios de SPY.

## Acoplamiento opcional

En una ejecución de investigación independiente, conserva por activo la salida de operaciones, el cierre diario y el calendario NYSE esperado. Registra desde un único escritor después de reunir los resultados de los procesos paralelos. Ejemplo para la carpeta local ignorada por Git

```python
from pathlib import Path
from probable.memoria_lab import registrar, resumen

ruta = Path("salidas/memoria_lab1.sqlite")
ruta.parent.mkdir(exist_ok=True)
conteo = registrar(ruta, version, simbolo, ops_activo, d["cierre"], dias_nyse)
tabla = resumen(ruta, version, "2022-01-01T05:00Z")
```

- Usa una versión que identifique código, datos, reglas de contexto y costos. La clave supone como máximo una operación por versión, activo, estrategia y sesión de señal. Repetir una fila idéntica es seguro. Una contradicción revierte el lote completo.
- Pasa fechas locales de sesión de tipo date y entradas y salidas con zona horaria. El calendario independiente debe cubrir todo el intervalo. Comprueba de antemano que las sesiones tengan barras completas y cierres disponibles. El módulo no conoce retrasos de publicación ni revisiones posteriores.
- La memoria guarda el retorno neto r de cada operación de diseño. No guarda la referencia calculada con todo el periodo ni usa validación para actualizarse. Separa los cruces y rechaza la prueba final. La consulta exige una salida estrictamente anterior al corte. Es una reconstrucción histórica según la hora simulada, sin certificación de cuándo se recibió cada dato.
- Para cada señal usa hasta el cierre de la sesión anterior. Divide la suma de 20 retornos logarítmicos por la suma de sus magnitudes. Por encima de 0,30 clasifica como alcista y por debajo de −0,30 como bajista. El resto es lateral. Compara la desviación de esos retornos con la de los 20 anteriores. Si faltan cierres en esas 41 sesiones necesarias, conserva la categoría sin_historia.
- Los periodos y umbrales del contexto son hipótesis exploratorias. La media es por operación, no representa rentabilidad de cartera. Los conteos pueden incluir operaciones correlacionadas. No usar estas categorías para elegir ganadores de LAB-1, entrenar con validación ni modificar señales. Antes de evaluar otro modelo, registrar criterios, referencia y periodo nuevo.

Siguiente comprobación local para Claude Code. Cuadrar nuevas más repetidas más cruces más validación con el total de filas por activo y repetir la carga sin agregar registros. Mantener el informe oficial de la tanda separado de esta exploración.
