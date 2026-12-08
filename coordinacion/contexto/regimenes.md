# Contexto del cerebro: regímenes de mercado (1927–2024)

Generado por `herramientas/contexto.py` desde `probable/contexto.py`. Solo agregados; datos hasta 2024-12 (la prueba final sigue sellada).

Régimen = volatilidad (terciles de su propia historia) | tendencia (precio frente a media de 10 meses) | curva (10 años − 3 meses del mes anterior).

Último régimen conocido (diciembre 2024): **tension|alcista|invertida**.

## Exceso del mercado de EE. UU. el mes siguiente, por régimen

| | meses | media % | desv % | positivos % | peor % |
|---|---|---|---|---|---|
| calma|alcista|invertida | 14.000 | 1.011 | 2.444 | 64.286 | -2.543 |
| calma|alcista|normal | 223.000 | 0.606 | 3.028 | 61.883 | -7.675 |
| calma|bajista|invertida | 1.000 | 8.170 | — | 100.000 | 8.170 |
| calma|bajista|normal | 15.000 | 1.346 | 3.212 | 66.667 | -4.374 |
| normal|alcista|invertida | 32.000 | 0.227 | 4.629 | 59.375 | -12.788 |
| normal|alcista|normal | 215.000 | 0.644 | 3.596 | 61.860 | -11.902 |
| normal|bajista|invertida | 8.000 | 0.704 | 4.677 | 62.500 | -8.105 |
| normal|bajista|normal | 55.000 | -0.041 | 4.764 | 50.909 | -10.983 |
| tension|alcista|invertida | 18.000 | -0.049 | 4.273 | 57.895 | -12.925 |
| tension|alcista|normal | 137.000 | 1.256 | 4.873 | 67.883 | -23.238 |
| tension|bajista|invertida | 23.000 | -0.402 | 7.196 | 43.478 | -10.709 |
| tension|bajista|normal | 118.000 | 0.601 | 6.209 | 56.780 | -17.206 |

## Los tres meses siguientes

| | meses | media % | desv % | positivos % | peor % |
|---|---|---|---|---|---|
| calma|alcista|invertida | 14.000 | 0.760 | 5.607 | 71.429 | -10.373 |
| calma|alcista|normal | 223.000 | 1.763 | 6.344 | 66.368 | -22.572 |
| calma|bajista|invertida | 1.000 | 13.407 | — | 100.000 | 13.407 |
| calma|bajista|normal | 15.000 | 3.057 | 4.697 | 80.000 | -10.373 |
| normal|alcista|invertida | 30.000 | 1.420 | 7.828 | 59.375 | -15.069 |
| normal|alcista|normal | 215.000 | 1.354 | 6.594 | 62.791 | -31.040 |
| normal|bajista|invertida | 8.000 | -3.681 | 8.331 | 25.000 | -18.009 |
| normal|bajista|normal | 55.000 | 2.326 | 8.947 | 56.364 | -21.949 |
| tension|alcista|invertida | 18.000 | 2.346 | 7.218 | 68.421 | -12.154 |
| tension|alcista|normal | 137.000 | 4.156 | 7.456 | 73.723 | -24.380 |
| tension|bajista|invertida | 23.000 | -2.457 | 11.865 | 43.478 | -26.527 |
| tension|bajista|normal | 118.000 | 2.120 | 10.364 | 61.017 | -30.759 |

## Retroceso fuera de muestra (1970-01–2024-11, 659 meses)

¿Anticipan el régimen o los 24 meses más parecidos el mes siguiente mejor que la media histórica?

| | ECM (x10^4) | R2 fuera de muestra % | acierto de signo % |
|---|---|---|---|
| media | 21.091 | 0.000 | 60.091 |
| regimen | 21.586 | -2.348 | 58.725 |
| analogos | 22.027 | -4.442 | 55.539 |

Calibración de la probabilidad de subida (Brier, menor es mejor):

| | Brier |
|---|---|
| análogos | 0.250 |
| frecuencia histórica | 0.240 |

Estrategia ilustrativa (no pre-registrada, solo para dimensionar): estar en el mercado solo cuando el pronóstico es positivo.

| | exceso anual % | Sharpe | meses invertido % |
|---|---|---|---|
| regimen | 6.675 | 0.447 | 91.351 |
| analogos | 4.141 | 0.298 | 79.970 |
| siempre invertido | 7.506 | 0.472 | 100.000 |
