# LAB-5 · Cambio de mes y momentum de industrias con historia larga (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-5` antes de calcular cualquier rendimiento con estos datos. Fecha: 2026-12-08.

## Por qué

- LAB-4 no descartó estas ideas: no tenía potencia (58 meses, efecto mínimo detectable ≈ 1 % mensual).
- La biblioteca de Kenneth French da rendimientos diarios del mercado de EE. UU. y de 10 industrias desde 1926: unas 12 veces más meses.
- LAB-5 pregunta si los dos efectos con más respaldo publicado existen con un tamaño que sobreviva a los costos de operar ETF, y si siguen vivos **después** de publicarse.

## Literatura y qué se espera

| Efecto | Referencias | Hallazgo publicado | Riesgos conocidos |
|---|---|---|---|
| Cambio de mes (TOM) | Ariel (1987); Lakonishok y Smidt (1988); McConnell y Xu (2008, *FAJ*); Etula et al. (2020, *RFS*) | Los días de −1 a +3 concentran casi todo el rendimiento del mercado (1926–2005, y en 31 de 35 países). El mecanismo propuesto es el ciclo de pagos y la demanda de liquidez de fin de mes; McConnell y Xu no encontraron flujos que lo expliquen. | Algunos trabajos recientes reportan que se debilita en submuestras nuevas. |
| Momentum de industrias | Moskowitz y Grinblatt (1999) | El rendimiento pasado de una industria predice el del mes siguiente. | Hay reportes de que deja de funcionar hacia el año 2000. McLean y Pontiff (2016) estiman que las anomalías caen ≈ 58 % después de publicarse. |

**Expectativa honesta antes de mirar:**
- El TOM debería aparecer en 1926–1987, porque esa es la muestra en la que se descubrió.
- En validación, el tamaño esperado tras el decaimiento es ≈ 0,25 % por ventana.
- El momentum de industrias probablemente esté débil o muerto después del 2000.

## Datos

- `F-F_Research_Data_Factors_daily`: mercado = Mkt-RF + RF.
- `10_Industry_Portfolios_Daily`: ponderado por valor.
- Rendimientos de cierre a cierre. Se descarta todo lo posterior al 2024-12-31 al leer; la prueba final de PROBABLE sigue sellada.

## Periodos

| Uso | Periodo | Motivo |
|---|---|---|
| Diseño (réplica) | 1926-07 a 1987-12 | Anterior a la publicación de Lakonishok y Smidt y de Moskowitz y Grinblatt. |
| Descriptivo | 1988 a 2005 | Ya está dentro de la muestra de McConnell y Xu, así que no es independiente. |
| Descriptivo | 2016 a 2021 | Ya lo vi con ETF en LAB-4 (TOM con t = 0,80), lo que contaminaría la validación. |
| **Validación** | 2006 a 2015 y 2022 a 2024 | Posterior a toda la literatura citada y no vista en LAB-4. Son 156 meses. |
| Prueba final | Desde 2025-01-02, con los ETF | Sellada. |

Un cambio de mes cuya ventana cruza dos periodos se descarta.

## Variantes (4)

| Nombre | Regla | Exceso x por observación |
|---|---|---|
| TOM_-1_+3 | Mercado desde el cierre de la sesión −2 hasta el cierre de la +3: sesiones −1, +1, +2, +3 (4 sesiones). | Neto (costo de ida y vuelta de SPY) − rendimiento medio de cualquier ventana de 4 sesiones del mismo periodo. |
| TOM_-4_+3 | Ídem, con las 4 últimas sesiones del mes (7 sesiones). | Ídem, con ventanas de 7 sesiones. |
| IND_6_0 | Al cierre del mes, se compran las 3 industrias con mejor rendimiento de los últimos 6 meses, a igual peso, durante el mes siguiente. | Neto (costo medio de los ETF sectoriales, ida y vuelta cada mes) − rendimiento igual ponderado de las 10 industrias. |
| IND_12_1 | Ídem, con los 12 meses previos sin el último ("12-1"). | Ídem. |

## Contraste y criterios

- **Diseño:**
  - prueba conjunta de las 4 variantes con Reality Check max-t, y SPA de Hansen como complemento;
  - remuestreo por mes, con bloques de media 3 meses, 2000 réplicas y semilla 20261208;
  - se pasa con p ajustado (Reality Check) < 0,05 y exceso > 0.
- **Validación**, solo para las variantes que pasen el diseño y sin cambios:
  - exceso > 0 con p unilateral < 0,05 / k, donde k es el número de variantes que llegan (Bonferroni);
  - mismo bootstrap por bloques, centrado.
- **Prueba final:** no se abre en LAB-5. Si alguna variante supera la validación, se redacta un protocolo aparte para los ETF a partir de 2025, con el umbral del cerebro (C3), y se consulta a Rivera.
- **Robustez** (descriptiva, no decide):
  - exceso por década;
  - con costo doble;
  - TOM con mercado ponderado por igual no está disponible en este archivo, así que no se hace;
  - en IND, cuántos meses gana cada industria.

## Potencia (calculada antes de mirar, con σ de la literatura)

Se supone σ ≈ 2 % por ventana de TOM (≈ 1 % diario) y ≈ 2 % mensual para la diferencia de IND frente al promedio.

| | n | Efecto mínimo detectable (80 % de potencia) |
|---|---|---|
| Diseño (2 variantes por familia) | ≈ 730 meses | ≈ 0,21 % |
| Validación (1 variante) | 156 meses | ≈ 0,40 % |

Con un efecto real de 0,25 % tras el decaimiento, la potencia de la validación es **≈ 0,47**. Eso significa que un fracaso en validación sería poco informativo y así se registrará en el cerebro (potencia 0,47). Es la limitación principal de este protocolo, y no se puede corregir sin tocar los años sellados.

## Registro en el cerebro

Antes de correr se agregan LAB-5-TOM y LAB-5-IND al registro con la etiqueta `LAB-5`. Las dos propuestas pasaron `probable.propuestas.revisar`.
