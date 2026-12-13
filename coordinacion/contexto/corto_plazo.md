# Corto plazo: un par de horas (9 dic 2026)

## Pronóstico a 2 horas (8 barras de 15 minutos)

- **Escala:** σ diaria del cierre anterior (VIX para acciones; volatilidad propia para TLT y GLD) por el perfil de la varianza a lo largo del día.
- **Calibración y prueba:** barras SIP; se calibra en 2016–2021 y se prueba en 2022–2024. Nunca cruza la noche. La referencia es un rango fijo de rendimientos.

| Activo | Ventanas | Cobertura 5–95 % (fija) | Apertura / media mañana / mediodía | Fija por tramo | Brier caída > 1 % (fija) |
|---|---:|---|---|---|---|
| SPY | 12801 | 85.3 % (84.0 %) | 86 / 87 / 84 % | 83 / 86 / 83 % | 0.02159 (0.02201) |
| QQQ | 12796 | 84.8 % (84.3 %) | 83 / 86 / 84 % | 79 / 87 / 84 % | 0.04207 (0.04312) |
| IWM | 12783 | 88.0 % (87.1 %) | 88 / 89 / 87 % | 82 / 89 / 88 % | 0.03782 (0.03892) |
| DIA | 12749 | 88.3 % (87.4 %) | 89 / 89 / 87 % | 86 / 89 / 86 % | 0.01383 (0.01408) |
| XLE | 12768 | 91.4 % (89.9 %) | 90 / 91 / 92 % | 82 / 91 / 92 % | 0.04678 (0.04874) |
| XLF | 12768 | 92.6 % (89.8 %) | 92 / 94 / 92 % | 86 / 91 / 90 % | 0.02135 (0.02191) |
| XLK | 12750 | 82.8 % (82.9 %) | 80 / 84 / 83 % | 76 / 85 / 83 % | 0.04498 (0.04596) |
| XLV | 12745 | 92.0 % (89.7 %) | 91 / 93 / 91 % | 87 / 92 / 89 % | 0.00861 (0.00870) |
| TLT | 12788 | 92.0 % (80.6 %) | 88 / 91 / 94 % | 71 / 80 / 85 % | 0.00717 (0.00715) |
| GLD | 12765 | 91.1 % (89.9 %) | 83 / 93 / 93 % | 82 / 91 / 93 % | 0.00412 (0.00406) |

- **Rango:** acierta 83–93 %. Iguala o supera al rango fijo en 7 de 10 mercados y lo supera con claridad en la apertura (por ejemplo, TLT 88 % frente a 71 %), que es donde el fijo falla.
- **Riesgo de caída de más de 1 %:** gana a la frecuencia fija en 8 de 10 mercados; en TLT y GLD empata.
- **Mercados estrechos:** SPY, QQQ y XLK quedan algo estrechos (83–85 %). La escala aprendida en vivo los corrige tras 40 calificaciones, que a este plazo llegan en 3 días.

## Costos y la regla de entrar

Medio spread mediano (SIP, 2016–2024), en puntos básicos: SPY 0,18 · QQQ 0,28 · DIA 0,30 · IWM 0,32 · GLD 0,33 · TLT 0,41 · XLV 0,48 · XLK 0,55 · XLE 0,73 · XLF 1,57.

El costo de ida y vuelta suma dos medios spreads y 1 pb de deslizamiento por lado: va de 2,4 pb (SPY) a 5,1 pb (XLF). Alpaca no cobra comisión.

La regla solo dice «entrar» si la ganancia esperada supera ese costo. Hoy la única ganancia esperada es la deriva histórica: menos de 0,1 pb en 2 horas, muy por debajo del costo. Por eso a 2 horas el agente **no dice «entrar» en ningún mercado**. Mide el riesgo (rango, P(caída), tamaño máximo) y espera a que una señal de dirección validada supere el costo.

## Vivo

`uv run python -m herramientas.intradia_vivo --ahora` califica lo vencido y pronostica cada barra nueva desde el 2026-12-09. Necesita el cierre anterior, así que los primeros pronósticos salen el 10 de diciembre.

## Activos concretos a 2 horas (9 dic 2026)

Se usa el mismo método, con su volatilidad propia como escala diaria. Calibración 2016–2021, prueba 2022–2024; CPER tiene menos barras porque cotiza menos.

| Activo | Ventanas | Cobertura 5–95 % (fija) | Apertura / media mañana / mediodía | Fija por tramo | Brier caída > 1 % (fija) |
|---|---:|---|---|---|---|
| CPER | 7059 | 87.9 % (88.1 %) | 86 / 88 / 89 % | 79 / 88 / 94 % | 0.02099 (0.02094) |
| FCX | 12746 | 90.4 % (94.5 %) | 92 / 90 / 90 % | 90 / 95 / 96 % | 0.08765 (0.09132) |
| SCCO | 12731 | 92.0 % (89.3 %) | 92 / 92 / 92 % | 81 / 90 / 92 % | 0.06450 (0.06417) |
| NVDA | 12801 | 88.9 % (82.3 %) | 87 / 90 / 88 % | 72 / 84 / 85 % | 0.12374 (0.12872) |
| AAPL | 12801 | 86.5 % (87.6 %) | 86 / 88 / 85 % | 82 / 90 / 88 % | 0.04937 (0.05039) |
| MSFT | 12793 | 90.2 % (87.0 %) | 88 / 91 / 90 % | 80 / 89 / 88 % | 0.04761 (0.04838) |

El rango acierta 86,5–92 %. En la apertura, el rango fijo falla mucho (Nvidia 72 %) y este no (87 %). Los 6 entran al diario en vivo. Cripto queda pendiente, porque opera las 24 horas y necesita su propio perfil del día.

## Cripto a 2 horas

Día UTC completo, 96 franjas; el horizonte no cruza la medianoche UTC. Calibración 2021–2022, prueba 2023–2024.

| Activo | Ventanas | Cobertura 5–95 % (fija) | 00–08 / 08–16 / 16–24 UTC | Fija por tramo | Brier caída > 1 % (fija) |
|---|---:|---|---|---|---|
| BTC/USD | 63364 | 91.1 % (96.1 %) | 94 / 91 / 89 % | 98 / 95 / 95 % | 0.04652 (0.05144) |
| ETH/USD | 63446 | 90.9 % (97.4 %) | 92 / 91 / 89 % | 98 / 97 / 97 % | 0.06060 (0.07019) |

- **Rango:** acierta 91 %. El rango fijo calibrado en 2021–2022, años muy agitados, sobra (96–97 %).
- **Riesgo de caída:** el Brier gana con claridad.
- **Costo de ida y vuelta:** unos 72 pb, por la comisión de 0,25 % por lado, así que a 2 horas nunca conviene operar.
- **Arranque en vivo:** los pronósticos de los activos con volatilidad propia (los 6 nuevos, TLT, GLD, BTC y ETH) empiezan cuando haya 20 cierres en vivo. Cripto llega a 20 cierres hacia el 29 de diciembre y las acciones hacia el 8 de enero. Los ETF que usan el VIX empiezan el 10 de diciembre.

- **Escala de riesgo de los ETF de acciones (LAB-30):** mitad VIX y mitad volatilidad realizada de 15 minutos. Hasta juntar 5 días de realizada en vivo, se usa solo el VIX.
