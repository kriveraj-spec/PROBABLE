# LAB-44 · resultados

Generado por `herramientas/lab44.py` con el protocolo de `investigacion/LAB44.md` (fusionado antes de la corrida).
Fechas FOMC confirmadas en federalreserve.gov: 66.

## H1 · ¿El rango de 2 horas se queda corto con el anuncio de las 14:00?

- En calibración (2016–2021), el rango normal cubrió 65.2 % de las ventanas FOMC (se promete 90 %). El rango FOMC es 2.10 veces el normal.
- Prueba 2022–2024 (22 reuniones, 2728 ventanas): cobertura en ventanas FOMC A 49.0 %, B 79.2 % (resto de ventanas A 89.0 %). Puntaje A − B +334.68 pb (positivo: B mejor), p 0.0000.
- **H1: no pasa.**

## H2 · ¿Sube el mercado antes del anuncio (deriva previa al FOMC)?

- 66 reuniones 2016–2024. Media de SPY, QQQ, IWM y DIA de 14:00 de la víspera a 13:45 del día: +24.5 pb frente a +5.6 pb en los demás días (costo 2.5 pb). Sube 61 % de las veces.
- Por bloque: 2016–2019 +8.0 pb; 2020–2021 +25.9 pb; 2022–2024 +45.3 pb.
- p neto 0.007; p frente al resto 0.018. **H2: pasa.**

## Cobertura del rango A en ventanas FOMC por activo (2022–2024)

| activo | ventanas | cobertura A | cobertura B |
|---|---:|---:|---:|
| AAPL | 176 | 48.3 % | 85.8 % |
| CPER | 92 | 30.4 % | 81.5 % |
| DIA | 176 | 44.3 % | 68.2 % |
| FCX | 176 | 51.1 % | 80.7 % |
| GLD | 176 | 34.1 % | 65.9 % |
| IWM | 176 | 40.3 % | 65.9 % |
| MSFT | 176 | 55.1 % | 88.6 % |
| NVDA | 176 | 53.4 % | 88.6 % |
| QQQ | 176 | 43.2 % | 75.6 % |
| SCCO | 172 | 57.6 % | 80.8 % |
| SPY | 176 | 45.5 % | 69.3 % |
| TLT | 176 | 58.0 % | 88.6 % |
| XLE | 176 | 68.2 % | 92.6 % |
| XLF | 176 | 44.3 % | 72.7 % |
| XLK | 176 | 43.8 % | 78.4 % |
| XLV | 176 | 57.4 % | 84.7 % |
