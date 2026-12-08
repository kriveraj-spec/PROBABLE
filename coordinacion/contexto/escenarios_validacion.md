# Validación del simulador de escenarios (B2)

Generado por `herramientas/escenarios.py`. Cada mes de 1970–2024 se simulan 2.000 escenarios con datos solo del pasado y se compara con lo que ocurrió. Caída = exceso del mercado menor que −5 % a un mes o −10 % a tres meses.

| | meses | cobertura 5–95 % (ideal 90) | P(caída) media prevista % | caídas reales % | Brier caída (menor es mejor) |
|---|---|---|---|---|---|
| ('1m', 'sin condicionar') | 659.000 | 87.102 | 9.410 | 10.015 | 0.090 |
| ('1m', 'volatilidad de hoy') | 659.000 | 91.047 | 10.921 | 10.015 | 0.086 |
| ('3m', 'sin condicionar') | 657.000 | 89.193 | 7.383 | 7.610 | 0.070 |
| ('3m', 'volatilidad de hoy') | 657.000 | 91.933 | 8.997 | 7.610 | 0.069 |

Cobertura del intervalo 5–95 % a un mes, por régimen de volatilidad (ideal 90):

| | sin condicionar | volatilidad de hoy |
|---|---|---|
| calma | 96.899 | 93.023 |
| normal | 90.438 | 90.438 |
| tension | 79.570 | 90.681 |
