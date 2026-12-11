# Réplica y aprendizaje entre activos a dos horas

Protocolo exploratorio del 11 de diciembre. Las pruebas anteriores ya usaron SPY. La pregunta principal es cuánto cambia el resultado cuando un activo puede consultar experiencias de otros en la misma franja, con una sola posición para toda la cartera. Se evalúa también si conviene esperar cuando ninguna estrategia ha mostrado ventaja reciente.

- Reproducir desde barras SIP de 15 minutos con el lector del PR 84, entrenamiento desde 2016 y evaluación 2018–2021. Mantener el corte exclusivo de enero de 2022. Documentar el universo pedido y el realmente procesado. Los 16 símbolos de la comparación son los de `senales_negociacion.CLAUDE`.
- Comparar la política de episodios con autocrítica y revisión de salida sobre su propio activo y sobre la memoria compartida. La cartera elige a la primera hora con señal, desempata por margen estimado y símbolo, y reserva las dos horas aunque cierre antes. El efecto de compartir se estima por diferencias diarias pareadas con intervalo descriptivo del 95 % en 4 000 remuestreos de bloques circulares de 20 sesiones. Si solo hay un activo no se estima transferencia.
- Probar un selector de estrategias. Cada día, antes de abrir, elige entre efectivo, el modelo lineal corregido y las estrategias de episodios individual y compartida, cada una con y sin autocrítica. Las dos variantes sin filtro mantienen dos horas. Cada estrategia simula su propia cartera aun cuando el selector no la elija. Todas usan costos del laboratorio. Exigir 126 jornadas previas, al menos 12 jornadas con operaciones y rendimiento positivo después de quitar la mejor sesión y restar un error estándar de la media. El error estándar es una penalización heurística. Conservar la mayor puntuación positiva, y efectivo si ninguna cumple. Desempate por orden fijo.
- Comparar neto por sesión, meses operados, peor caída acumulada sobre nominal fijo, costos y préstamo dobles, y resultado sin el mejor mes. Incluir efectivo. La revisión es de investigación. Una ventaja en este tramo explorado requiere réplica posterior.

El informe reproducible incluirá solo resultados agregados, identificadores de los datos de diseño y del código. Las barras y los diarios detallados quedan locales.

## Relevo para Claude Code

Desde la raíz de la rama del PR 84, ejecutar con los parquets SIP de 15 minutos disponibles en la carpeta datos. El comando genera el análisis desde las barras originales. También admite rutas explícitas a los parquets o un ZIP de barras.

```powershell
uv run --locked python -m herramientas.replicar_2h datos
```

Para ejecutar y entregar la réplica en GitHub en un solo paso, usar esta variante cuando se quiera publicar el agregado.

```powershell
uv run --locked python -m herramientas.replicar_2h datos --compartir
```

El comando guarda el diario detallado en `salidas/replicas_2h/<id>`. Genera `resumen.md` y `resultados.json` bajo `coordinacion/replicas_2h/<id>`. La opción de compartir usa las credenciales Git ya configuradas para el origen de PROBABLE y crea una rama independiente `replicas-2h/<id>` con esos dos archivos. Se pueden consultar desde GitHub sin descargar el historial privado. El identificador depende del agregado, incluidos los datos y código utilizados. Si la rama ya contiene lo mismo, se reutiliza. Si el contenido difiere, se detiene. Requiere que el equipo con los datos ejecute el comando. No se inicia una sesión de Claude desde GitHub.

Para comparar corridas, revisar en el JSON la huella del código, las huellas de los símbolos comunes, las versiones de Python y las dependencias. La comparación de memoria individual frente a compartida utiliza la misma lista de activos en una corrida. Si falta una sesión de evaluación o se repite un símbolo, el proceso se detiene. Los datos de mercado y el diario quedan en el equipo que entrenó.

## Resultado local

[Informe agregado de SPY](../replicas_2h/c46362b9f4568fb8/resumen.md). En 1 008 sesiones, el selector mantuvo efectivo. Descontando 126 sesiones de calentamiento, faltó actividad en 34 y en 848 ninguna estrategia tuvo puntuación positiva. La decisión obtuvo el mismo resultado que el efectivo. En 120 sesiones alguna alternativa habría ganado y ninguna habría perdido. En 171 ocurrió lo contrario. El recuento es retrospectivo.

La lógica se comprobó en 49 pruebas del laboratorio, incluida la asignación con 16 activos artificiales. La publicación y sus reintentos se probaron con un repositorio Git temporal. Se ejecutó la ruta conjunta con dos series de precios generadas y queda pendiente la prueba con los demás históricos SIP reales. La publicación del agregado de SPY en el PR usa la rama del laboratorio.

## Datos incompletos

Con `--parcial` el programa comprueba las velas regulares del calendario NYSE de 2016 a 2021 antes de entrenar cada símbolo. Si falta alguna, excluye el símbolo completo y registra las cantidades de velas y jornadas afectadas. La exclusión puede cambiar el universo y sesgar la comparación hacia los activos con mejor cobertura. Revisar la lista de exclusiones antes de interpretar una réplica. Los símbolos repetidos y las barras inválidas siguen deteniendo la corrida.

## Reintentar una publicación

Si el informe ya se guardó, ejecutar `uv run --no-project python -m herramientas.compartir_replica ID` desde la raíz de la copia que lo generó. Sustituir ID por el identificador de 16 caracteres o la ruta de la carpeta. La utilidad verifica el identificador del JSON y reconstruye el resumen sin consultar datos de mercado. Si falta el nombre o correo de Git, se completa solo para ese commit con la identidad de laboratorio PROBABLE y replicas@probable.invalid. La autenticación sigue a cargo del usuario de GitHub configurado en el equipo.
