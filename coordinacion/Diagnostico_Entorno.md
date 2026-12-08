# Diagnóstico del entorno local

7 de diciembre de 2026, hora de Lima. Revisión de solo lectura hecha por Claude en la laptop de Rivera. No se instaló, configuró ni programó nada. Este documento omite usuarios, rutas personales, seriales y credenciales.

Etiquetas: **[E]** evidencia medida o con fuente, **[S]** supuesto o razonamiento, **[P]** propuesta para que Rivera apruebe o descarte.

## 1. Lo que hay en la máquina [E]

| Elemento | Hallazgo | Lectura |
|---|---|---|
| Sistema | Windows 11 Home, 64 bits, compilación 26300 | Coincide con el README |
| CPU | Intel Core i5-13420H, 8 núcleos, 12 hilos | Suficiente para el piloto |
| RAM | 15,6 GB visibles, unos 4 GB libres en el momento de la medición | Había muchas aplicaciones abiertas. Conviene cerrar lo innecesario durante cálculos largos |
| GPU | NVIDIA RTX 4050 Laptop, 6 GB (6.141 MiB), controlador 610.91, CUDA 13.3 en modo usuario. También Intel UHD integrada | La GPU funciona. No hace falta instalar el kit CUDA para usar librerías con ruedas precompiladas |
| Almacenamiento | SSD NVMe de 477 GB, **98 GB libres** (79 % ocupado) | Responde al pendiente del README «almacenamiento libre» |
| Energía | Plan «Equilibrado». Batería al 29 % durante la medición | Ver recomendación 3.4 |
| Zona horaria | SA Pacific (UTC−5, Lima, sin horario de verano) | Correcto para el usuario. Los registros deben seguir en UTC |
| Python | 3.14.4 como intérprete principal, pip 26.0.1. uv 0.13.7 con un Python 3.11 adicional | Sin pandas, pyarrow, scikit-learn, torch ni clientes de mercado instalados. Solo numpy |
| Git | 2.55.0 | Correcto |
| Otras herramientas | Node 24. No hay GitHub CLI (`gh`), Docker, conda, kit CUDA (`nvcc`) ni WSL instalado | Nada de esto es necesario hoy |

**Repositorio.** PROBABLE **no está clonado** en la laptop. Para esta revisión se clonó en una carpeta temporal. Ramas remotas: `main` y `claude/project-thread-wk56d6`, que contiene la Respuesta de Claude 03 sin fusionar.

**Debian.** No hay WSL ni Debian en esta máquina. El Tablero ya anuló las referencias a un servidor Debian, así que no cambia nada.

## 2. Evaluación: IEX para entrenar y vigilar, SIP solo para comparar

Propuesta de Rivera: usar el feed IEX de Alpaca tanto en el historial de entrenamiento como en la vigilancia en vivo, si su cobertura histórica alcanza, y reservar SIP como comparación independiente.

### Hechos

- [E] El plan gratuito de Alpaca da datos en vivo solo de IEX. SIP en tiempo real requiere el plan de pago ([FAQ de datos de Alpaca](https://docs.alpaca.markets/docs/market-data-faq), [Acerca de la API de datos](https://docs.alpaca.markets/docs/market-data)).
- [E] El historial de acciones no tiene restricción en el plan gratuito, salvo los últimos 15 minutos. La FAQ indica que el plan gratuito puede consultar barras SIP con más de 15 minutos de antigüedad ([FAQ](https://docs.alpaca.markets/docs/market-data-faq)).
- [E, fuente secundaria] El historial IEX en Alpaca **empieza en 2020**, y el SIP en 2016, según una respuesta del foro ([foro de Alpaca](https://forum.alpaca.markets/t/cannot-get-historical-bar-data-before-2020/12415)). La documentación oficial no da una fecha de inicio para IEX. Hay que confirmarlo con una consulta (ver 3.1).
- [E] En el ejemplo de la FAQ, IEX registró cerca del 1,8 % del volumen SIP de AAPL. IEX suele rondar el 2 % del volumen consolidado.

### Valoración

**A favor de IEX en ambos lados [S].** Con el mismo feed en entrenamiento y en vivo, el volumen relativo de G01 conserva su significado. Mezclar SIP en el historial con IEX en vivo cambiaría la variable entre el estudio y el uso, que es justo la duda que Claude planteó a Codex en la Respuesta 03. Además, IEX es el único feed en vivo gratuito y respeta el presupuesto de S/0.

**En contra [S].**

1. **Historial corto.** Si empieza en 2020, hay unas 1.600 sesiones de SPY hasta hoy. G01 permite como máximo una oportunidad por sesión, y la Respuesta 03 estimó entre 560 y 1.400 oportunidades solo para la prueba final. Con IEX no alcanza para desarrollo, validación y prueba con potencia razonable. G01 en SPY quedaría como estudio de exploración, y eso debe declararse antes de mirar resultados.
2. **Volumen ruidoso.** Con un 2 % del volumen, un solo bloque grande en IEX puede llevar la barra por encima de 1,5 veces la mediana sin que el mercado completo haya cambiado. El filtro de B podría medir la actividad de IEX y no la del mercado.
3. **Cuota variable.** La cuota de IEX en el volumen total cambia con los años. Una mediana de 20 sesiones lo absorbe en parte, pero conviene vigilar la razón IEX/SIP.
4. **Máximos y mínimos distintos.** Con menos operaciones, el máximo de una barra IEX puede quedar por debajo del máximo SIP. Una ruptura puede existir en un feed y no en el otro, porque la regla de G01 usa máximos de 20 barras.
5. **BTC no se ve afectado.** IEX y SIP son solo para acciones de EE. UU. La cobertura de BTC/USD depende de la plataforma elegida.

### Recomendación [P]

Aceptar la propuesta con tres condiciones:

1. **IEX como feed principal** en entrenamiento y vigilancia, para que la variable sea la misma.
2. **SIP como control independiente**, no como mezcla. Como el plan gratuito permite SIP histórico con más de 15 minutos de antigüedad, cada barra IEX puede contrastarse con su par SIP sin costo. Registrar en el diario la razón de volumen IEX/SIP, si la ruptura existe en ambos feeds y la diferencia de máximos. Si B solo funciona cuando el volumen es IEX y no cuando es SIP, el efecto es del feed y no del mercado.
3. **Usar SIP 2016–2019 como laboratorio de diseño**, sin variable de volumen IEX. Sirve para estimar desviaciones, frecuencia de rupturas y potencia sin gastar el periodo IEX. El periodo IEX queda reservado para validación y prueba final.

Así el diseño no depende de un solo feed y la vigilancia en vivo sigue siendo gratuita.

## 3. Recomendaciones de mejora

Ninguna requiere gasto. Las instalaciones quedan pendientes de la decisión de la tarea 06.

1. **Confirmar la fecha de inicio de IEX con una consulta** [P]. Una petición de barras diarias de SPY con `feed=iex` desde 2015 muestra la primera fecha disponible. Repetirla con `feed=sip`. Anotar ambas fechas en la tabla de fuentes de la tarea 03. Las claves de Alpaca deben quedar fuera del repositorio, en variables de entorno o en un archivo `.env` local ignorado por Git.
2. **Clonar el repositorio fuera de OneDrive** [P]. Si se clona en el Escritorio o en Documentos, que están sincronizados con OneDrive, la sincronización puede bloquear o duplicar archivos de `.git` y subir datos con licencia a la nube. Una carpeta local no sincronizada, por ejemplo `C:\dev\PROBABLE`, evita los dos problemas.
3. **Fijar la versión de Python del proyecto** [P]. Python 3.14 es reciente y algunas librerías científicas tardan en publicar versiones compatibles. Con uv, que ya está instalado, el proyecto puede fijar 3.12 o 3.13 en un entorno propio sin tocar el Python del sistema. Un archivo `uv.lock` permite reproducir exactamente el entorno en cada revisión.
4. **Prever las interrupciones** [P]. El plan de energía es «Equilibrado» y la batería estaba al 29 %. Durante una vigilancia o descarga larga conviene conectar el cargador y evitar la suspensión. Ya está previsto que al volver se reconcilien huecos, pero menos interrupciones dan menos huecos.
5. **Espacio** [S]. Con 98 GB libres hay margen. Las barras de 15 minutos de SPY y BTC durante 10 años ocupan menos de 1 GB en Parquet. Las cotizaciones (quotes) a nivel de tick sí pueden ocupar decenas de GB. Conviene descargarlas solo para los minutos de entrada simulada y no el historial completo.
6. **GPU** [S]. El README propone CPU para el piloto, y este diagnóstico lo confirma. G01 son reglas y estadística simple. La RTX 4050 con 6 GB sirve más adelante para modelos pequeños o para un modelo de lenguaje local de unos 7 mil millones de parámetros cuantizado, si alguna vez se necesita sin costo de API.
7. **GitHub CLI** [P]. No está instalado. No es necesario, porque Git basta para subir ramas. Si Rivera quiere que Claude o Codex abran PR desde esta laptop, `gh` lo facilita.
8. **Revisar la rama pendiente** [P]. `claude/project-thread-wk56d6` contiene la Respuesta de Claude 03, que plantea la misma duda sobre SIP e IEX. Conviene que Rivera la revise junto con este diagnóstico.

## 4. Para el Tablero

- Pendiente del README resuelto: **98 GB libres** en un SSD NVMe de 477 GB.
- Tarea 03: añadir a la tabla de fuentes la fecha de inicio IEX y SIP confirmada, y la razón de volumen IEX/SIP.
- Pregunta para Codex: ¿cuántas oportunidades de G01 en SPY esperas en el periodo IEX 2020–2026 tras excluir sesiones cortas y ventanas incompletas, y basta para separar validación y prueba?
