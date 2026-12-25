# Práctica por sesión · revisión del 24 de diciembre de 2026

Partimos de 3531fac5. Se conserva el [protocolo LAB-PR1](../investigacion/LAB_PR1.md). La mejora afecta solo a la práctica de predicciones tras integrar esta rama. Los informes históricos, la liga LAB-42, la cuenta simulada y las órdenes quedan intactos.

## Qué se corrigió

La práctica histórica aprende una vez por sesión de emisión y plazo. La versión en vivo agrupaba únicamente las filas que vencían en esa ejecución. Dos turnos que vencían en dos ejecuciones distintas contaban dos veces. Además, el segundo turno podía recibir un modelo distinto tras el resultado del primero. El número de veces que corría el programa cambiaba los pesos.

Ahora se espera al cierre de la sesión objetivo, incluso para una hora. Si se omitió la ejecución de cierre, la próxima ejecución válida recoge las sesiones ya terminadas que conserva la ventana de datos. Se reúnen los turnos de cada fecha y plazo antes de actualizar. La regla de mínimo de observaciones por pregunta sigue vigente. El modelo conserva los pesos anteriores. Si antes de la migración una fecha y plazo ya tenía algún turno calificado, completa las etiquetas pendientes sin otra actualización. Es una decisión conservadora, pues el diario antiguo no indica qué actualizaciones superaron el mínimo. No se revierten sobreponderaciones antiguas.

Ejemplo sintético con un rasgo constante, 15 activos y tres turnos con etiquetas +1, +1 y −1. Aplicando tres veces Maestro.aprender se obtienen tres votos y p = 0,501970. Reuniendo las 45 filas se obtiene un voto y p = 0,500664. Demuestra la diferencia de pesos. No mide rentabilidad.

## Calidad de la predicción

- La referencia para superar al grupo se guarda al emitir. Emplea el signo mayoritario de resultados con vencimiento documentado estrictamente anterior al día actual. En empate o sin historia usa sí. Para dirección absoluta la referencia es siempre sube. El marcador anterior usaba la mayoría del mismo conjunto que calificaba.
- El nuevo cuadro compara observaciones emparejadas y da a cada fecha el mismo peso. Informa la diferencia de acierto en puntos porcentuales y el error cuadrático de las probabilidades respecto al resultado binario (Brier). Un 50 % constante obtiene 0,25. Un empate de probabilidad no recibe acierto. Se excluyen resultados sin precio o sin dirección. El cuadro por herramienta conserva la mayoría retrospectiva y se identifica como descriptivo.
- Las referencias se guardan hacia adelante. Las filas antiguas sin referencia no participan en el nuevo cuadro. No se reconstruyen ventajas con datos conocidos después. La fecha local de escritura no acredita por sí sola la publicación antes del evento.
- Una operación observada antes de empezar el turno, posterior a la emisión, sin zona horaria o con precio inválido no sirve para registrar una predicción. Se exige la vela de cierre programada, incluso en jornadas cortas. Un dato ausente no se sustituye por una vela más antigua. Una etiqueta ausente al calificar queda sin puntuación.
- Se comprueba la forma de los datos y se rechazan duplicados antes de entrenar. Al guardar se prepara el estado con una huella del diario, se reemplaza el diario y después se confirma el estado. Un reinicio posterior al segundo paso recupera la memoria preparada. Si se detecta discrepancia hay que preservar y reconciliar los archivos. Al migrar desde una versión sin huella, la pareja antigua no puede verificarse retroactivamente.

## Reproducción

Desde la raíz y con dependencias instaladas, usar estas órdenes sin datos privados ni conexiones de mercado.

```powershell
uv run --offline --locked pytest -o addopts='' -q tests/test_practica.py tests/test_practica_control.py tests/test_practica_archivos.py
uv run --offline --locked ruff check herramientas/practica.py probable/practica_control.py probable/practica_archivos.py tests/test_practica.py tests/test_practica_control.py tests/test_practica_archivos.py
```

La prueba de equivalencia simula 48 sesiones, 15 activos, tres turnos, cinco plazos y dos preguntas, dejando la primera sesión como contexto. Compara las probabilidades y matrices de aprendizaje en memoria con la ruta histórica bajo entradas idénticas. Las diferencias reales de proveedor, redondeo al guardar y precio de entrada siguen existiendo. La prueba con reloj y proveedor simulados verifica el archivo de estado al cambiar de día. Otras pruebas simulan fallos antes y después del reemplazo del diario y durante el primer guardado vacío.

El guardado supone un único proceso escritor y que se conserve el archivo pendiente durante la recuperación. No cubre dos procesos simultáneos, corrupción de disco ni una pérdida de la carpeta de trabajo. El informe Markdown queda fuera de la transacción. Para revertir, restaurar conjuntamente el diario y el estado de la misma copia con el proceso detenido, sin mezclar pendientes de otras versiones.

Próxima revisión prospectiva sugerida al reunir 60 sesiones completas por plazo. Comparar acierto, Brier y cobertura de datos por sesión. Evitar elegir el plazo ganador a partir de este cuadro. LAB-PR2 ya mostró que mejorar el acierto relativo puede coexistir con pérdidas después de gastos.
