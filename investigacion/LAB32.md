# LAB-32 · La mezcla VIX + volatilidad realizada en el pronóstico a 5 sesiones (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-32`). Fecha: 2026-12-10.

## Por qué

LAB-30 mostró que mezclar el VIX con la volatilidad realizada de 15 minutos mejora el rango a 1 sesión de los 8 ETF de acciones. Ya se adoptó en el diario a 2 horas y en la ficha. El pronóstico principal del agente, el de 5 sesiones (`pronostico_diario`), sigue usando solo el VIX para esos ETF. Este protocolo comprueba si la mejora se mantiene a 5 sesiones antes de llevarla allí. No se adopta por extrapolación: la información realizada pierde valor con el horizonte, y el VIX está construido a 30 días.

## Diseño fijo

- **Datos, ETF, A, B y peso (0,5):** idénticos a LAB-30 (`herramientas/lab30.py`).
- **Horizonte:** 5 sesiones (`pronostico.tabla_z(cierre, σ, 5)`).
- **Periodos:** calibración hasta 2021-12-31; prueba 2022–2024. El bloque 2025+ sigue sellado.
- **Métrica:** puntaje de Winkler del rango 5–95 % a 5 sesiones, con cuantiles de z calibrados por ETF.
- **H1:** B tiene menor puntaje medio que A. Bootstrap por conglomerados ETF × trimestre (el de LAB-24, que absorbe el solapamiento de ventanas), p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, `pronostico_diario` usa la mezcla para esos ETF en los horizontes de 1, 2 y 5 sesiones. Los de 1 y 2 sesiones quedan respaldados por LAB-30. Se valida en vivo.
- **Descriptivo:** puntaje y cobertura por ETF.

## Adenda C7

```propuesta
{"id": "LAB-32", "mecanismo": "El VIX anticipa la volatilidad del mercado a 30 días y la realizada aporta la del propio ETF; a 5 sesiones ambas fuentes siguen siendo informativas y sus errores no están perfectamente correlacionados, así que el promedio debería seguir mejorando el rango", "referencia": "Blair, Poon y Taylor 2001; LAB-30", "informacion": "VIX diario (FRED) y varianza realizada de barras de 15 minutos de 8 ETF de acciones", "frecuencia": "diaria (horizonte de 5 sesiones)", "variantes": 1, "n_esperado": 6000, "sigma": 0.04, "efecto_esperado": 0.002}
```
