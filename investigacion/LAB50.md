# LAB-50 · Subastas del Tesoro y bonos largos (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/lab50.py` se fusionan en `main` antes de descargar los datos. Corre en la nube (`laboratorio.yml`, opción `lab50`).

## Por qué

Lou, Yan y Zhang (2013, «Anticipated and repurchased: Treasury auctions», RFS) muestran que los bonos del Tesoro bajan de precio en los días previos a cada subasta (los intermediarios deben absorber la nueva oferta) y se recuperan después. Las fechas se anuncian con semanas de antelación: es un evento con fecha conocida, como la Fed (LAB-44, que sí pasó). TLT está en la lista de activos y en la liga.

## Diseño fijo

- **Fechas:** subastas de notas y bonos con plazo original de 10, 20 y 30 años (incluidas reaperturas; sin TIPS), de fiscaldata.treasury.gov (API pública). Se guardan en `calibraciones/subastas_tesoro.json`. Si salen menos de 250 en 2016–2024, no se corre.
- **Datos:** cierre diario (última vela 15 min SIP) de TLT, 2016–2024. 2025+ sellado.
- **Hipótesis (TLT):**
  - **H1:** los 5 rendimientos diarios que terminan el día de la subasta rinden **menos** que los demás días.
  - **H2:** los 3 días siguientes a la subasta rinden **más**.
- **Prueba:** bootstrap de dos muestras (10.000 réplicas, semilla 20261213), unilateral, Holm sobre las 2.
- **Descriptivo:** lo mismo para SPY; diferencia por bloques 2016–19, 2020–21, 2022–24.

## Adopción

Si pasa una: competidor congelado en la liga para TLT (baja en las ventanas previas, sube en las siguientes) y aviso en Situación los días de subasta, tras la congelación del vivo.

## Adenda C7

Objeción: «con ~30 subastas largas al año, las ventanas de 5 días cubren casi la mitad de los días y la comparación se diluye». Respuesta: se acepta; por eso el diseño fija 5 y 3 días como en el artículo y no se ajustan. Si la cobertura de días marcados pasa del 50 %, se informa.
