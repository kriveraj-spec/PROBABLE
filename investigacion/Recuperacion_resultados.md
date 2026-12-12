# Retirada de alertas · 12 de diciembre de 2026

**Decisión.** Descartar F2 y F3. F1 continúa como diagnóstico experimental. La liga de dirección LAB-42 de Claude conserva sus reglas prospectivas. Aquí se evalúa si falla el intervalo de dos horas en cualquiera de sus extremos, sin emitir una recomendación de dirección.

## Evidencia

El [protocolo F2](Recuperacion_F2.md) se fijó en bbe1133 y el [F3](Recuperacion_F3.md) en e5e8041 después de descartar F2. Se ejecutaron 8.000 y 12.000 trayectorias de 120 días respectivamente, con semillas distintas. Cada escenario compara una variante y F1 sobre idénticos datos. Las recaídas de F2 usan una pausa fija y las de F3 una pausa variable. No comparar directamente ambas variantes como si fueran una misma muestra.

| Variante | Escenario | Menos alertas en recuperación, pp | Detección perdida, pp | Cumple ambos límites |
|---|---|---:|---:|---|
| F2 | Moderado | 8,21 | 1,93 | Sí |
| F2 | Fuerte | 20,76 | 0,04 | Sí |
| F2 | Recaída | 19,75 | 7,75 | No |
| F3 | Moderado | 1,06 | 0,03 | No |
| F3 | Fuerte | 6,18 | 0,002 | Sí |
| F3 | Recaída | 6,11 | 1,53 | Sí |

Ambas pasaron el control estable. Se exigían más de cinco puntos de reducción y como máximo tres de pérdida incluso con el margen de tres errores estándar. Las simulaciones modelan fallos correlacionados dentro de una sesión. No modelan liquidez, ejecución, beneficios ni todos los cambios posibles del mercado. Los márgenes describen incertidumbre Monte Carlo bajo esos supuestos.

En SPY de diseño, F2 habría retirado 19 de 102 alertas, con 7,31 % de fallos medios en las retiradas frente al 18,27 % en las 83 conservadas. Este resultado retrospectivo favorable no revierte el fallo por recaídas. F3 no volvió a utilizar SPY. Los resultados de F1 se reprodujeron tras compartir el cálculo de fallos diarios. El efecto original de F1 en SPY no supera el ajuste adicional conservador por los 16 activos previstos (p de 0,532 y 0,288). No hay confirmación independiente.

## Repetición

Desde la raíz de esta rama, con las dependencias ya instaladas, la primera orden audita los archivos SIP originales de la carpeta y procesa únicamente los íntegros, sin utilizar datos a partir de 2022. Conservar cada salida por separado. El diario de A1 compara las repeticiones de la misma especificación. Los archivos de salida no se sobrescriben.

```powershell
uv run --offline --locked python -m herramientas.recuperacion_2h datos --salida salidas/replica_F2_local.json
uv run --offline --locked python -m herramientas.confirmacion_f3
uv run --offline --locked pytest tests/test_recuperacion.py tests/test_fiabilidad.py
```

[Resultado F2](../coordinacion/F2.json) y [resultado F3](../coordinacion/F3.json). Solo se dispuso aquí de SPY. Los otros 15 activos constan como ausentes. No publicar archivos de mercado. Comparar la réplica de los demás activos antes de formular otra variante. Evitar seguir cambiando umbrales sobre el mismo histórico. Las dos corridas repetidas coincidieron con SQLite. Pasaron 115 pruebas en los 12 archivos ejecutados, incluidas equivalencia con F1 y perturbación del futuro.
