# LAB-13 · Fábrica de tendencias: 198 reglas en 65 mercados diarios (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-13`). Fecha: 2026-12-08.

## Pedido de Rivera

> "ve las tendencias y entrenalo respecto a ello muchisimas veces posibles"

La fábrica (`probable/fabrica.py`) prueba muchas reglas por lote. Un solo contraste conjunto controla los falsos positivos de todas a la vez: cada regla que se agrega sube la vara para todas, así que probar mucho no fabrica ganadores por azar.

## Catálogo (198 reglas, fijo)

- **Familias** (11 especificaciones):
  - momentum: signo del rendimiento de L días, con L = 10, 20, 60, 120 y 250;
  - cruce de medias: 10/50, 20/100 y 50/200;
  - ruptura: precio sobre el centro del canal de n días, con n = 20, 55 y 250.
- **Rebalanceo:** cada 1, 5 o 20 días hábiles.
- **Ponderación:**
  - por inverso de la volatilidad de 60 días;
  - o igual, con la suma de |pesos| = 1 en cada caso.
- **Universo:**
  - todos los 65 mercados;
  - solo acciones (49 industrias y 5 mercados);
  - solo macro (8 divisas, petróleo y 2 bonos).
- **Datos, costos y rf:** los mismos de LAB-11 (`lab11.panel_diario`), con costos por lado sobre la rotación y la exposición neta en exceso de rf.

## Periodos

- **Diseño:** días de 1995-01-01 a 2009-12-31.
- **Validación:** 2010-01-01 a 2024-12-31, solo para las reglas que pasen el diseño.
- **Prueba final:** sellada.

## Criterio

- **Contraste** (meta de Rivera: ganar más que el mercado): x_t = r_regla,t · σ_mercado/σ_regla − r_mercado,t, con σ dentro del periodo.
- **Prueba:** Reality Check max-t y SPA sobre **las 198 reglas a la vez**, con bloques de media 10 días, 2000 réplicas y semilla 20261208.
- **Pasa el diseño:** p ajustado < 0,05 y neto medio > 0.
- **Pasa la validación:** p bruto unilateral < 0,05/k (con k = reglas que pasaron) y neto medio > 0.
- **Descriptivo:** las 15 mejores por t, el resumen por familia, rebalanceo y universo, la correlación con el mercado y la caída máxima.

## Adenda C7

- **"más de 12 variantes: reducir antes de gastar presupuesto de hipótesis":**
  - Es deliberado. Rivera pidió probar "muchísimas veces", y la regla de C7 existe para no diluir la potencia sin darse cuenta.
  - Aquí la dilución es explícita: el p ajustado de las 198 reglas es el filtro. Cada regla débil hace más difícil que pase cualquiera, así que el costo de probar mucho lo paga el propio lote, no el resto del proyecto.
- **"potencia insuficiente: con estos datos el efecto esperado no se detectaría":**
  - Con 198 reglas, el máximo t por azar ronda 3. Una cartera de tendencia diversificada con Sharpe ≈ 0,7 frente a 0,33 del mercado, y sin correlación con él, da un t esperado ≈ 1,5.
  - Solo pasaría un efecto mucho mayor que el de la literatura. Se acepta como **búsqueda exploratoria amplia**: si nada pasa, la conclusión es "ninguna regla simple de tendencia diaria gana con claridad", no "la tendencia no existe".
- **Antecedente:** LAB-8 probó la tendencia mensual en 16 mercados y la descartó en la validación (2010–2024). Esta rejilla es diaria, cubre 65 mercados y usa otras reglas, pero comparte la idea. Si alguna regla pasa el diseño, su validación tendrá que superar el mismo periodo que ya tumbó a LAB-8.

```propuesta
{"id": "LAB-13", "mecanismo": "Tendencia: subreacción a la información y flujos de cobertura y de fondos que persiguen precios hacen que los rendimientos pasados de semanas a meses anticipen los siguientes", "referencia": "Moskowitz, Ooi y Pedersen 2012; Hurst, Ooi y Pedersen 2017", "informacion": "tendencia diaria de 65 mercados (rejilla de 198 reglas)", "frecuencia": "diaria", "variantes": 198, "n_esperado": 3780, "sigma": 0.01, "efecto_esperado": 0.0002}
```
