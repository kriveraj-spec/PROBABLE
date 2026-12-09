# Validación del pronóstico diario a 5 sesiones (`probable/pronostico.py`)

Método: el rendimiento a 5 sesiones se mide en unidades de la volatilidad que implicaba el VIX ese día; la distribución se aprende con datos hasta 2009 y se prueba en 2010–2024, sin tocar el bloque sellado. Referencia: un rango fijo de rendimientos crudos (sin VIX).

| Activo | Cobertura 5–95 % | Fija | Calma / normal / tensión (VIX) | Fija por tercil | Brier caída > 3 % | Fija |
|---|---|---|---|---|---|---|
| SPY | 90,1 % | 93,7 % | 93 / 90 / 87 % | 99 / 98 / 84 % | **0,0609** | 0,0640 |
| QQQ | 97,2 % | 98,0 % | 97 / 97 / 97 % | 100 / 99 / 95 % | **0,0859** | 0,0940 |
| IWM | 91,6 % | 93,1 % | 93 / 91 / 91 % | 98 / 97 / 84 % | **0,0969** | 0,1003 |
| DIA | 89,6 % | 92,7 % | 90 / 90 / 89 % | 99 / 97 / 83 % | **0,0535** | 0,0565 |

Lectura:
- El rango escalado por el VIX acierta ≈ 90 % **en todos los regímenes**. El rango fijo es demasiado ancho en calma (99 %) y demasiado estrecho en tensión (84 %): justo cuando más importa, falla.
- P(caída > 3 % en 5 días) del modelo gana a la frecuencia fija en los 4 activos.
- QQQ queda ancho (97 %) porque su calibración incluye la burbuja de 2000–2002. El diario en vivo lo corregirá con `ajuste_aprendido` tras 40 calificaciones.
- P(sube) no tiene ventaja: en la calibración es 53–56 %, en la prueba subió el 56–61 % de las veces. Es la tendencia alcista, no una predicción.
