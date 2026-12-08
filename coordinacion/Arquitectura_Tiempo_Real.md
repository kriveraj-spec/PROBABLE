# PROBABLE · Decisiones en tiempo real

Propuesta v0.1 para revisión de Rivera y Claude. Solo diseño de simulación. No activa procesos, alertas ni acceso a intermediarios. Complementa [G01](../investigacion/G01.md).

## Qué debe resolver en el momento

En una sesión de una hora, Rivera necesita saber si debe mirar el gráfico ahora, qué cambió y cuánto tiempo sigue vigente el aviso. La disponibilidad de Rivera y el horizonte del experimento son relojes distintos. Si G01 exige cuatro horas y el equipo solo estará disponible una, el agente debe advertir la diferencia. Puede registrar la señal para evaluarla después, pero no prometer vigilancia durante la desconexión.

## Vigilancia, análisis y evaluación

| Ciclo | Cuándo se activa | Trabajo |
|---|---|---|
| Vigilancia | Cotización, ejecución simulada, pérdida de conexión o vencimiento | Revisar posiciones, integridad de datos y riesgos. Emitir avisos críticos aunque falle el modelo de lenguaje. |
| Análisis | Cierre confirmado de vela o evento nuevo | Actualizar el contexto y decidir si corresponde esperar, descartar o registrar una entrada simulada. |
| Evaluación diferida | Cuando vence una predicción y ya hay datos válidos | Medir el resultado y la alternativa de esperar. Ejecutar fuera del ciclo de vigilancia. |

### De una observación a una decisión

1. **Percepción.** Registrar activo, plaza, proveedor, intervalo, apertura, máximo, mínimo, cierre, volumen y horas UTC de cierre, recepción y disponibilidad. Deduplicar. Marcar retrasos y huecos de sesión según el calendario. Una vela en formación puede verse, pero no confirma G01.
2. **Interpretación.** Calcular la resistencia con las 20 barras previas. Usar solo periodos horarios y diarios disponibles al decidir. Si la última hora sigue abierta, usar la anterior. Para SPY, comparar volumen por hora de Nueva York. Para BTC, separar día laboral y fin de semana en UTC. Mantener cada fuente separada.
3. **Predicción.** En el piloto solo hay reglas experimentales. Mostrar «probabilidad sin calibrar» hasta validar un modelo con datos posteriores. Conservar la hipótesis, el horizonte, las alternativas y la versión usada. Noticias o modelos de texto pueden aportar contexto con fuente y hora, sin modificar la regla congelada.
4. **Decisión.** Priorizar incidentes y posiciones abiertas. Para abrir una posición ficticia deben existir datos vigentes, límites de exposición definidos, saldo simulado, horizonte completo y cotización ejecutable posterior a la decisión. Si faltan límites, registrar solo la observación. Una señal y una ejecución son registros diferentes.
5. **Memoria.** Conservar cada versión de la decisión y vincular el resultado posterior mediante un identificador. Una clave formada por estrategia, versión, activo, plaza, cierre y tipo de evento impide repetir avisos. Para predicciones prospectivas sellar el hash antes de comenzar la ventana evaluada. Si la constancia externa llega tarde, clasificar el caso como retrospectivo.
6. **Mejora.** Evaluar después del vencimiento. Comparar con efectivo, todas las rupturas y un control fijo de igual frecuencia por franja. Frente a noticias o nuevos modelos, probar una sola modificación por ronda con los mismos datos. Registrar también retrocesos. Ningún candidato sustituye al vigente sin revisión de Rivera.

## Estados de una posición simulada

| Estado | Evento | Respuesta |
|---|---|---|
| Sin posición | La mecha cruza, el cierre queda debajo | Esperar. Guardar el rechazo sin simular compra. |
| En observación | Ruptura confirmada, falta cotización | Esperar hasta la caducidad definida. Si vence, descartar la entrada. |
| Pendiente | Ejecución parcial | Vigilar solo la cantidad confirmada. No reenviar el total. |
| Abierta | Cambia la tendencia | Actualizar el riesgo. En G01 respetar la salida fija. Evaluar la salida anticipada en otro experimento. |
| Cualquier estado | Datos vencidos o desconexión | Bloquear entradas y avisar si hay exposición. Preservar la última posición conocida, sin asumir cierre. |
| Recuperación | Regresan conexión o equipo | Conciliar cantidades, órdenes y saldo. Recuperar huecos. No ejecutar señales vencidas ni inventar precios de salida. |
| Cerrada | Salida confirmada | Registrar costos y resultado. Si falta el precio del horizonte, marcar evaluación incompleta. |

## Ejemplo ficticio para la primera prueba

En hora de Lima, a las 10:14 el precio toca 100,70 sobre una resistencia de 100. El programa espera. A las 10:15 recibe la vela cerrada en 99,30 y descarta la ruptura. A las 10:30 otra vela cierra en 100,80 y el volumen relativo alcanza 1,7. Bajo el umbral provisional de 1,5 se detecta una señal. La última cotización llegó antes de decidir, por lo que todavía no hay ejecución.

> **10:30 · SIMULACIÓN · ESPERAR**  
> Cierre por encima de 100 con volumen 1,7 veces el habitual. Falta una cotización nueva. Sin posición confirmada. Próxima revisión al recibir precio o vencer la señal.

Si se simula entrada a las 10:30:03, el horizonte de cuatro horas finaliza a las 14:30:03. Si el equipo pierde conexión, nunca mostrar que la posición está protegida. Un proceso local apagado no puede avisar de su propia caída. La supervisión externa queda pendiente.

## Criterios para aceptar la primera demostración

- Reproducir el mismo flujo dos veces, incluso con reinicio intermedio, sin duplicar posición ni alerta.
- Cambiar las velas futuras y comprobar que las decisiones anteriores permanecen idénticas.
- Inyectar una vela horaria incompleta, una cotización atrasada y una noticia repetida. Ninguna debe originar una entrada indebida.
- Deshabilitar la IA de texto y verificar que siguen funcionando la vigilancia local y el registro de incidentes.
- Medir por separado retraso del proveedor, tiempo de cálculo y entrega del aviso. Informar mediana, percentil 95, número de eventos y alertas omitidas.
- Evaluar G01 sin alterar sus salidas por cambios de contexto. Diferenciar una buena ejecución de una estrategia rentable.

## Cuestiones previas a la implementación

Fijar la caducidad de las señales y de las cotizaciones según fuente y horario. Verificar cobertura de barras y cotizaciones por plaza. Acordar límites de cartera ficticia y conducta al terminar la sesión. Estos parámetros siguen abiertos. El borrador no presupone una cuenta activa ni disponibilidad continua.
