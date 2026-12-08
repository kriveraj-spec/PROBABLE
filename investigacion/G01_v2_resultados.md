# G01 v2 · resultados y dictamen

Protocolo: [G01 v2](G01_v2.md), congelado con la etiqueta `G01-v2` antes de calcular rendimientos. Rendimientos en % por oportunidad a 4 h, netos del diferencial SIP, sin la vela de las 9:30 ET. Se usaron 15.576 cotizaciones SIP y ninguna oportunidad quedó sin cotización. Reproducir con `uv run python -m herramientas.estudio_g01_v2`.

## Dictamen (Claude, 8 dic 2026)

**G01 v2 no pasa la etapa 1. El volumen relativo alto no mejora las rupturas de 15 minutos a 4 h, ni en SPY ni en otros 9 ETF.** Por protocolo, la prueba final 2025–2026 **no se usa** y queda intacta para otra hipótesis. Con v1 y v2, la familia G01 queda cerrada: este filtro de volumen se descarta.

| Criterio | Valor | ¿Cumple? |
|---|---|---|
| 1. Coeficiente de B > 0 con p < 0,05 (agrupado por sesión) | −0,009 %, p = 0,65 | **No** |
| 2. Media de B > 0 neta | +0,001 % | Sí, pero es casi cero |
| 3. B supera al placebo de rango | 0,001 % frente a −0,008 % | Sí |
| 4. B − (A sin B) > 0 en al menos 6 de 9 ETF | 5 de 9 | **No** |
| 5. Réplica IEX con coeficiente > 0 | −0,010 %, p = 0,62 | **No** |

Lo que enseña, sin valor confirmatorio:

- **La pista de v1 era ruido.** Con las reglas v2, el propio SPY 2016–2024 da un coeficiente de −0,001 %. La ventaja sin apertura que se vio en v1 venía solo del tramo de validación.
- **El signo cambia de año en año**: negativo de 2016 a 2020, positivo de 2021 a 2023 y negativo en 2024. Es el patrón de un efecto que depende del régimen de mercado, no de una regla estable.
- **Las rupturas en sí no rinden nada** después del diferencial: la media de A es +0,009 % por operación en los 9 ETF. Comprar una ruptura de 15 minutos y esperar 4 h no deja ventaja.
- El resultado no depende del tipo de activo: es negativo tanto en los 7 ETF de acciones como en TLT y GLD.

## Tablas

### Muestras

| Muestra | A | B | media A | media B | A sin B | coef B | p agrupado | placebo | control | p control | mediana B | sesiones |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 9 ETF SIP 2016–2024 (confirmatoria) | 6443 | 1726 | 0.009 | 0.001 | 0.012 | -0.009 | 0.6513 | -0.008 | 0.007 | 0.687 | 0.024 | 1934 |
| 9 ETF IEX 2020–2024 | 3092 | 995 | 0.016 | 0.005 | 0.021 | -0.010 | 0.6228 | 0.010 | 0.011 | 0.637 | 0.057 | 943 |
| SPY SIP v2 (ya explorado) | 741 | 141 | 0.051 | 0.058 | 0.049 | -0.001 | 0.5087 | 0.072 | 0.060 | 0.531 | 0.103 | 741 |
| 7 ETF de acciones SIP | 5067 | 1214 | 0.010 | 0.002 | 0.013 | -0.009 | 0.6218 | -0.016 | 0.009 | 0.680 | 0.040 | 1625 |
| TLT y GLD SIP | 1376 | 512 | 0.005 | -0.000 | 0.008 | -0.008 | 0.6239 | 0.011 | 0.005 | 0.638 | -0.011 | 1067 |

### Por ETF (SIP)

| ETF | A | B | B − (A sin B) | media B |
|---|---|---|---|---|
| SPY | 741 | 141 | 0.009 | 0.058 |
| QQQ | 794 | 153 | -0.058 | 0.017 |
| IWM | 737 | 180 | -0.047 | -0.035 |
| DIA | 725 | 227 | 0.071 | 0.047 |
| XLF | 658 | 161 | 0.085 | 0.052 |
| XLK | 743 | 149 | 0.029 | 0.075 |
| XLE | 708 | 184 | -0.139 | -0.156 |
| XLV | 702 | 160 | 0.014 | 0.027 |
| TLT | 691 | 224 | -0.045 | -0.023 |
| GLD | 685 | 288 | 0.026 | 0.018 |

### Por año (9 ETF, SIP)

| Año | A | B | B − (A sin B) | media B |
|---|---|---|---|---|
| 2016 | 684 | 207 | -0.056 | -0.080 |
| 2017 | 705 | 242 | -0.031 | 0.004 |
| 2018 | 724 | 202 | -0.123 | -0.103 |
| 2019 | 731 | 213 | -0.050 | 0.006 |
| 2020 | 710 | 163 | -0.017 | -0.021 |
| 2021 | 740 | 180 | 0.015 | 0.072 |
| 2022 | 700 | 156 | 0.190 | 0.107 |
| 2023 | 735 | 179 | 0.052 | 0.098 |
| 2024 | 714 | 184 | -0.044 | -0.035 |

Oportunidades excluidas por falta de cotización: 0.

## Qué sigue

1. **Laboratorio de simulaciones en paralelo**, como acordamos: varias estrategias simples corriendo a la vez sobre los mismos datos históricos, con el mismo motor de reproducción, los mismos costos y control de comparaciones múltiples. Así se descartan rápido ideas como esta sin gastar la prueba final.
2. Para la próxima hipótesis conviene cambiar de familia en lugar de ajustar G01: por ejemplo, reversión después de movimientos extremos, o filtros de régimen (volatilidad y tendencia diaria), que es donde la tabla por año muestra que está la variación.
