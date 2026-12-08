# LAB-6 · resultados

Protocolo: [LAB6.md](LAB6.md), etiqueta `LAB-6`. Prueba final sellada.

## Veredicto

**No supera el protocolo.**
- Cumple el criterio principal: Developed ex US tiene un exceso de +0,32 % por cambio de mes, p = 0,029.
- No cumple el de operatividad: en los ETF de acciones el exceso es +0,35 %, pero p = 0,059 frente al umbral de 0,05.
- Según lo fijado antes de mirar, la familia del cambio de mes queda **cerrada**.

| Prueba | Meses | Exceso | t | p unilateral |
|---|---|---|---|---|
| **Developed ex US, 2006–2024** (criterio 1) | 227 | +0,32 % | 1,96 | **0,029** |
| Europa, 2006–2024 | 227 | +0,30 % | 1,65 | 0,054 |
| Japón, 2006–2024 | 227 | +0,29 % | 1,66 | 0,053 |
| Asia-Pacífico sin Japón, 2006–2024 | 227 | +0,38 % | 1,83 | 0,043 |
| **8 ETF de acciones, 2005–2015 y 2022–2024** (criterio 2) | 164 | +0,35 % | 1,60 | **0,059** |
| ETF de acciones, 2016–2021 (visto en LAB-4) | 71 | +0,28 % | 1,10 | 0,12 |
| Placebo TLT + GLD | 164 | −0,01 % | −0,04 | 0,51 |
| Developed ex US, 1990–2005 (descriptivo) | 185 | +0,55 % | 3,21 | 0,0005 |

- Los 8 ETF de acciones tuvieron exceso positivo en validación, entre +0,20 % (XLV) y +0,45 % (XLF).
- El placebo de bonos y oro no muestra el efecto, como predice el mecanismo de flujos hacia acciones.

## Lectura honesta

1. **La evidencia es coherente pero no concluyente.**
   - El mismo efecto, con la misma ventana fijada de antemano, aparece con un tamaño parecido (+0,29 % a +0,38 %) en cuatro regiones y en ocho ETF.
   - El placebo sale nulo.
   - Pero los mercados están correlacionados: si en un mes concreto el mercado global sube al cambio de mes, sube en todos a la vez. No son cinco pruebas independientes.
2. El cerebro le asigna un **20,5 %** de probabilidad de ventaja real, el valor más alto del proyecto. Sigue lejos de "demostrada".
3. **El protocolo manda cerrar la familia, y la cierro.**
   - Abrir la prueba final (2025+) con una hipótesis que falló su validación por poco es exactamente el tipo de decisión tomada después de ver los datos que este método existe para evitar.
   - La prueba final es única: si se gasta en esto y falla o pasa por suerte, se pierde para siempre.
4. **Costos:** con el costo real de cada ETF, el exceso neto sigue siendo +0,35 %. El costo de ida y vuelta (≈ 0,02–0,05 %) es pequeño frente al efecto. Si el efecto es real, operarlo es viable.

## Errores de programación detectados antes de mirar resultados válidos

1. El primer ensayo le pasó **precios** de los ETF a una función que espera rendimientos, y los números salieron absurdos (exceso de 10¹⁸ %).
   - Se corrigió la entrada.
   - `lab5.tom` ahora rechaza series que parecen de precios, con una prueba nueva.
2. El periodo de validación de los ETF incluía QQQ en 1999–2005, fuera de lo fijado en el protocolo (desde 2005-03).
   - Se corrigió para cumplir el protocolo.
   - El cambio empeoró el p de 0,052 a 0,059, así que no se ajustó a favor del resultado.

## Qué se podría hacer (decisión de Rivera, no mía)

La única forma legítima de seguir con esta idea es gastar la prueba final:
- ETF desde 2025 con el umbral del cerebro, p < 0,0304;
- con ≈ 23 meses, el error estándar sería ≈ 0,4 %, así que solo pasaría si el efecto fuera ≈ 1 % por cambio de mes;
- la potencia sería muy baja.

**Recomiendo no hacerlo:** se gastaría el único conjunto sellado en una prueba que casi seguro no puede decidir nada. Mejor esperar a tener más meses fuera de muestra (vigilancia simulada en vivo desde hoy) y decidir con 3 a 5 años de datos nuevos.
