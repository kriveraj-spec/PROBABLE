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

## Calibración del riesgo de caída > 3 % (calibrado hasta 2009, probado 2010–2024)

Cuando el agente anuncia un tramo de probabilidad, ¿cae así de seguido?

| Activo | 0–5 % | 5–10 % | 10–20 % | 20 % o más |
|---|---|---|---|---|
| SPY | 2,9 → 2,8 % | 7,0 → 6,2 % | 13,6 → 13,5 % | 23,5 → 20,0 % |
| DIA | 2,9 → 2,7 % | 7,4 → 5,9 % | 14,0 → 12,0 % | 24,3 → 18,2 % |
| IWM | 3,8 → 2,1 % | 7,4 → 6,8 % | 13,9 → 12,7 % | 23,8 → 20,2 % |
| QQQ | — | 8,4 → 3,0 % | 14,5 → 7,8 % | 24,5 → 16,6 % |

(anunciada → real). SPY, DIA e IWM están bien calibrados, con un leve exceso de prudencia en el tramo alto. QQQ **exagera el riesgo casi al doble**, porque su calibración hasta 2009 está dominada por la burbuja de 2000–2002. En vivo se calibra con toda la historia hasta 2024, que diluye ese efecto, y el diario de aciertos corrige la escala con los errores. La calibración en vivo se publica en `coordinacion/Pronostico_diario.md`.

## Ampliación a sectores, bonos y oro (9 dic 2026)

El mismo método, calibrado hasta 2009 y probado en 2010–2024. Para bonos (TLT) y oro (GLD) la escala es su **propia volatilidad** (media exponencial, λ = 0,94), porque el VIX mide el riesgo de las acciones, no el de esos activos.

| Activo | Escala | Cobertura 5–95 % | Calma / normal / tensión | Brier caída > 3 % (fija) |
|---|---|---|---|---|
| XLE | VIX | 93,2 % | 94 / 94 / 92 % | 0,1258 (0,1301) |
| XLF | VIX | 93,8 % | 94 / 94 / 94 % | 0,0881 (0,0945) |
| XLK | VIX | 86,5 % | 86 / 86 / 87 % | 0,0852 (0,0870) |
| XLV | VIX | 86,4 % | 81 / 87 / 91 % | 0,0547 (0,0550) |
| TLT | propia | 90,4 % | 85 / 90 / 96 % | 0,0560 (0,0567) |
| GLD | propia | 88,2 % | 81 / 90 / 94 % | 0,0618 (0,0649) |

- Con el VIX, TLT cubría solo 77 % (68 % en calma). Esto confirma que su riesgo no sigue al de las acciones.
- XLK y XLV quedan algo estrechos (≈ 86 %). La corrección de escala en vivo los ajusta tras 40 calificaciones.
- **Debilidad declarada:** elegir la escala por tipo de activo es una decisión de mecanismo, pero se tomó viendo estos números de 2010–2024. Por eso, la validación válida de esa elección es la vigilancia en vivo, no esta tabla.
- En vivo, TLT y GLD necesitan 20 sesiones desde el 2026-12-09 para estimar su volatilidad sin tocar el bloque sellado. Los demás activos empiezan con el primer cierre.
