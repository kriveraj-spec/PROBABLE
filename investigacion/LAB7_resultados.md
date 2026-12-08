# LAB-7 · resultados

Generado por `herramientas/lab7.py` con el protocolo de la etiqueta `LAB-7`.

## Diseño (1996-01 a 2015-12)

| | meses | R² OOS % | t CW | p bruto | p ajustado | p SPA | CER anual % |
|---|---|---|---|---|---|---|---|
| VIX | 240.000 | -2.337 | -0.746 | 0.776 | 1.000 | 1.000 | -2.620 |
| VRP | 240.000 | 5.219 | 1.739 | 0.058 | 0.206 | 0.206 | 4.695 |
| TERM | 240.000 | -0.699 | -0.201 | 0.575 | 0.998 | 1.000 | -0.538 |
| CREDIT | 240.000 | -0.576 | -0.284 | 0.612 | 1.000 | 1.000 | 0.038 |
| SLOPE | 60.000 | -17.012 | -0.756 | 0.783 | 1.000 | 1.000 | -2.682 |
| COMB | 240.000 | 2.436 | 1.706 | 0.060 | 0.217 | 0.217 | 3.839 |

Pasan el diseño (p ajustado < 0,05 y R² > 0): ninguna.

La validación no se abre: ninguna variante pasó el diseño.

## Lectura (Claude)

- **No pasa.** Ninguna variante supera el diseño tras corregir por seis comparaciones. La validación 2016–2024 queda sin abrir y sin gastar.
- **La mejor es la prima de varianza (VRP), como predice la literatura:** R² fuera de muestra de 5,2 %, t de Clark y West de 1,74 y p bruto de 0,058. La combinación (COMB) da 2,4 % con t de 1,71. Ambas quedan en p ajustado ≈ 0,21.
- **La ganancia está concentrada en las crisis.** Casi la mitad de la mejora de VRP viene de 2008–2009 y otra parte grande de 2011. Sin 2008–2009, su R² cae a 3,5 %. La señal funciona sobre todo cuando la volatilidad se dispara, que es también lo que se reporta en la literatura.
- **El valor económico** (+4,7 % anual de equivalente cierto para VRP) es descriptivo y no decide nada. Además está inflado por la ventana de crisis y no incluye la incertidumbre del peso estimado.
- **Nivel del VIX, tasas y crédito: nada.** Todos tienen R² negativo, en línea con Goyal, Welch y Zafirov (2024).
- **SLOPE** (VIX / VIX a 3 meses) solo tiene 60 meses de diseño y da R² de −17 %. Con tan poca muestra no se puede concluir nada.

## Revisión de implementación (hecha después de ver el resultado)

- Las unidades se comprobaron:
  - la varianza mensual implícita (VIX²/12/10⁴) y la realizada están en la misma escala, con una media de 0,003;
  - en octubre de 2008, VRP = −0,025, es decir, la varianza realizada superó a la implícita, como debe ser.
- No se encontró ningún error. No se cambió nada del protocolo.

## Qué queda

- VRP es el primer predictor **no derivado del precio** que se acerca al umbral, con una ventaja **condicional a régimen**: aparece en crisis y desaparece en calma.
- Si se retoma, debe hacerse con un protocolo nuevo y una sola hipótesis (VRP sola, sin las otras 5 variantes), con datos de diseño distintos a los ya vistos. Hoy no los hay sin tocar la prueba final.
- La propuesta es **no** reabrirlo ahora y dejarlo anotado como pista.
