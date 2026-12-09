# LAB-25 · Volatilidad realizada con barras de 15 minutos (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-25`). Fecha: 2026-12-09.

## Por qué

Hoy la escala propia de un activo (`vol_propia`) es una media exponencial del cuadrado del rendimiento diario de cierre a cierre: un solo dato por día, muy ruidoso. La varianza realizada, que suma los cuadrados de los rendimientos de 15 minutos del día más el salto de la noche, mide la misma varianza diaria con mucho menos ruido. Además necesitaría pocos días en vivo para estabilizarse, en vez de los 20 cierres que hoy retrasan a los activos nuevos.

## Diseño fijo

- **Datos:** barras SIP de 15 minutos y cierres diarios de 2016 a 2024 de 16 activos: SPY, QQQ, IWM, DIA, XLE, XLF, XLK, XLV, TLT, GLD, CPER, FCX, SCCO, NVDA, AAPL y MSFT. Solo la sesión regular. El bloque 2025+ sigue sellado.
- **A (actual):** σ = `vol_propia`, una media exponencial (λ = 0,94) de r² diario de cierre a cierre.
- **B (realizada):** σ de una media exponencial (λ = 0,94) de RV_d = Σ (rendimientos log de 15 minutos de la sesión)² + (log apertura/cierre previo)². La apertura es el cierre de la primera barra.
- **Horizonte principal:** 1 sesión (cierre a cierre). En A y en B, los cuantiles 5 % y 95 % de z = r/s se calibran por activo hasta 2021. Prueba: 2022–2024.
- **Métrica principal:** puntaje de intervalo (Winkler, α = 0,10) del rango 5–95 %, promediado en todas las ventanas de prueba de los 16 activos.
- **H1:** el puntaje de B es menor que el de A. Bootstrap por conglomerados (activo × trimestre; 4000 réplicas, semilla 20261209), unilateral, p < 0,05.
- **Condición de adopción:** si H1 pasa y la cobertura de B queda entre 87 % y 93 %, la ficha y el diario a 2 horas usan la volatilidad realizada para los activos con volatilidad propia. El VIX se queda donde ya está.
- **Descriptivo:** cobertura de A y B por activo; puntaje a 2 horas usando la escala diaria por el perfil intradía, como en `probable/intradia.py`.

## Adenda C7

```propuesta
{"id": "LAB-25", "mecanismo": "La varianza diaria medida con 26 rendimientos intradía más el salto nocturno tiene mucho menos error de medición que un solo rendimiento diario al cuadrado; con una escala más precisa, el mismo rango cubre igual con menos ancho", "referencia": "Andersen, Bollerslev, Diebold y Labys 2003 (volatilidad realizada); Corsi 2009 (HAR-RV)", "informacion": "barras de 15 minutos y cierres diarios de 16 activos (Alpaca SIP)", "frecuencia": "diaria", "variantes": 1, "n_esperado": 12000, "sigma": 0.015, "efecto_esperado": 0.0005}
```
