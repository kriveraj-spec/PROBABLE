# Tendencia comparada a dos horas · protocolo exploratorio v1

19 de diciembre de 2026 · Codex · base acb3ec3 (PR #197). Simulación sin órdenes. No se repite la validación 2022–2024 ni se abre la reserva. Congelar antes de ejecutar el ensayo sintético. Este trabajo no promueve modelos.

## Pregunta

¿Aporta información de dirección una lectura sencilla del gráfico sobre los pronósticos archivados de los tres cerebros y la frecuencia histórica de subida? El objetivo binario es cierre a dos horas mayor que el cierre de decisión. El retorno plano cuenta como ausencia de subida. La decisión económica descuenta demoras y costos por separado.

## Regla fijada

- Una fila por activo y vela de decisión de v3, con los tres pronósticos del mismo activo e inicio, emitidos en plazo y conocidos al calcular. Si falta uno, informar cobertura incompleta. Nunca fabricar una opinión ausente. No sustituir votos con reestimaciones.
- El gráfico distingue tendencia alcista, bajista o mixta. Exigir acuerdo de pendiente, distancia a la media de 50 velas, movimiento de la sesión y posición frente al VWAP. El impulso de cinco sesiones y el flujo de volumen pueden vetar una dirección contraria. No tienen seis votos independientes.
- Solo sesiones anteriores del mismo activo. Cada sesión pesa una vez. Tasa base suavizada con dos sesiones al 50 %. Probabilidad condicional del régimen suavizada hacia la base con diez sesiones. Combinar 50 %, base, gráfico y probabilidades v1/v2/v3. Los tres cerebros juntos reciben al inicio el peso de una sola familia. Multiplicar cada peso inicial por exp(−2 × suma de Brier diario). Repetir sin el componente gráfico como control pareado. No ajustar los parámetros al resultado.
- La predicción se archiva incluso al esperar. La dirección experimental exige concordancia con el gráfico, rango válido coetáneo y ausencia de vetos. Requiere al menos 40 sesiones del mismo régimen con retorno ejecutable, margen medio tras costo superior a dos errores estándar diarios y Brier de la combinación mejor que neutral, base y combinación sin gráfico en la historia previa común. Estos son frenos exploratorios. No constituyen pruebas de significación.
- Noticias fuertes contrarias y desacuerdo unánime de opiniones admisibles frenan. La señal original de cada cerebro y su revisión se mantienen intactas. LAB-44/50/62 conservan su vencimiento propio. Su control es tomar todos los eventos, pues el filtro no lo superó. LAB-67 mantiene el recorrido ideal y el observado por separado. No se traslada su rentabilidad a dos horas.
- Calificar neto desde la primera apertura de 15 minutos estrictamente posterior al sello hasta el cierre objetivo original. Exigir precios y secuencia completos. Comparar con esperar, siempre sube y seguir el régimen sobre las mismas oportunidades ejecutables. Repetir con costo doble sin cambiar decisiones. Reportar pérdidas, cobertura y ganancias omitidas. Para Brier usar todas las probabilidades maduras y contrastes por sesión, incluidas las esperas. No sumar retornos de ventanas superpuestas como si fueran una cartera.

## Prueba de funcionamiento

Semilla 197. Cuatro trayectorias sintéticas de 160 sesiones, una observación por día. Tendencia persistente, inversión repentina, ruido puro y aciertos pequeños con pérdidas infrecuentes. Se emite antes de revelar cada resultado. Comparar las mismas filas con y sin gráfico, conservar los cuatro resultados aunque empeore la predicción y verificar determinismo. Incluir pruebas de retrasos, signos revisados, registros duplicados, retornos planos, referencias ausentes y resultados futuros alterados.

Para declarar ventaja haría falta otro protocolo prospectivo con sello verificable, controles de cobertura y dependencia, contraste por bloques de sesiones y corrección por variantes. Ninguna estadística sintética cuenta como esa evidencia.
