# Cuentas simuladas en 2010–2024 (`probable/cuenta.py`)

10 000 USD simulados. Pronósticos calibrados con datos hasta 2009, decisión al cierre y ejecución al cierre siguiente, costo 0,05 % y banda de rebalanceo de 10 puntos.

| Cuenta | Rendimiento anual | Volatilidad | Rend./vol. | Caída máxima | Costos | Exposición media |
|---|---|---|---|---|---|---|
| Mantener SPY | 13,7 % | 17,1 % | 0,80 | −33,7 % | 5 USD | 100 % |
| SPY con tamaño por riesgo | 7,0 % | 8,0 % | 0,88 | −12,7 % | 337 USD | 61 % |

Lectura:
- El tamaño por riesgo cumple lo que promete: **la caída máxima baja de −34 % a −13 %** y la volatilidad a la mitad, con un rendimiento por unidad de riesgo algo mayor (0,88 frente a 0,80).
- No gana más dinero: deja de lado parte de la subida porque está invertido al 61 % en promedio (coherente con L12). Es la cuenta para quien prioriza no perder más del 2 % en una semana mala.
- La banda de rebalanceo bajó los costos de 964 a 337 USD sin cambiar el resultado.
- En vivo (desde el 2026-12-09) ambas cuentas corren cada día en `herramientas/cuenta_simulada.py` con los pronósticos reales, y las sorpresas se registran para la revisión mensual.
