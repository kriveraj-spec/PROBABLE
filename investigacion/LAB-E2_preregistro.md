# LAB-E2 · ¿La misma prima aparece los días del IPC? Pista independiente (pre-registro)

Fecha: 2026-12-22 (Lima), escrito y subido a Git ANTES de correr nada con estas fechas. Pedido de Rivera: «busca
otras pistas independientes, sin relajar el criterio estricto».

## Por qué

LAB-E1 pasó: las acciones le ganan al bono a 10 años el día del informe de empleo, con el mercado en tendencia
alcista (1994–2015). La literatura de la «prima por anuncio macro» (Savor y Wilson, 2013) dice que la prima aparece en
los días de anuncios programados importantes, no solo en el de empleo. El IPC es otro anuncio, otro día y otra
oficina de datos: si la idea es real, debería verse también ahí. En 2016–24 el experimentador probó variantes de IPC
contra TLT y ninguna pasó el diseño, pero no esta exacta (mismo día, 1 sesión, tendencia alcista).

## Datos y regla (iguales a LAB-E1 con la adenda 1)

- Mercado total (Kenneth French) contra bono a la par a 10 años (curva diaria del Tesoro). Costos SPY + IEF.
- Fechas: archivo histórico de la BLS (`calibraciones/ipc_1994_2015.json`, 263 fechas). Tramo 1994–2015.
- Entrada al cierre de la sesión anterior al IPC, salida al cierre del día del IPC, solo si el mercado está sobre su
  media de 50 sesiones.

## Hipótesis y criterio (fijos)

- **H1:** placebo con cualquier sesión del tramo, 20.000 sorteos. PASA si n ≥ 40, media neta > 0, acierto ≥ acierto
  del placebo + 3 puntos y p < 0,01.
- **H2 (independencia de LAB-E1):** lo mismo sin los días de IPC a una sesión o menos de un informe de empleo.
  Cuenta solo si H1 pasa y H2 tiene media > 0 y p < 0,05.
- **Descriptivo:** sin filtro, tendencia bajista, mantener 2 sesiones, 1994–2003 contra 2004–2015 y año por año.

Si pasa, el IPC entra como segunda pista para la sombra (sin tocar el libro paper ni el vivo); si no, queda como
lección: la prima sería propia del empleo.
