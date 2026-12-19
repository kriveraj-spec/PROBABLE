# Cuenta paper, corto plazo (horas)

Generado por `herramientas/paper_intradia.py`. Dinero simulado. Precios reales de ejecución de la cuenta paper (Alpaca no cobra comisión; el diferencial ya está en los precios).

Una estrategia solo es candidata si su intervalo queda por encima de 0 **y** le gana a `azar_horas` durante muchas operaciones. Con pocas operaciones el intervalo es muy ancho: es normal.

| estrategia | operaciones cerradas | ganadoras | media pb | intervalo 90 % pb |
|---|---:|---:|---:|---:|
| dia_completo | 0 | – | – | – |
| ultima_hora | 0 | – | – | – |
| salto_alto_mediodia | 0 | – | – | – |
| rebote_15m | 1 | 0 % | -59.1 | -59.1 a -59.1 |
| rebote_dia_rojo | 0 | – | – | – |
| azar_horas | 1 | 0 % | -61.8 | -61.8 a -61.8 |

Fuera de la tabla: 6 operación(es) con salida tardía (más de 20 min después del vencimiento), porque no miden la estrategia: 2026-12-10 dia_completo; 2026-12-10 rebote_dia_rojo; 2026-12-11 azar_horas; 2026-12-16 dia_completo; 2026-12-17 dia_completo; 2026-12-18 dia_completo.

Revisiones con mercado abierto (se esperan 13 por sesión): 2026-12-14: 13, 2026-12-15: 13, 2026-12-16: 11, 2026-12-17: 14, 2026-12-18: 13.
