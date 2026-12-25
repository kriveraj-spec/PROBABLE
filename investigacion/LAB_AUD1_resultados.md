# LAB-AUD1 · Qué cifras cambian al corregir los errores

Generado por `herramientas/labaud1.py`. Auditoría de solo lectura: no añade pruebas ni cambia criterios.

## Libros de la cuenta paper, del 9 al 2026-12-24 (rendimiento %)

«copia» repite la cuenta vieja y debe parecerse a lo publicado; «real» paga la apertura siguiente y cuenta dividendos; «sin salto» además no pierde el 17-dic. «corregido» = publicado + real − copia: es lo que pasa al marcador.

| libro | publicado | corregido | copia | real | sin salto |
|---|---:|---:|---:|---:|---:|
| impulso_1d | +7.81 | +8.09 | +7.81 | +8.09 | +8.03 |
| agente | +3.98 | +4.73 | +3.69 | +4.44 | +4.43 |
| vol_objetivo | +3.04 | +3.34 | +3.49 | +3.79 | +3.86 |
| mantener_spy | +2.11 | +3.44 | +2.11 | +3.44 | +3.44 |
| sesenta_cuarenta | +0.62 | +1.55 | +0.62 | +1.55 | +1.52 |
| igual_peso | -0.17 | +1.08 | -0.17 | +1.08 | +1.06 |
| azar_1d | -3.70 | +0.67 | -3.70 | +0.67 | -0.81 |
| aleatorio | -2.18 | +0.60 | -2.18 | +0.60 | +0.59 |
| reportes | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| momento_vivo | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| tendencia_viva | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| cambio_de_mes | -0.02 | -0.02 | -0.02 | -0.02 | -0.02 |
| rebote_1d | -1.00 | -0.04 | -1.00 | -0.04 | -0.35 |

## Calificaciones

| qué | casos | acierto antes | ahora | cambian |
|---|---:|---:|---:|---:|
| rango a 1 sesiones | 88 | 84.1 % | 84.1 % | 0 |
| rango a 2 sesiones | 80 | 81.2 % | 80.0 % | 1 |
| rango a 5 sesiones | 56 | 64.3 % | 60.7 % | 2 |
| escenarios (dirección) | 1440 | 53.7 % | 54.0 % | 10 |

## Empleo e IPC, 1994–2015

| estudio | eventos | acierto vs base | neto | p | ¿robusta? |
|---|---:|---|---:|---:|---|
| LAB-E1 · retraso 0 | 174 | 59.2 % vs 49.7 % | +21.3 pb | 0.0003 | sí |
| LAB-E2 · retraso 0 | 172 | 52.9 % vs 49.7 % | -6.6 pb | 0.51077 | no |
| LAB-E1 · retraso 1 | 174 | 59.2 % vs 49.5 % | +19.5 pb | 0.00055 | sí |
| LAB-E2 · retraso 1 | 169 | 52.1 % vs 49.5 % | -6.9 pb | 0.50102 | no |

## Ideas de la mente en seguimiento, 2016–24 (antes → ahora)

| idea | nivel | 2016–21 | 2022–24 |
|---|---|---|---|
| Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | prometedora | 68 %, +47 pb, p 0.002 (n 53) → 69 %, +48 pb, p 0.002 (n 51) | 65 %, +43 pb, p 0.058 (n 20) → 72 %, +62 pb, p 0.004 (n 25) |
| Comprar DIA contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | prometedora | 64 %, +60 pb, p 0.008 (n 53) → 63 %, +48 pb, p 0.024 (n 51) | 65 %, +76 pb, p 0.024 (n 20) → 60 %, +65 pb, p 0.037 (n 25) |
| Comprar SPY contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | prometedora | 73 %, +44 pb, p 0.002 (n 55) → 75 %, +50 pb, p 0.001 (n 52) | 64 %, +52 pb, p 0.021 (n 22) → 61 %, +28 pb, p 0.137 (n 23) |
| Comprar IWM contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | prometedora | 67 %, +52 pb, p 0.006 (n 49) → 74 %, +70 pb, p 0.001 (n 46) | 82 %, +77 pb, p 0.016 (n 17) → 70 %, +3 pb, p 0.407 (n 20) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | prometedora | 56 %, +98 pb, p 0.001 (n 34) → 54 %, +87 pb, p 0.003 (n 35) | 70 %, +190 pb, p 0.027 (n 10) → 58 %, +106 pb, p 0.147 (n 12) |
| Comprar SCCO contra SPY el mismo día del evento (informe de empleo (8:30 NY)), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 1 sesión(es) | prometedora | 73 %, +87 pb, p 0.002 (n 33) → 67 %, +65 pb, p 0.008 (n 33) | 62 %, +92 pb, p 0.016 (n 26) → 62 %, +93 pb, p 0.018 (n 26) |
| Comprar SPY contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | prometedora | 69 %, +59 pb, p 0.005 (n 55) → 67 %, +56 pb, p 0.010 (n 52) | 68 %, +65 pb, p 0.048 (n 22) → 65 %, +39 pb, p 0.202 (n 23) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | prometedora | 65 %, +50 pb, p 0.005 (n 34) → 66 %, +52 pb, p 0.006 (n 35) | 60 %, +99 pb, p 0.031 (n 10) → 50 %, +37 pb, p 0.234 (n 12) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 3 sesión(es) | prometedora | 56 %, +64 pb, p 0.004 (n 34) → 57 %, +62 pb, p 0.006 (n 35) | 70 %, +189 pb, p 0.004 (n 10) → 67 %, +127 pb, p 0.033 (n 12) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | prometedora | 58 %, +31 pb, p 0.006 (n 125) → 58 %, +34 pb, p 0.009 (n 127) | 68 %, +38 pb, p 0.008 (n 65) → 70 %, +34 pb, p 0.032 (n 60) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | prometedora | 55 %, +56 pb, p 0.003 (n 125) → 54 %, +57 pb, p 0.005 (n 127) | 65 %, +67 pb, p 0.004 (n 65) → 63 %, +49 pb, p 0.046 (n 60) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | prometedora | 58 %, +95 pb, p 0.006 (n 125) → 57 %, +86 pb, p 0.017 (n 127) | 63 %, +66 pb, p 0.045 (n 65) → 62 %, +77 pb, p 0.049 (n 60) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), y mantener 3 sesión(es) | prometedora | 72 %, +93 pb, p 0.002 (n 71) → 66 %, +72 pb, p 0.013 (n 71) | 60 %, +88 pb, p 0.025 (n 35) → 54 %, +23 pb, p 0.168 (n 35) |
| Comprar CVX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | prometedora | 62 %, +53 pb, p 0.000 (n 113) → 62 %, +48 pb, p 0.001 (n 117) | 62 %, +54 pb, p 0.020 (n 76) → 61 %, +43 pb, p 0.039 (n 77) |
| Seguir el movimiento de 5 sesiones de GOOGL 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), y mantener 5 sesión(es) | pasó el diseño | 53 %, +31 pb, p 0.002 (n 216) → 49 %, +3 pb, p 0.085 (n 216) | 42 %, -51 pb, p 0.754 (n 132) → 49 %, +1 pb, p 0.237 (n 132) |
| Vender XLB el mismo día del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | pasó el diseño | 69 %, +64 pb, p 0.011 (n 35) → 69 %, +74 pb, p 0.006 (n 36) | 67 %, +54 pb, p 0.332 (n 12) → 58 %, -21 pb, p 0.729 (n 12) |
| Seguir el movimiento de 5 sesiones de MSFT 3 sesión(es) antes del evento (anuncio del reembolso trimestral del Tesoro), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 75 %, +97 pb, p 0.009 (n 20) → 61 %, +12 pb, p 0.365 (n 18) | 67 %, -49 pb, p 0.660 (n 6) → 83 %, +57 pb, p 0.242 (n 6) |
| Seguir el movimiento de 5 sesiones de MSFT 3 sesión(es) antes del evento (anuncio del reembolso trimestral del Tesoro), y mantener 2 sesión(es) | pasó el diseño | 75 %, +117 pb, p 0.002 (n 24) → 62 %, +35 pb, p 0.147 (n 24) | 33 %, -129 pb, p 0.946 (n 12) → 50 %, -52 pb, p 0.709 (n 12) |
| Vender XLB 2 sesión(es) antes del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está bajo su mediana histórica, y mantener 5 sesión(es) | pasó el diseño | 63 %, +111 pb, p 0.012 (n 19) → 61 %, +110 pb, p 0.014 (n 18) | 42 %, +8 pb, p 0.593 (n 12) → 46 %, +14 pb, p 0.556 (n 13) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | pasó el diseño | 56 %, +34 pb, p 0.005 (n 34) → 54 %, +29 pb, p 0.014 (n 35) | 60 %, +34 pb, p 0.150 (n 10) → 50 %, +7 pb, p 0.414 (n 12) |
| Comprar IWM contra TLT el mismo día del evento (informe de empleo (8:30 NY)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 69 %, +86 pb, p 0.003 (n 49) → 76 %, +94 pb, p 0.001 (n 46) | 76 %, +81 pb, p 0.057 (n 17) → 70 %, +6 pb, p 0.431 (n 20) |
| Vender XLB 2 sesión(es) antes del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está bajo su mediana histórica, y mantener 1 sesión(es) | pasó el diseño | 68 %, +42 pb, p 0.009 (n 19) → 67 %, +39 pb, p 0.021 (n 18) | 25 %, -26 pb, p 0.846 (n 12) → 23 %, -25 pb, p 0.819 (n 13) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | pasó el diseño | 64 %, +116 pb, p 0.008 (n 33) → 68 %, +146 pb, p 0.001 (n 34) | 54 %, -61 pb, p 0.428 (n 13) → 73 %, +34 pb, p 0.204 (n 11) |
| Comprar AAPL contra TLT 1 sesión(es) después del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | pasó el diseño | 66 %, +79 pb, p 0.002 (n 47) → 67 %, +81 pb, p 0.002 (n 49) | 41 %, -54 pb, p 0.907 (n 22) → 39 %, -44 pb, p 0.858 (n 23) |
| Comprar AAPL contra TLT 1 sesión(es) después del evento (último día hábil del mes), solo si su volatilidad de 20 sesiones está bajo su mediana histórica, y mantener 1 sesión(es) | pasó el diseño | 80 %, +125 pb, p 0.000 (n 25) → 71 %, +106 pb, p 0.001 (n 24) | 44 %, -19 pb, p 0.745 (n 16) → 43 %, -41 pb, p 0.843 (n 14) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 2 sesión(es) | pasó el diseño | 68 %, +92 pb, p 0.006 (n 22) → 71 %, +99 pb, p 0.005 (n 21) | 46 %, +10 pb, p 0.298 (n 11) → 42 %, +1 pb, p 0.373 (n 12) |
| Vender XLB 1 sesión(es) después del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es) | pasó el diseño | 64 %, +104 pb, p 0.008 (n 22) → 62 %, +100 pb, p 0.011 (n 21) | 54 %, +63 pb, p 0.110 (n 11) → 50 %, +37 pb, p 0.190 (n 12) |
| Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | pasó el diseño | 69 %, +115 pb, p 0.008 (n 35) → 70 %, +85 pb, p 0.030 (n 33) | 67 %, +25 pb, p 0.158 (n 15) → 54 %, -46 pb, p 0.408 (n 13) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) antes del evento (último día hábil del mes), y mantener 5 sesión(es) | pasó el diseño | 63 %, +112 pb, p 0.004 (n 71) → 63 %, +126 pb, p 0.002 (n 71) | 57 %, +48 pb, p 0.088 (n 35) → 63 %, +45 pb, p 0.107 (n 35) |
| Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), y mantener 5 sesión(es) | pasó el diseño | 73 %, +114 pb, p 0.003 (n 71) → 70 %, +104 pb, p 0.011 (n 71) | 57 %, +4 pb, p 0.226 (n 35) → 57 %, +36 pb, p 0.133 (n 35) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | pasó el diseño | 71 %, +124 pb, p 0.005 (n 34) → 60 %, +59 pb, p 0.079 (n 35) | 62 %, +60 pb, p 0.109 (n 13) → 60 %, +18 pb, p 0.200 (n 15) |
| Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 63 %, +69 pb, p 0.010 (n 35) → 64 %, +55 pb, p 0.035 (n 33) | 40 %, -57 pb, p 0.600 (n 15) → 54 %, -31 pb, p 0.463 (n 13) |
| Ir contra el movimiento de 5 sesiones de DIS el mismo día del evento (último día hábil del mes), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 5 sesión(es) | pasó el diseño | 78 %, +139 pb, p 0.008 (n 45) → 73 %, +133 pb, p 0.015 (n 44) | 44 %, -49 pb, p 0.395 (n 25) → 48 %, +28 pb, p 0.151 (n 25) |
| Vender XLY el mismo día del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es) | pasó el diseño | 56 %, +113 pb, p 0.005 (n 23) → 57 %, +122 pb, p 0.004 (n 21) | 47 %, -12 pb, p 0.490 (n 19) → 47 %, -12 pb, p 0.487 (n 19) |
| Comprar XBI contra TLT 1 sesión(es) después del evento (último día hábil del mes), solo si el activo está sobre su media de 50 sesiones, y mantener 1 sesión(es) | pasó el diseño | 78 %, +96 pb, p 0.001 (n 37) → 74 %, +91 pb, p 0.001 (n 38) | 50 %, -2 pb, p 0.381 (n 18) → 50 %, -9 pb, p 0.525 (n 16) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es) | pasó el diseño | 60 %, +100 pb, p 0.002 (n 121) → 61 %, +103 pb, p 0.001 (n 121) | 55 %, -4 pb, p 0.673 (n 80) → 53 %, -14 pb, p 0.724 (n 79) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 2 sesión(es) | pasó el diseño | 60 %, +75 pb, p 0.003 (n 121) → 60 %, +75 pb, p 0.003 (n 121) | 58 %, -2 pb, p 0.610 (n 80) → 54 %, -15 pb, p 0.716 (n 79) |
| Comprar SBUX contra TLT 3 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 3 sesión(es) | pasó el diseño | 60 %, +86 pb, p 0.001 (n 125) → 58 %, +82 pb, p 0.002 (n 127) | 55 %, +32 pb, p 0.112 (n 65) → 55 %, +27 pb, p 0.193 (n 60) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), y mantener 5 sesión(es) | pasó el diseño | 70 %, +132 pb, p 0.001 (n 71) → 62 %, +88 pb, p 0.025 (n 71) | 57 %, +29 pb, p 0.134 (n 35) → 57 %, +31 pb, p 0.151 (n 35) |
| Vender XLY 1 sesión(es) después del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es) | pasó el diseño | 62 %, +150 pb, p 0.001 (n 21) → 56 %, +135 pb, p 0.001 (n 23) | 45 %, +17 pb, p 0.322 (n 20) → 47 %, +21 pb, p 0.304 (n 19) |
| Ir contra el movimiento de 5 sesiones de DIS 1 sesión(es) después del evento (último día hábil del mes), y mantener 2 sesión(es) | pasó el diseño | 63 %, +55 pb, p 0.008 (n 71) → 58 %, +31 pb, p 0.103 (n 71) | 54 %, +36 pb, p 0.117 (n 35) → 43 %, -1 pb, p 0.359 (n 35) |
| Vender XLY 1 sesión(es) después del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 2 sesión(es) | pasó el diseño | 67 %, +142 pb, p 0.001 (n 21) → 65 %, +131 pb, p 0.001 (n 23) | 45 %, +22 pb, p 0.278 (n 20) → 47 %, +24 pb, p 0.267 (n 19) |
| Vender IBM 2 sesión(es) antes del evento (vencimiento mensual de opciones (tercer viernes)), solo si el activo está bajo su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 48 %, +92 pb, p 0.011 (n 25) → 46 %, +84 pb, p 0.013 (n 28) | 57 %, -13 pb, p 0.500 (n 14) → 54 %, -43 pb, p 0.639 (n 13) |
| Comprar SBUX contra TLT 2 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 57 %, +52 pb, p 0.005 (n 130) → 57 %, +46 pb, p 0.022 (n 125) | 54 %, -30 pb, p 0.680 (n 65) → 55 %, -14 pb, p 0.579 (n 65) |
| Comprar SBUX contra TLT 5 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si el activo está sobre su media de 50 sesiones, y mantener 5 sesión(es) | pasó el diseño | 63 %, +90 pb, p 0.009 (n 127) → 63 %, +103 pb, p 0.004 (n 127) | 44 %, +13 pb, p 0.311 (n 62) → 45 %, +26 pb, p 0.259 (n 65) |
| Vender IBM 2 sesión(es) antes del evento (vencimiento mensual de opciones (tercer viernes)), solo si el activo está bajo su media de 50 sesiones, y mantener 3 sesión(es) | pasó el diseño | 64 %, +129 pb, p 0.006 (n 25) → 61 %, +116 pb, p 0.006 (n 28) | 50 %, -10 pb, p 0.406 (n 14) → 46 %, -43 pb, p 0.530 (n 13) |
| Vender XLE 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 61 %, +120 pb, p 0.002 (n 28) → 56 %, +120 pb, p 0.002 (n 27) | 42 %, +78 pb, p 0.109 (n 12) → 43 %, +113 pb, p 0.039 (n 14) |
| Vender MSFT 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pasó el diseño | 57 %, +55 pb, p 0.005 (n 42) → 56 %, +48 pb, p 0.006 (n 41) | 27 %, -94 pb, p 0.921 (n 15) → 23 %, -87 pb, p 0.873 (n 13) |
| Vender MSFT 1 sesión(es) después del evento (día de anuncio de la Fed), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 2 sesión(es) | pasó el diseño | 62 %, +124 pb, p 0.002 (n 24) → 60 %, +112 pb, p 0.005 (n 20) | 33 %, -58 pb, p 0.730 (n 18) → 33 %, -58 pb, p 0.735 (n 18) |
| Comprar SBUX contra TLT 5 sesión(es) antes del evento (subasta del Tesoro a 10, 20 o 30 años), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 5 sesión(es) | pasó el diseño | 65 %, +114 pb, p 0.007 (n 123) → 65 %, +116 pb, p 0.007 (n 124) | 51 %, +38 pb, p 0.435 (n 77) → 50 %, +31 pb, p 0.430 (n 74) |
| Vender XLY 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pista | 51 %, +42 pb, p 0.004 (n 37) → 50 %, +36 pb, p 0.004 (n 36) | 33 %, -73 pb, p 0.887 (n 12) → 36 %, -87 pb, p 0.935 (n 14) |
| Vender XLY 1 sesión(es) después del evento (día de anuncio de la Fed), solo si el activo está sobre su media de 50 sesiones, y mantener 3 sesión(es) | pista | 46 %, +45 pb, p 0.004 (n 37) → 44 %, +36 pb, p 0.011 (n 36) | 25 %, -87 pb, p 0.872 (n 12) → 29 %, -90 pb, p 0.892 (n 14) |
| Comprar VNQ 5 sesión(es) antes del evento (vencimiento mensual de opciones (tercer viernes)), solo si el activo está sobre su media de 50 sesiones, y mantener 2 sesión(es) | pista | 67 %, +52 pb, p 0.004 (n 48) → 64 %, +44 pb, p 0.014 (n 50) | 53 %, +6 pb, p 0.317 (n 17) → 56 %, +26 pb, p 0.187 (n 18) |
