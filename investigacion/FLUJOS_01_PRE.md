# Flujos obligados 01 · protocolo congelado

Se registra antes de calcular retornos nuevos. Un resultado por fila, una familia de seis.
Ventana de diseño 2016–2021 y juicio 2022–2024, sin recalibrar con el juicio.
Ninguna consulta a precios desde enero de 2025. Investigación retrospectiva sobre
periodos ya explorados por otros laboratorios, sin promoción automática.

## Contratos de prueba

Sesiones NYSE, hora de Nueva York. T es la sesión del evento. En intradía sólo
sesiones completas, señal al cierre de la vela que termina a las 15:15, entrada
en la apertura de la vela de las 15:30, salida al cierre de las 16:00.
R es el retorno desde cierre anterior hasta las 15:15. En pares se registra
la diferencia de retornos con una unidad por pata, con signo según la señal.
No se rellena ningún precio ausente. Un signo cero deja retorno y coste cero.

1. **ETF apalancados diarios.** Continuación SPY con signo R(SPY), intradía.
   Activar si 6 × volumen monetario de UPRO + 12 × el de SPXU de la sesión
   anterior supera la mediana de las 20 sesiones anteriores (incluida esa).
   Volumen monetario = cierre sin ajustar por dividendos × volumen. Los pesos
   son L(L−1) para +3 y −3. Volumen es aproximación de actividad, no patrimonio.
2. **S&P 500 trimestral.** Continuación intradía del par SPY menos IWM con
   signo R(SPY) − R(IWM). Tercer viernes de marzo, junio, septiembre y
   diciembre o sesión anterior si festivo. Excluir marzo 2020 por
   [aplazamiento anunciado](https://www.spglobal.com/spdji/en/documents/index-news-and-announcements/20200313-spdji-march-rebalance-postponement.pdf).
3. **Russell de junio.** Largo IWM y corto SPY en la ventana intradía,
   una vez al año al cierre efectivo publicado por FTSE Russell. No se escogen
   incorporaciones individuales a posteriori.
4. **Traspaso de futuros VX.** Corto un futuro mensual que vence y largo
   uno del vencimiento mensual siguiente. De liquidación T−5 a liquidación
   T−1 antes del vencimiento mensual CFE. Rendimiento sobre suma de ambos
   nocionales iniciales, 1.000 USD por punto. Sólo pares con ambos contratos
   de 2016–2024, excluido diciembre de 2024. Sin encadenar series continuas.
   El [índice de corto plazo](https://www.spglobal.com/spdji/en/index-family/indicators/vix/short-term/)
   rota diariamente, esta hipótesis de presión final puede fallar.
5. **Pensiones trimestrales.** Reversión SPY menos TLT, signo opuesto a
   la diferencia de sus retornos desde el último cierre del trimestre
   anterior hasta T−6. Entrar al cierre de T−5 y salir al último cierre
   de trimestre T. Se omite primer trimestre de 2016 por falta de base.
6. **Reembolso trimestral del Tesoro.** Corto TLT del cierre anterior hasta
   la apertura de la sesión del Quarterly Refunding Statement anunciado
   para antes de la apertura. Tomar la fecha del aviso previo del Tesoro,
   sin usar la sorpresa ni la estimación de endeudamiento del lunes.

## Datos y decisión

Barras SIP del repositorio para intradía y cierres. Serie diaria ajustada
externa para contrastes y volumen de UPRO/SPXU de Yahoo. Liquidaciones
oficiales por contrato de Cboe. Coste por ejecución ETF en pb del nominal
de cada pata según medición SIP de LAB-39 (medio spread SPY 0,18, QQQ 0,28,
IWM 0,32, DIA 0,30, TLT 0,41, sustituto 2 si falta), más 1 pb de
deslizamiento. Ida y vuelta en cada pata. Añadir préstamo supuesto de
100 pb anuales por días naturales / 365 en cortos nocturnos ETF. VX
imputa 0,05 puntos y 2,50 USD por ejecución, cuatro ejecuciones.
Son modelos de coste, sin atribuirles precisión de un fill histórico.
Comparar bruto y coste doble. Ausencia de precios o calendario no implica
ganancia cero. Informar cobertura de insumos antes del filtro de actividad
y exigir al menos 90 % de eventos evaluables por bloque, tras calentamiento.

Estadístico principal = media neta por evento. Hipótesis alternativa positiva.
Sumar resultados por mes y aleatorizar un signo independiente por mes con
eventos, cola derecha incluyendo igualdad. Enumerar hasta 16 meses, después
20.000 sorteos de signos con semilla 20261220 reiniciada por contraste y
corrección (extremos + 1) / 20.001. Supone simetría e independencia entre
bloques. Holm escalonado al 5 % sobre los seis p de juicio, p = 1 si faltan
datos suficientes. Exigir también media neta positiva en diseño y juicio.
Tres junios de juicio dan p mínimo 1/8. Desgloses anuales, controles, precios
alternativos, costes, parámetros y la auditoría de las tres señales ya
publicadas son diagnósticos y nunca sustituyen una de estas seis pruebas.
