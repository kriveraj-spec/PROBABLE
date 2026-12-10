# LAB-36 · Mezcla VIX + volatilidad propia a 5 sesiones, con la escala aprendida como en vivo (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-36`). Fecha: 2026-12-10.

## Por qué

- **LAB-32:** la mezcla 50/50 del VIX con la volatilidad realizada de 15 minutos mejoró el rango a 5 sesiones 1,9 % (p 0,0003). Su cobertura quedó en 86,999 %, bajo el mínimo de 87 %, y no se adoptó.
- **LAB-35:** el sistema en vivo no usa la escala cruda sino la corregida con la escala aprendida (`ajuste_aprendido`). Con ella la cobertura sube a 89,2 %.
- **Esta prueba:** compara los dos tal como funcionarían en vivo, ambos con la escala aprendida. Es la siguiente propuesta de `investigacion/Diagnostico.md`.

## Diseño fijo

- **Datos:**
  - Activos: los 8 ETF de `lab30.ETF`.
  - Cierres y volatilidad realizada de las barras SIP de 15 minutos (`lab25.realizada`).
  - VIX de FRED.
  - Calibración hasta 2021-12-31; prueba 2022–2024. El bloque 2025+ sigue sellado.
- **A:** escala VIX. **B:** escala `lab30.mezcla(VIX, realizada)`.
- **Corrección en vivo, en los dos:**
  - Cuantiles 5/95 % de z de calibración × escala × k.
  - k = `ajuste_aprendido` con los z de la prueba cuyo resultado ya se conocía (k = 1 hasta tener 40). Es la simulación de `lab35.simular`, columnas A.
- **Horizonte principal:** 5 sesiones. Los de 1 y 2 solo se describen.
- **Métrica:** puntaje de Winkler con α 0,10.
- **H1:** B tiene menor puntaje medio que A. Bootstrap por conglomerados activo × trimestre (`lab24.prueba`), p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, `pronostico_diario` usa la mezcla para los 8 ETF en sus 3 horizontes, con la volatilidad realizada de las barras en vivo. Se valida en vivo.

## Adenda C7

- **Objeción:** «la información 'cierres diarios (Stooq) y VIX (FRED) de los 10 activos del pronóstico diario' ya se probó y se descartó».
  - **Respuesta:** esta prueba usa barras de 15 minutos y VIX de 8 ETF, no esa información.
  - La misma combinación pasó en LAB-30 (p < 0,001) y en LAB-32 (p 0,0003).
  - Aquí solo se añade la corrección que el sistema ya aplica en vivo.

```propuesta
{"id": "LAB-36", "mecanismo": "La volatilidad realizada de alta frecuencia aporta información sobre el riesgo de la semana siguiente que el VIX no contiene; la ventaja de la mezcla debería mantenerse cuando ambos rangos se corrigen con la misma escala aprendida, porque esa corrección ajusta el nivel pero no la información de cada día", "referencia": "Andersen, Bollerslev, Diebold y Labys 2003 (Modeling and forecasting realized volatility, Econometrica); Christensen y Prabhala 1998", "informacion": "barras de 15 minutos SIP y VIX diario de 8 ETF de acciones", "frecuencia": "diaria (horizonte de 5 sesiones)", "variantes": 1, "n_esperado": 6000, "sigma": 0.04, "efecto_esperado": 0.002}
```
