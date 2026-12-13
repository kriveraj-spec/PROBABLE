# Revisión del diseño SPY, 2016–2021

Se contrastó el mismo archivo local que usó Claude, SHA-256 65cf0b651bba3deeb8dbb4851b2104682b6486ca4463576005d45ec30f6613de. El nombre del parquet abarca más fechas. La consulta leyó únicamente SPY hasta la barra de inicio 2021-12-31 20:45 UTC inclusive (93 708 registros antes de filtrar por horario regular). Reproducción de las cifras:

    uv run --locked python -m herramientas.estres_spy datos/spy_15m_sip_20160101_20250101.parquet
    uv run --locked python -m herramientas.rango_spy datos/spy_15m_sip_20160101_20250101.parquet --diario salidas/diseno_sip.sqlite

La comparación original se reprodujo en 7499 ventanas. El modelo cubrió 78,72 % de cierres, con anchura de 0,637 % y puntuación de intervalo 0,009111. Para la normal, 74,41 %, 0,544 % y 0,008764 (menor es mejor). La regla eligió mantener 6279, reducir 934 y salir 286 veces.

| Demora | Reducir a 5 / 10 pb por lado | Salir a 5 / 10 pb por lado |
|---|---:|---:|
| 0 min | −5,51 / −10,51 | −7,84 / −17,84 |
| 15 min | −5,26 / −10,26 | −8,31 / −18,31 |
| 30 min | −5,42 / −10,42 | −9,82 / −19,82 |

Cada celda es la diferencia media en pb respecto de mantener en las horas en que se eligió esa acción. Cada hora parte de la misma posición inicial. En el escenario de 15 minutos y 5 pb por lado:

| Política | Media por ventana, pb | Promedio del peor 5 % propio, pb |
|---|---:|---:|
| Mantener | +0,38 | −71,37 |
| Regla de riesgo | −0,59 | −57,10 |
| Reducir siempre la misma fracción media | −0,66 | −67,08 |

El último control redistribuye el mismo volumen fraccional medio vendido entre todas las horas y usa la misma aproximación de precio y costos. Las colas se calculan por política sobre sus 375 peores ventanas. Este contraste adicional es descriptivo dentro del diseño. No es una cartera continua ni una validación independiente. Mantener la regla experimental; evaluar por separado riesgo extremo y costo medio en datos prospectivos.

Continuar la dirección de la hora previa acertó 3587 de 7397 ventanas con señal, frente a 3935 de anticipar subida. En apertura→última media hora, 699 de 1493 frente a 721. Se omitieron cinco sesiones con señal plana y hubo 29 empates finales contados como desaciertos. Aciertos anuales señal/referencia y sesiones: 2016 117/131 (247), 2017 109/117 (248), 2018 124/116 (248), 2019 129/129 (249), 2020 115/123 (250), 2021 105/105 (251). Diferencia −1,47 puntos porcentuales; intervalo exploratorio aproximado de −4,80 a +1,81 por remuestreo pareado de 313 semanas W-FRI, 10 000 repeticiones, semilla 72 (suma de diferencias de aciertos dividida entre sesiones). No se incorpora una señal direccional.

## Observación de una sesión

    uv run --locked python -m herramientas.sesion_spy
    uv run --locked python -m herramientas.sesion_spy --auditar 2026-12-09

El primer comando atiende una jornada NYSE en primer plano con datos de mercado SIP, agenda ventanas de 60 minutos, reintenta errores temporales y espera el último vencimiento. Requiere la laptop activa y acceso SIP puntual. El segundo comando lee el diario sin conectarse. Compara horas previstas con registros en SQLite de esa fuente, indica latencia de registro respecto de la apertura (incluye descarga y cálculo) y si hay calificación. Una ventana perdida significa ausencia de registro, sin atribuir la causa. La simulación del reloj y los datos verifica reintentos, feriados y cierres reducidos. Pendiente verificar latencia real y permisos en el equipo conectado.

La rutina integra intradia_vivo y fichas de main. En el pronóstico a 2 horas los resultados nuevos requieren ocho intervalos de 15 minutos en la misma sesión, y el ajuste usa errores vencidos antes de cada decisión. Se comprobaron los casos de barra faltante, su llegada posterior y el mismo histórico entregado por lotes o sesión a sesión. Los resultados previamente guardados conservan su valor.
