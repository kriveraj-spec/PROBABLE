# LAB-EX1 · examen final del cerebro

Generado por `herramientas/labex1.py` con el plan `investigacion/LAB_EX1.md`. 10,000 caminos por combinación, 270,000 en total. US$ 12,000 ficticios. Retrospectivo: las señales se eligieron con estos mismos años.

**Veredicto: NO APRUEBA.**

- no: gana a solo SPY (mediana, general)
- no: gana a solo SPY con costos dobles
- sí: cae menos que solo SPY
- sí: le gana a la moneda en ≥60 % de los caminos

## Escenario general, ventaja encogida (el central)

**12 meses**

| cuenta | final mediano US$ | 5 % malo | 5 % bueno | caída mediana % | termina perdiendo % | peor que SPY % | gana a la moneda % | acierto % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cerebro | 13,722 | 10,904 | 16,659 | 10.8 | 18.8 | 59 | 72 | 55 |
| solo SPY | 13,919 | 10,882 | 16,742 | 11.9 | 14.6 | 0 | 73 | — |
| moneda | 13,645 | 10,759 | 16,601 | 11.0 | 20.8 | 73 | 0 | 47 |
| sin señales (solo defensa) | 13,653 | 10,774 | 16,626 | 10.9 | 20.6 | 50 | 58 | — |
| sin defensa | 13,986 | 11,016 | 16,782 | 11.6 | 13.3 | 24 | 78 | 55 |
| sin rebalanceo | 13,692 | 10,848 | 16,686 | 10.9 | 19.6 | 59 | 69 | 56 |
| sin Fed | 13,670 | 10,827 | 16,615 | 10.9 | 20.0 | 67 | 61 | 54 |
| sin empleo | 13,722 | 10,908 | 16,649 | 10.7 | 18.8 | 60 | 71 | 55 |
| sin aprender | 13,724 | 10,906 | 16,658 | 10.8 | 18.8 | 58 | 72 | 55 |
| con subastas | 13,719 | 10,956 | 16,606 | 10.5 | 18.3 | 61 | 66 | 52 |
| todas por igual (25 %) | 13,734 | 11,123 | 16,676 | 10.9 | 15.4 | 55 | 62 | 52 |
| tamaños del libro real | 13,833 | 11,242 | 16,670 | 11.1 | 13.6 | 50 | 64 | 52 |

**36 meses**

| cuenta | final mediano US$ | 5 % malo | 5 % bueno | caída mediana % | termina perdiendo % | peor que SPY % | gana a la moneda % | acierto % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cerebro | 17,437 | 11,906 | 25,253 | 16.8 | 5.3 | 73 | 84 | 55 |
| solo SPY | 18,217 | 12,295 | 25,629 | 19.9 | 4.2 | 0 | 85 | — |
| moneda | 17,088 | 11,489 | 24,901 | 17.6 | 7.2 | 85 | 0 | 47 |
| sin señales (solo defensa) | 17,160 | 11,571 | 25,053 | 17.4 | 7.0 | 79 | 62 | — |
| sin defensa | 18,506 | 12,640 | 25,858 | 19.4 | 3.4 | 12 | 91 | 55 |
| sin rebalanceo | 17,352 | 11,749 | 25,251 | 17.1 | 6.0 | 75 | 81 | 56 |
| sin Fed | 17,259 | 11,710 | 25,066 | 17.2 | 6.3 | 81 | 68 | 54 |
| sin empleo | 17,442 | 11,927 | 25,200 | 16.8 | 5.3 | 74 | 83 | 55 |
| sin aprender | 17,453 | 11,899 | 25,246 | 16.8 | 5.3 | 72 | 85 | 55 |
| con subastas | 17,468 | 12,007 | 25,158 | 16.3 | 5.0 | 72 | 76 | 52 |
| todas por igual (25 %) | 17,745 | 12,417 | 25,344 | 16.8 | 3.7 | 59 | 69 | 52 |
| tamaños del libro real | 18,100 | 12,761 | 25,554 | 16.6 | 2.4 | 51 | 73 | 52 |

## Cerebro contra solo SPY en cada escenario

| escenario | ventaja | meses | cerebro US$ | SPY US$ | dif. mediana US$ | caída cerebro / SPY % | pierde cerebro / SPY % | peor que SPY % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| general | medida | 36 | 17,884 | 18,217 | -85 | 16.5 / 19.9 | 4.3 / 4.2 | 54 |
| general | encogida | 36 | 17,437 | 18,217 | -536 | 16.8 / 19.9 | 5.3 / 4.2 | 73 |
| general | cero | 36 | 17,114 | 18,217 | -869 | 17.1 / 19.9 | 6.4 / 4.2 | 87 |
| subida | medida | 12 | 15,071 | 15,060 | +62 | 7.1 / 6.6 | 0.9 / 0.6 | 37 |
| subida | encogida | 12 | 14,945 | 15,060 | -60 | 7.1 / 6.6 | 1.1 / 0.6 | 66 |
| subida | cero | 12 | 14,858 | 15,060 | -145 | 7.1 / 6.6 | 1.2 / 0.6 | 88 |
| bajada | medida | 12 | 11,131 | 10,599 | +544 | 16.5 / 23.1 | 77.6 / 79.5 | 20 |
| bajada | encogida | 12 | 11,044 | 10,599 | +458 | 16.8 / 23.1 | 79.7 / 79.5 | 24 |
| bajada | cero | 12 | 10,973 | 10,599 | +385 | 17.1 / 23.1 | 81.2 / 79.5 | 29 |
| crisis | medida | 12 | 9,880 | 8,315 | +1,545 | 24.6 / 38.3 | 98.0 / 98.5 | 5 |
| crisis | encogida | 12 | 9,811 | 8,315 | +1,477 | 25.0 / 38.3 | 98.2 / 98.5 | 6 |
| crisis | cero | 12 | 9,751 | 8,315 | +1,421 | 25.4 / 38.3 | 98.4 / 98.5 | 6 |
| mercado flojo | medida | 36 | 13,861 | 14,061 | -29 | 18.0 / 23.4 | 23.4 / 24.2 | 51 |
| mercado flojo | encogida | 36 | 13,518 | 14,061 | -398 | 18.5 / 23.4 | 27.9 / 24.2 | 67 |
| mercado flojo | cero | 36 | 13,260 | 14,061 | -670 | 19.0 / 23.4 | 31.0 / 24.2 | 76 |
| costos dobles | medida | 36 | 17,783 | 18,217 | -186 | 16.5 / 19.9 | 4.6 / 4.2 | 58 |
| costos dobles | encogida | 36 | 17,348 | 18,217 | -632 | 16.9 / 19.9 | 5.6 / 4.2 | 77 |
| costos dobles | cero | 36 | 17,035 | 18,217 | -949 | 17.2 / 19.9 | 6.8 / 4.2 | 89 |
| demora | medida | 36 | 17,465 | 18,217 | -520 | 17.0 / 19.9 | 5.7 / 4.2 | 71 |
| demora | encogida | 36 | 17,184 | 18,217 | -791 | 17.2 / 19.9 | 6.5 / 4.2 | 84 |
| demora | cero | 36 | 17,096 | 18,217 | -884 | 17.3 / 19.9 | 6.9 / 4.2 | 88 |
| datos faltantes | medida | 36 | 17,755 | 18,217 | -233 | 16.7 / 19.9 | 4.8 / 4.2 | 60 |
| datos faltantes | encogida | 36 | 17,397 | 18,217 | -590 | 16.9 / 19.9 | 5.8 / 4.2 | 75 |
| datos faltantes | cero | 36 | 17,133 | 18,217 | -854 | 17.2 / 19.9 | 6.6 / 4.2 | 86 |
| todo mal | medida | 36 | 13,456 | 14,061 | -448 | 18.9 / 23.4 | 29.2 / 24.2 | 69 |
| todo mal | encogida | 36 | 13,292 | 14,061 | -622 | 19.2 / 23.4 | 31.0 / 24.2 | 76 |
| todo mal | cero | 36 | 13,236 | 14,061 | -682 | 19.3 / 23.4 | 31.6 / 24.2 | 78 |

## Qué aporta cada pieza (36 meses, ventaja encogida, US$ de media)

| pieza | general | costos dobles | positiva en 2016–21 y 2022–24 | aporta |
|---|---:|---:|---|---|
| defensa | -930 | -928 | no | no |
| rebalanceo | +73 | +23 | sí | sí |
| Fed | +193 | +166 | sí | sí |
| empleo | +13 | -2 | sí | no |
| aprender | -14 | -15 | sí | no |

Ojos, footprint y rango de 2 h no votan dirección: aporte cero por construcción.

## La historia real

**2016–21** · lo que sumaron las señales frente a 10.000 repartos de sentido a la suerte: p 0.0024

| cuenta | final US$ | caída % | acierto % |
|---|---:|---:|---:|
| cerebro | 29,205 | 33.1 | 62 |
| solo SPY | 31,342 | 33.8 | — |
| sin señales (solo defensa) | 27,286 | 33.8 | — |
| sin defensa | 33,543 | 33.1 | 62 |
| sin rebalanceo | 27,986 | 33.8 | 64 |
| sin Fed | 28,931 | 33.1 | 66 |
| sin empleo | 28,743 | 33.1 | 56 |
| sin aprender | 29,186 | 33.2 | 62 |
| con subastas | 29,710 | 33.1 | 58 |
| todas por igual (25 %) | 36,746 | 30.0 | 58 |
| tamaños del libro real | 37,257 | 28.7 | 55 |

| señal | operaciones | neto medio (pb, sobre el índice) | acierto % | p contra la moneda |
|---|---:|---:|---:|---:|
| rebalanceo | 71 | +59.8 | 61 | 0.0423 |
| rebalanceo_pares | 71 | +50.3 | 59 | 0.0172 |
| fed | 47 | +5.2 | 51 | 0.2244 |
| empleo | 52 | +49.7 | 75 | 0.0001 |
| subastas | 116 | +12.2 | 49 | 0.1629 |

**2022–24** · lo que sumaron las señales frente a 10.000 repartos de sentido a la suerte: p 0.0002

| cuenta | final US$ | caída % | acierto % |
|---|---:|---:|---:|
| cerebro | 16,939 | 14.7 | 67 |
| solo SPY | 15,472 | 24.5 | — |
| sin señales (solo defensa) | 16,022 | 16.7 | — |
| sin defensa | 16,356 | 22.6 | 67 |
| sin rebalanceo | 16,458 | 15.2 | 64 |
| sin Fed | 16,551 | 15.9 | 68 |
| sin empleo | 16,875 | 14.7 | 70 |
| sin aprender | 16,910 | 14.7 | 67 |
| con subastas | 17,712 | 13.0 | 66 |
| todas por igual (25 %) | 20,803 | 10.9 | 66 |
| tamaños del libro real | 21,300 | 11.2 | 67 |

| señal | operaciones | neto medio (pb, sobre el índice) | acierto % | p contra la moneda |
|---|---:|---:|---:|---:|
| rebalanceo | 36 | +82.8 | 67 | 0.0097 |
| rebalanceo_pares | 36 | +68.1 | 72 | 0.0038 |
| fed | 24 | +35.0 | 67 | 0.0145 |
| empleo | 23 | +28.0 | 61 | 0.2327 |
| subastas | 51 | +70.3 | 64 | 0.0398 |

## Piezas de otros hilos (25 % del capital encima del cerebro, tal como salieron)

| pieza | meses que cubre | dif. media con el cerebro solo, 36 meses US$ | gana al cerebro solo | caída mediana con / sin % |
|---|---|---:|---|---:|
| cuentas_azar | 2022-01 a 2024-12 | -7,192 | no | 32.5 / 17.2 |
| cuentas_cerebro-7s | 2022-01 a 2024-12 | -2,216 | no | 18.4 / 17.2 |
| cuentas_cerebro-7t | 2022-01 a 2024-12 | -1,660 | no | 17.6 / 17.2 |
| cuentas_cerebro | 2022-01 a 2024-12 | -1,477 | no | 16.9 / 17.2 |
| cuentas_fuerza-7s | 2022-01 a 2024-12 | -2,532 | no | 19.6 / 17.2 |
| cuentas_fuerza-7t | 2022-01 a 2024-12 | -1,860 | no | 19.0 / 17.2 |
| cuentas_fuerza | 2022-01 a 2024-12 | -1,345 | no | 17.7 / 17.2 |
| cuentas_giro-7s | 2022-01 a 2024-12 | -904 | no | 18.1 / 17.2 |
| cuentas_giro-7t | 2022-01 a 2024-12 | -461 | no | 17.6 / 17.2 |
| cuentas_giro | 2022-01 a 2024-12 | -1,626 | no | 19.2 / 17.2 |
| cuentas_noticias-7s | 2024-01 a 2024-12 | +0 | no | 8.9 / 8.9 |
| cuentas_noticias-7t | 2024-01 a 2024-12 | +0 | no | 8.9 / 8.9 |
| cuentas_noticias | 2024-01 a 2024-12 | +0 | no | 8.9 / 8.9 |
| cuentas_rebote-7s | 2022-01 a 2024-12 | -161 | no | 17.3 / 17.2 |
| cuentas_rebote-7t | 2022-01 a 2024-12 | -167 | no | 17.3 / 17.2 |
| cuentas_rebote | 2022-01 a 2024-12 | -314 | no | 17.5 / 17.2 |
| cuentas_ruptura-7s | 2022-01 a 2024-12 | -1,010 | no | 18.4 / 17.2 |
| cuentas_ruptura-7t | 2022-01 a 2024-12 | -479 | no | 17.6 / 17.2 |
| cuentas_ruptura | 2022-01 a 2024-12 | -1,760 | no | 19.5 / 17.2 |
| cuentas_tendencia-7s | 2022-01 a 2024-12 | -1,745 | no | 18.1 / 17.2 |
| cuentas_tendencia-7t | 2022-01 a 2024-12 | -1,307 | no | 17.6 / 17.2 |
| cuentas_tendencia | 2022-01 a 2024-12 | -2,984 | no | 19.9 / 17.2 |
| indicadores_tv | 2016-01 a 2024-12 | +19 | sí | 16.8 / 16.8 |
| indicadores_tv_media | 2016-01 a 2024-12 | -467 | no | 17.0 / 16.8 |
