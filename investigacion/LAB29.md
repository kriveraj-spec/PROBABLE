# LAB-29 · Volatilidad con memoria larga (HAR) frente a la media exponencial (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-29`). Fecha: 2026-12-09.

## Por qué

Rivera pide que el agente acierte más. Lo que sí ha mejorado de forma comprobada es la medición del riesgo (LAB-25). Antes de este protocolo esbocé una prueba de dirección: mantener solo de noche. El revisor C7 la bloqueó por potencia insuficiente, porque con 3 años no se distinguiría un efecto de 3 pb diarios. No se corrió.

Este protocolo sigue la vía que sí tiene potencia. La media exponencial de LAB-25 pesa los días pasados de forma geométrica. El modelo HAR de Corsi (2009) combina la varianza de ayer, la de la última semana y la del último mes. Así capta que la volatilidad tiene memoria larga, y en la literatura suele pronosticar mejor que la media exponencial.

## Diseño fijo

- **Datos:** los 16 activos y las barras SIP de 15 minutos de LAB-25. Calibración hasta 2021-12-31; prueba 2022–2024. El bloque 2025+ sigue sellado.
- **RV diaria:** la de LAB-25, la suma de rendimientos de 15 minutos al cuadrado más el salto de la noche.
- **A (vigente):** media exponencial de la RV, λ = 0,94 (LAB-25).
- **B:** HAR logarítmico ajustado por activo con MCO, solo con datos hasta 2021-12-31: log RV(t+1) = b0 + b1 log RV(t) + b2 log RV semanal(t) + b3 log RV mensual(t), con promedios de 5 y 22 días. La σ anual es √(252 · exp(pronóstico)). El sesgo de nivel lo absorbe la calibración de cuantiles, igual que en A.
- **Métrica y prueba:** las de LAB-25.
  - Puntaje de intervalo de Winkler del rango 5–95 % a 1 sesión, con cuantiles de z calibrados hasta 2021.
  - H1: B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × trimestre (el de LAB-24), p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, el diario a 2 horas y la ficha usan el HAR. Se valida en vivo.
- **Descriptivo:**
  - Puntaje y cobertura por activo.
  - Los coeficientes ajustados.

## Adenda C7

```propuesta
{"id": "LAB-29", "mecanismo": "La volatilidad tiene memoria larga porque la mueven operadores con horizontes distintos (diario, semanal, mensual); un modelo que suma esas tres escalas pronostica la varianza de mañana mejor que una media exponencial de una sola escala", "referencia": "Corsi 2009 (A simple approximate long-memory model of realized volatility, Journal of Financial Econometrics); Andersen, Bollerslev, Diebold y Labys 2003", "informacion": "varianza realizada diaria de barras de 15 minutos de 16 activos (de LAB-25)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 12000, "sigma": 0.03, "efecto_esperado": 0.0015}
```
