# Activos de seguimiento y ficha «analizar» (9 dic 2026)

## Validación por activo

Cada activo tiene su propia calibración: cierres diarios de Alpaca hasta 2024 y su volatilidad propia como escala.

- **Acciones y ETF:** se calibra en 2016–2021 y se prueba en 2022–2024.
- **Cripto:** Alpaca solo tiene datos desde 2021, así que se calibra en 2021–2022 y se prueba en 2023–2024.
- **Referencia:** entre paréntesis, un rango fijo de rendimientos.

| Activo | Qué es | Vol. anual mediana | h | Cobertura 5–95 % (fija) | Brier caída (fija) |
|---|---|---:|---:|---|---|
| GLD | oro (ETF) | 14 % | 1 | 89.8 % desde 2022 (87.9 %) | 0.0027 (0.0027) |
| GLD | oro (ETF) | 14 % | 2 | 89.6 % desde 2022 (87.4 %) | 0.0014 (0.0013) |
| GLD | oro (ETF) | 14 % | 5 | 91.6 % desde 2022 (88.6 %) | 0.0001 (0.0000) |
| CPER | cobre (ETF de futuros) | 22 % | 1 | 90.3 % desde 2022 (88.4 %) | 0.0220 (0.0221) |
| CPER | cobre (ETF de futuros) | 22 % | 2 | 88.8 % desde 2022 (87.1 %) | 0.0196 (0.0196) |
| CPER | cobre (ETF de futuros) | 22 % | 5 | 88.2 % desde 2022 (85.4 %) | 0.0230 (0.0237) |
| FCX | Freeport-McMoRan, minera de cobre y oro | 37 % | 1 | 89.9 % desde 2022 (94.1 %) | 0.0990 (0.1004) |
| FCX | Freeport-McMoRan, minera de cobre y oro | 37 % | 2 | 88.7 % desde 2022 (95.1 %) | 0.0984 (0.0996) |
| FCX | Freeport-McMoRan, minera de cobre y oro | 37 % | 5 | 88.9 % desde 2022 (93.2 %) | 0.0982 (0.0982) |
| SCCO | Southern Copper, minera de cobre | 36 % | 1 | 89.9 % desde 2022 (85.2 %) | 0.0698 (0.0691) |
| SCCO | Southern Copper, minera de cobre | 36 % | 2 | 87.4 % desde 2022 (83.1 %) | 0.0735 (0.0730) |
| SCCO | Southern Copper, minera de cobre | 36 % | 5 | 88.0 % desde 2022 (83.3 %) | 0.0722 (0.0721) |
| NVDA | Nvidia | 55 % | 1 | 90.4 % desde 2022 (84.0 %) | 0.1257 (0.1307) |
| NVDA | Nvidia | 55 % | 2 | 89.5 % desde 2022 (79.8 %) | 0.1247 (0.1305) |
| NVDA | Nvidia | 55 % | 5 | 92.0 % desde 2022 (82.1 %) | 0.1111 (0.1148) |
| AAPL | Apple | 24 % | 1 | 92.0 % desde 2022 (90.3 %) | 0.0358 (0.0371) |
| AAPL | Apple | 24 % | 2 | 89.7 % desde 2022 (90.0 %) | 0.0375 (0.0384) |
| AAPL | Apple | 24 % | 5 | 90.0 % desde 2022 (89.8 %) | 0.0319 (0.0323) |
| MSFT | Microsoft | 25 % | 1 | 90.7 % desde 2022 (86.4 %) | 0.0405 (0.0409) |
| MSFT | Microsoft | 25 % | 2 | 88.8 % desde 2022 (84.0 %) | 0.0439 (0.0449) |
| MSFT | Microsoft | 25 % | 5 | 89.4 % desde 2022 (82.6 %) | 0.0220 (0.0222) |
| BTC/USD | bitcoin | 39 % | 1 | 87.9 % desde 2023 (96.3 %) | 0.0739 (0.0792) |
| BTC/USD | bitcoin | 39 % | 2 | 87.4 % desde 2023 (95.1 %) | 0.0629 (0.0716) |
| BTC/USD | bitcoin | 39 % | 5 | 86.5 % desde 2023 (96.1 %) | 0.0662 (0.0757) |
| ETH/USD | ether | 44 % | 1 | 89.5 % desde 2023 (98.4 %) | 0.0949 (0.1082) |
| ETH/USD | ether | 44 % | 2 | 88.6 % desde 2023 (98.5 %) | 0.0889 (0.0999) |
| ETH/USD | ether | 44 % | 5 | 87.7 % desde 2023 (97.8 %) | 0.0919 (0.1064) |
| PEPE/USD | PEPE (memecoin) | — | 1 | sin historia en Alpaca antes de 2025 | — |
| PEPE/USD | PEPE (memecoin) | — | 2 | sin historia en Alpaca antes de 2025 | — |
| PEPE/USD | PEPE (memecoin) | — | 5 | sin historia en Alpaca antes de 2025 | — |

- **Cobertura:** el rango acierta entre 86,5 y 92 % en los 9 activos y en los 3 horizontes, cerca del 90 % buscado. El rango fijo, en cambio, va de 80 % a 98 %: sobra en cripto y falta en Nvidia y Microsoft.
- **Cripto:** queda algo estrecha (86–89 %). Se corregirá con la escala aprendida en vivo.
- **PEPE:** Alpaca no tiene su historia antes de 2025, que sigue sellada. Se podrá calibrar con datos en vivo, después de unas 8 semanas.
- **Acciones individuales:** sin fechas de reportes de resultados todavía. La ficha avisa que hay que revisarlas.

## Ficha

`uv run python -m herramientas.analizar NVDA` (o `BTC/USD`, `GLD`…) escribe `salidas/fichas/<activo>.md` y su gráfico. Muestra solo datos en vivo desde el 2026-12-09, con:

- la volatilidad realizada en barras de 15 minutos;
- rangos a 2 horas, 1, 2 y 5 días;
- P(caída);
- tamaño máximo;
- costo real: spread SIP medido; en cripto, la cotización de Alpaca más 0,25 % de comisión por lado;
- confianza;
- qué haría y por qué.

La subida histórica media no es una señal de dirección. En empresas elegidas por su historia, además, está inflada.
