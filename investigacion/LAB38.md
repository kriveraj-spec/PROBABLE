# LAB-38 · El rango de 2 horas aprende de la volatilidad de la sesión en curso (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-38`). Fecha: 2026-12-11.

## Por qué

El rango de 2 horas fija su escala al cierre del día anterior (σ del día previo × perfil horario) y no mira cómo se está moviendo el día. La volatilidad intradía es muy persistente: un día que empieza agitado suele seguir agitado (Andersen y Bollerslev 1997; la persistencia es la base de HAR-RV, Corsi 2009). Si la escala incorpora lo que ya se movió la sesión, el rango debería ser más angosto en días tranquilos y más ancho en días agitados, con menos fallos.

## Diseño fijo

- **Activos:** los 16 parquets SIP de 15 minutos. CPER queda fuera si `reparar_barras` lo rechaza, que ya lo rechazó por huecos (Respuesta_Claude_04).
- **Calibración:** 2016–2021. Perfil horario y cuantiles 5/95 % de z, cada escala con los suyos.
- **Prueba:** 2022–2024. El bloque 2025+ sigue sellado.
- **A (vigente, sin memoria):** escala s = σ_prev · √(parte/252).
  - σ_prev es la volatilidad realizada de LAB-25 al cierre anterior, como en `evaluar_memoria_2h`.
- **B:** la varianza diaria pasa a ser (1 − λ) · σ_prev² + λ · σ_hoy².
  - σ_hoy² = 252 · RV_sesión / P(f), donde RV_sesión es la suma de rendimientos² de 15 minutos de la sesión hasta la vela cerrada f y P(f) es la fracción del perfil hasta f.
  - λ = P(f), fijado de antemano: al abrir no cambia nada y pesa más a medida que avanza el día.
- **Métrica:** puntaje de Winkler (α 0,10) por ventana.
- **H1:** B tiene menor puntaje medio que A. Se mide con bootstrap por conglomerados activo × trimestre (`lab24.prueba`), con p < 0,05.
- **Adopción:** si H1 pasa y la cobertura de B queda entre 87 y 93 %, `intradia_vivo` usa la escala B (la memoria y la mezcla del PR 106 siguen encima).
- **Descriptivo:**
  - mejora por activo;
  - cobertura por año;
  - mejora por tramo del día (mañana o tarde).

## Adenda C7

Si el revisor objeta, la respuesta se agrega aquí antes de etiquetar.

```propuesta
{"id": "LAB-38", "mecanismo": "La volatilidad intradía es persistente dentro del día: lo que ya se movió la sesión anticipa cuánto se moverá en las dos horas siguientes mejor que la volatilidad del día anterior sola, así que mezclarla en la escala estrecha el rango en días tranquilos y lo ensancha en días agitados", "referencia": "Andersen y Bollerslev 1997 (Intraday periodicity and volatility persistence, J. Empirical Finance); Corsi 2009 (HAR-RV, J. Financial Econometrics)", "informacion": "barras SIP de 15 minutos de la sesión en curso de 16 activos", "frecuencia": "intradía (horizonte de 2 horas)", "variantes": 1, "n_esperado": 200000, "sigma": 0.03, "efecto_esperado": 0.0005}
```
