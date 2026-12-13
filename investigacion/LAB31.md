# LAB-31 · Volatilidad realizada de 15 minutos para cripto (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-31`). Fecha: 2026-12-10.

## Por qué

LAB-25 adoptó la volatilidad realizada de 15 minutos para acciones, bonos, oro y cobre, pero dejó fuera la cripto. BTC/USD y ETH/USD siguen usando la media exponencial de los cierres diarios, y por eso en vivo esperan unos 20 días antes de pronosticar. La cripto opera las 24 horas, así que sus barras de 15 minutos cubren todo el día y la realizada debería medir su riesgo con más precisión que en las acciones.

## Diseño fijo

- **Datos:**
  - Barras de 15 minutos de BTC/USD y ETH/USD (Alpaca), con el día UTC completo de 96 franjas (`intradia.sesion(cripto=True)`).
  - Calibración 2021–2022; prueba 2023–2024, igual que el corte de cripto de `activos.cortes`. El bloque 2025+ sigue sellado.
- **A (vigente):** media exponencial de rendimientos diarios (`pronostico.vol_propia`, λ = 0,94).
- **B:** realizada de LAB-25 (`lab25.realizada`): suma de rendimientos de 15 minutos al cuadrado más el salto entre días, con media exponencial λ = 0,94.
- **Métrica principal:** puntaje de Winkler del rango 5–95 % a 1 día, con cuantiles de z calibrados por activo hasta 2022-12-31.
- **H1:** B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × mes (48 conglomerados; con trimestres serían 16, muy pocos), 4000 réplicas, semilla 20261209, p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, el diario a 2 horas y la ficha de cripto usan la realizada. En vivo arranca con 5 días, como en LAB-25. Se valida en vivo.
- **Descriptivo:**
  - Puntaje y cobertura por activo.
  - El puntaje a 2 horas.

## Adenda C7

```propuesta
{"id": "LAB-31", "mecanismo": "La varianza realizada con 96 barras al día mide el riesgo de hoy con mucho menos ruido que un solo rendimiento diario; como la cripto opera 24 horas no hay hueco nocturno que la contamine, y la volatilidad cripto se agrupa con fuerza", "referencia": "Andersen, Bollerslev, Diebold y Labys 2003 (Modeling and forecasting realized volatility, Econometrica); LAB-25", "informacion": "barras de 15 minutos de BTC/USD y ETH/USD (Alpaca)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 1460, "sigma": 0.04, "efecto_esperado": 0.004}
```
