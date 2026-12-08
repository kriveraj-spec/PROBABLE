# LAB-10 · resultados

Generado por `herramientas/lab10.py` con el protocolo de la etiqueta `LAB-10`.

## Diseño (1994-01 a 2009-12)

| | meses | neto anual % | Sharpe | caída máx % | peor mes % | t (Sharpe > acciones) | p bruto | p ajustado | p SPA |
|---|---|---|---|---|---|---|---|---|---|
| SOLO_ACCIONES | 192.000 | 5.191 | 0.326 | -54.201 | -17.206 | — | — | — | — |
| RP_IGUAL | 192.000 | 4.948 | 0.864 | -19.729 | -10.026 | 2.567 | 0.007 | 0.013 | 0.013 |
| RP_TENDENCIA | 192.000 | 4.782 | 1.092 | -6.476 | -4.560 | 2.572 | 0.009 | 0.013 | 0.013 |
| RP_VOLOBJ | 191.000 | 8.786 | 0.879 | -30.615 | -13.684 | 2.398 | 0.009 | 0.018 | 0.018 |

Pasan el diseño (p ajustado < 0,05, exceso neto > 0 y caída menor que solo acciones): RP_IGUAL, RP_TENDENCIA, RP_VOLOBJ.

### Primas por separado en el diseño (descriptivo)

| | anual % | Sharpe | peor mes % | caída máx % |
|---|---|---|---|---|
| ACCIONES | 5.191 | 0.326 | -17.206 | -54.201 |
| PLAZO | 2.710 | 0.351 | -7.244 | -15.077 |
| CARRY | 4.420 | 0.617 | -10.519 | -27.997 |
| VOLATILIDAD | 1.940 | 0.864 | -5.353 | -10.147 |

Correlaciones en el diseño:

| | ACCIONES | PLAZO | CARRY | VOLATILIDAD |
|---|---|---|---|---|
| ACCIONES | 1.000 | -0.124 | 0.256 | 0.524 |
| PLAZO | -0.124 | 1.000 | -0.061 | -0.082 |
| CARRY | 0.256 | -0.061 | 1.000 | 0.442 |
| VOLATILIDAD | 0.524 | -0.082 | 0.442 | 1.000 |

## Validación (2010-01 a 2024-12), umbral p < 0.0167

| | meses | neto anual % | Sharpe | caída máx % | peor mes % | t (Sharpe > acciones) | p bruto | p ajustado | p SPA | pasa |
|---|---|---|---|---|---|---|---|---|---|---|
| SOLO_ACCIONES | 180.000 | 13.026 | 0.861 | -25.252 | -13.403 | — | — | — | — | None |
| RP_IGUAL | 180.000 | 3.491 | 0.689 | -9.982 | -6.632 | -1.196 | 0.886 | 0.957 | 1.000 | no |
| RP_TENDENCIA | 180.000 | 1.699 | 0.460 | -8.217 | -4.858 | -2.009 | 0.980 | 0.997 | 1.000 | no |
| RP_VOLOBJ | 180.000 | 5.602 | 0.602 | -18.044 | -13.264 | -1.603 | 0.943 | 0.985 | 1.000 | no |

## Error encontrado después de ver la validación (declarado)

- **El error:** la primera corrida dio la validación con solo 143 meses (131 en RP_VOLOBJ) en lugar de 180. Falta un dato de la OCDE: la tasa corta de EE. UU. de 2020-04. Ese mes sin carry dejaba sin volatilidad de 36 meses a toda la cartera durante 3 años (2020-05 a 2023-04).
- **La corrección:** cubrir un solo mes faltante con el mes anterior (`ffill(limit=1)`). Es mecánica y el protocolo ya fijaba 180 meses.
- **No cambia la conclusión:**

| Variante | t original (143 meses) | t corregido (180 meses) |
|---|---|---|
| RP_IGUAL | −0,41 | −1,20 |
| RP_TENDENCIA | −1,91 | −2,01 |
| RP_VOLOBJ | −0,63 | −1,60 |

- La corrida original se conserva en [LAB10_resultados_original.md](LAB10_resultados_original.md).
- El diseño no cambia: no tenía huecos.

## Lectura (Claude)

- **En el diseño (1994–2009) la cartera de primas gana con claridad.**
  - El Sharpe es de 0,86 a 1,09, frente a 0,33 de solo acciones.
  - La caída máxima es de −6 % a −31 %, frente a −54 %.
  - Las tres variantes pasan el contraste (p ajustado ≈ 0,013).
- **En la validación (2010–2024) no le gana a solo acciones**, por dos razones:
  1. Las acciones de EE. UU. vivieron un periodo excepcional: 13 % anual con Sharpe 0,86, el doble de su promedio histórico.
  2. Las otras primas fueron flojas:
     - plazo: Sharpe 0,15, con una caída de −30 % en 2022;
     - carry: 0,23;
     - volatilidad: 0,47.
     Además, la correlación del carry y de la volatilidad con las acciones subió a ≈ 0,6, así que la diversificación ayudó menos.
- **Lo que sí se cumple:** las primas existen y la cartera las cobró con riesgo controlado.
  - RP_IGUAL rindió 3,5 % anual neto, con Sharpe 0,69 y caída máxima de −10 %, frente a −25 % de las acciones.
  - Es "cobrar primas con riesgo controlado", pero no "mejor que solo acciones" en ese periodo.
- **El freno de tendencia (RP_TENDENCIA) fue el mejor en el diseño y el peor en la validación.** Es el mismo patrón que LAB-8: la tendencia dejó de proteger después de 2010.

## Consecuencia para el proyecto

- Según el criterio pre-registrado, la hipótesis "una cartera de primas supera en Sharpe a solo acciones" queda **descartada en validación**.
- **Pregunta para Rivera:** el objetivo "cobrar primas con riesgo controlado" no exige ganarle a las acciones. Si lo que se busca es **menos caída con un retorno aceptable**, RP_IGUAL hizo eso en los dos periodos. Elegir ese objetivo después de ver los datos sería mover la portería. Por eso, si Rivera lo quiere, hay que pre-registrarlo como hipótesis nueva y evaluarlo en la prueba final sellada (2025 en adelante).

## Decisión de Rivera y análisis del apalancamiento (2026-12-08)

- **Meta elegida por Rivera:** "ganar más" que las acciones. Frente a esa meta, LAB-10 queda **descartada** tal como fue pre-registrada.
- **Propuesta evaluada:** apalancar la cartera de primas hasta la volatilidad de las acciones (risk parity), para superar su retorno con caídas no peores. **Decisión de Claude: no se pre-registra ni se gasta la prueba final con ella.** Hay tres motivos.
  1. **Ya está probada.** El contraste de LAB-10 compara la cartera escalada a la volatilidad de las acciones con las propias acciones: x_t = r_cartera · σ_acc/σ_cartera − r_acc. Es exactamente la versión apalancada, sin costo de financiamiento. En 2010–2024 dio t entre −1,2 y −2,0. Volver a registrarla como hipótesis "nueva" sería reempacar un fracaso.
  2. **El financiamiento la empeora.** Apalancar cuesta al menos la tasa libre de riesgo más un diferencial (≈ 1–2 % anual en una cuenta minorista), así que el retorno apalancado queda todavía más abajo.
  3. **La prueba final no lo justifica.** La probabilidad del cerebro para LAB-10 es 0,17 %. El primer uso de la prueba final exige p < 0,03 con una potencia de ≈ 0,3, y un fracaso casi seguro gastaría el único conjunto de datos intacto.
- **Matemática de fondo:** apalancar no mejora la relación retorno/riesgo, solo la escala. Si el Sharpe de la cartera (0,69) es menor que el de las acciones (0,86), apalancada a la misma volatilidad rinde menos.
