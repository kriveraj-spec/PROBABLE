# LAB-45 · Calendario del mercado: vencimiento de opciones y vísperas de feriado (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/lab45.py` se fusionan en `main` antes de descargar los datos. Corre en la nube con `laboratorio.yml` (opción `lab45`).

## Por qué

LAB-44 mostró que un evento con fecha conocida (la Fed) sí mueve la dirección. Rivera pide abrir el abanico. Los eventos más baratos de probar salen del propio calendario de la bolsa, sin fuentes externas: el vencimiento mensual de opciones (tercer viernes) y los feriados. Ninguno se había probado en PROBABLE (LAB-4/5 vieron el cambio de mes).

## Diseño fijo

- **Datos:** cierre diario (última vela de 15 minutos SIP) de SPY, QQQ, IWM y DIA; rendimiento diario promedio de los 4; 2016–2024. 2025+ sellado.
- **Calendario:** sesiones del NYSE (`pandas_market_calendars`, XNYS). Vencimiento = tercer viernes; si es feriado, la sesión anterior.
- **Hipótesis** (diferencia de la media diaria frente a los demás días, en la dirección indicada):
  - **H1:** la semana del vencimiento (lunes a viernes) rinde **más** (Stivers y Sun 2013).
  - **H2:** la semana siguiente al vencimiento rinde **menos** (los mismos autores).
  - **H3:** la sesión anterior a un feriado entre semana rinde **más** (Ariel 1990; Kim y Park 1994).
- **Prueba:** bootstrap de dos muestras (10.000 réplicas, semilla 20261213), unilateral; corrección de Holm sobre las 3 al 5 %.
- **Descriptivo:** la diferencia por bloque (2016–19, 2020–21, 2022–24) y el porcentaje de días que suben.

## Adopción

- Una hipótesis que pase entra como libro paper con su placebo (mismos días de la semana en semanas sin evento) cuando termine la congelación del vivo, y como contexto en Situación.
- Si ninguna pasa, se registra y se sigue con otros eventos (resultados de empresas, subastas del Tesoro, rebalanceos de índices).

## Adenda C7

Objeción: «anomalías de calendario muy conocidas, probablemente ya arbitradas».

Respuesta: se acepta; por eso se prueban fuera de los años de los artículos originales (1990–2013) y con Holm. Unos 450 días por semana de evento y σ diaria ≈ 1,1 % dan un error estándar de ~5 pb en la diferencia: solo se verían efectos de ~12 pb por día o más. Un fallo se lee como «no demostrado».

```propuesta
{"id": "LAB-45", "mecanismo": "La cobertura de los vendedores de opciones empuja los precios hacia arriba en la semana del vencimiento y se deshace la semana siguiente; antes de un feriado, los vendedores en corto cierran y el ánimo sube", "referencia": "Stivers y Sun 2013 (Returns and option activity over the option-expiration week for S&P 100 stocks, JBF); Ariel 1990 (High stock returns before holidays, JF); Kim y Park 1994 (Holiday effects and stock returns, JFQA)", "informacion": "calendario del NYSE y cierres diarios SIP", "frecuencia": "diaria", "variantes": 3, "n_esperado": 450, "sigma": 0.011, "efecto_esperado": 0.0012}
```
