# Cuenta paper, corto plazo (horas)

Generado por `herramientas/paper_intradia.py`. Dinero simulado. Precios reales de ejecución de la cuenta paper (Alpaca no cobra comisión; el diferencial ya está en los precios).

Una estrategia solo es candidata si su intervalo queda por encima de 0 **y** le gana a `azar_horas` durante muchas operaciones. Con pocas operaciones el intervalo es muy ancho: es normal.

| estrategia | operaciones cerradas | ganadoras | media pb | intervalo 90 % pb |
|---|---:|---:|---:|---:|
| dia_completo | 8 | 62 % | -4.2 | -30.7 a +20.2 |
| ultima_hora | 7 | 100 % | +7.7 | +4.8 a +11.6 |
| salto_alto_mediodia | 0 | – | – | – |
| rebote_15m | 1 | 0 % | -59.1 | -59.1 a -59.1 |
| rebote_dia_rojo | 1 | 100 % | +17.1 | +17.1 a +17.1 |
| azar_horas | 6 | 50 % | -10.3 | -29.9 a +7.0 |

Fuera de la tabla: 10 operación(es) con salida tardía (más de 20 min después del vencimiento), porque no miden la estrategia: 2026-12-10 dia_completo; 2026-12-10 rebote_dia_rojo; 2026-12-11 azar_horas; 2026-12-16 dia_completo; 2026-12-17 dia_completo; 2026-12-18 dia_completo; 2026-12-21 salto_alto_mediodia; 2026-12-21 azar_horas; 2026-12-22 rebote_dia_rojo; 2026-12-24 azar_horas.

Revisiones con mercado abierto (hechas de esperadas): 2026-12-24: 7 de 7, 2026-12-28: 13 de 13, 2026-12-29: 14 de 13, 2026-12-30: 14 de 13, 2026-12-31: 14 de 13.
