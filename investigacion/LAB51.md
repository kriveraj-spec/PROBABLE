# LAB-51 · Prima por anuncio de resultados (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/lab51.py` se fusionan en `main` antes de la corrida en la nube (`laboratorio.yml`, opción `lab51`).

## Por qué

LAB-27 probó la deriva **después** del reporte (no pasó, p 0,104) y LAB-28 la sigue en vivo. Queda la otra mitad, la más replicada: las acciones suben **antes y durante** el anuncio de resultados (Frazzini y Lamont 2007, «The earnings announcement premium»; Barber, De George, Lehavy y Trueman 2013). La fecha del reporte se conoce con semanas de antelación: si existe, se puede decidir de antemano.

## Diseño fijo

- **Universo y fechas:** las 60 empresas de LAB-27 con CIK verificado en EDGAR; fechas de 8-K ítem 2.02 (mismo código, `lab27.reportes`).
- **Precios:** cierres diarios ajustados de Alpaca (SIP), SPY como mercado. Prueba en 2022–2024 (como LAB-27); 2016–2021 descriptivo; 2025+ sellado.
- **Medidas** (exceso logarítmico sobre SPY, menos el exceso diario medio del mismo activo ese año × días, para no premiar a las ganadoras de siempre):
  - **H1 (subida previa):** de t0−6 a t0−1 (5 sesiones que terminan en el cierre previo a la fecha del 8-K) > 0.
  - **H2 (prima del anuncio):** de t0−1 a t0+1 (cubre anuncios antes de la apertura y después del cierre) > 0.
- **Prueba:** bootstrap por trimestre de calendario (10.000 réplicas, semilla 20261213), unilateral; Holm sobre H1 y H2.

## Adopción

Si H1 pasa: competidor congelado en la liga (sube para la acción en los 5 días previos a su reporte) y libro paper con control tras la congelación. Si pasa H2: lo mismo, con la incertidumbre del gap del anuncio.

## Adenda C7

Objeción: «las 60 grandes de hoy son sobrevivientes». Respuesta: por eso se resta el exceso normal del mismo activo ese año; la prima medida es la de la ventana del anuncio frente a cualquier otra ventana de la misma acción.
