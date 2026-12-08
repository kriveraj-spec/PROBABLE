# LAB-11 · Lector de mercado propio: modelos que leen el gráfico y deciden sube o baja (protocolo)

Autor: Claude. Fijado con la etiqueta git `LAB-11` antes de entrenar ningún modelo sobre los periodos de prueba. Fecha: 2026-12-08.

## Pedido de Rivera

Rivera pidió que PROBABLE tenga **su propio modelo**, distinto de un modelo de lenguaje: uno que "lea el mercado y los gráficos" para decidir si un activo sube o baja, entrenado "todo lo posible" y cuya vara sea **ganar más que el mercado**. Rivera autorizó usar su GPU (RTX 4050) dentro del entorno uv del proyecto.

## Datos (65 mercados diarios, cortados en 2024-12-31)

| Clase | Series | Desde | Costo por lado |
|---|---|---|---|
| Industrias de EE. UU. | 49 carteras de French | 1926 (algunas desde 1963) | 1,76 pb (como LAB-5) |
| Mercados de acciones | EE. UU. y 4 regiones (French) | 1926 / 1990 | 0,77 pb EE. UU., 1,76 pb el resto |
| Divisas | 8 G10 frente al dólar (FRED) | 1971 | 3 pb |
| Materias primas | Petróleo WTI (FRED) | 1986 | 3 pb |
| Bonos | UST 10 y 2 años, rendimiento total reconstruido (FRED) | 1962 | 3 pb |

- Son 1,4 millones de ejemplos (activo × día).
- Cada activo usa su propio calendario. Un ejemplo es la ventana de los últimos 60 rendimientos diarios, que es "el gráfico".
- Las industrias pequeñas de los años 30 tienen días de ±30–50 %. No se eliminan: cada ventana se normaliza por su propia volatilidad y se recorta en ±10 desviaciones.

## Modelos (4 variantes × 2 horizontes = 8 variantes)

| Modelo | Qué lee | Detalle fijo |
|---|---|---|
| GBM | 12 rasgos técnicos: tendencia a 1, 5, 20 y 60 días; volatilidad; aceleración de la volatilidad; posición en el rango de 60 días; clase de activo | Profundidad 3, 300 árboles, tasa 0,05, mínimo 200 por hoja |
| CNN | La secuencia de 60 días normalizada, como un gráfico | 3 capas convolucionales y una capa densa que conserva la posición; 2 épocas; AdamW 1e-3; semilla 20261208 |
| LSTM | La misma secuencia, leída en orden | 32 unidades; 2 épocas; misma semilla |
| ENSAMBLE | Promedio de las tres probabilidades | — |

- **Horizontes:** 1 día (se decide a diario) y 5 días (se decide cada 5 días y se mantiene).
- **Etiqueta:** 1 si el rendimiento acumulado de los próximos h días es mayor que 0.

## Entrenamiento (walk-forward con purga y embargo)

- Se usan bloques de prueba de 3 años. Cada bloque se entrena desde cero con todos los ejemplos cuya etiqueta terminó al menos 10 días hábiles antes del inicio del bloque (purga más embargo, López de Prado 2018).
- **Diseño:** bloques 1995–97, 1998–2000, 2001–03, 2004–06 y 2007–09.
- **Validación:** bloques 2010–12, 2013–15, 2016–18, 2019–21 y 2022–24. Se entrena **solo si alguna variante pasa el diseño**.
- **Prueba final:** desde 2025, sellada.

## Operación simulada

- Cada día de decisión se opera solo el **20 % de los activos con mayor confianza** |p − 0,5|, en la dirección del modelo: compra si p > 0,5 y venta corta si p < 0,5.
- El peso es inverso a la volatilidad de la ventana, con la suma de |pesos| = 1.
- Los pesos decididos al cierre de t rigen de t+1 a t+h.
- Rendimiento neto en exceso de la tasa libre de riesgo: la exposición neta paga rf, y los costos por lado de la tabla se cobran sobre el cambio de pesos.

## Criterios

- **Vara (meta de Rivera):** ganar más que el mercado de EE. UU. a igual riesgo.
  - x_t = r_variante,t · (σ_mercado / σ_variante) − r_mercado,t, con rendimientos diarios en exceso y σ dentro del periodo.
  - Reality Check max-t y SPA sobre las 8 variantes: remuestreo por día, bloques de media 10 días, 2000 réplicas, semilla 20261208.
- **Pasa el diseño:** p ajustado < 0,05 **y** rendimiento neto medio > 0.
- **Pasa la validación** (solo las que pasaron, sin cambios): p bruto unilateral < 0,05/k **y** rendimiento neto medio > 0.
- **Descriptivo:**
  - acierto de dirección y AUC de cada modelo;
  - acierto en el 20 % operado;
  - rotación y peso de los costos;
  - una variante **AZAR** (probabilidad al azar con el mismo procedimiento) para mostrar cuánto se come el costo.

## Potencia (aviso del revisor C7, declarado antes de entrenar)

- El revisor marca **"potencia insuficiente"**: con σ ≈ 1 % diario, unos 3 780 días y un efecto esperado de 3 pb diarios (≈ 7,5 % anual), el t esperado es ≈ 1,8, que no alcanza con 8 variantes.
- La literatura con imágenes de gráficos (Jiang, Kelly y Xiu 2023) encuentra efectos grandes **en acciones individuales**, sobre todo pequeñas. Aquí se usan índices y carteras, donde se espera mucho menos.
- **Decisión:** el estudio es **exploratorio de baja potencia**. Un fracaso no prueba que la lectura de gráficos sea imposible, solo que no se detecta con estos datos. Un éxito sería evidencia fuerte.

## Limitaciones conocidas

1. Las industrias de French no se pueden comprar tal cual; los ETF sectoriales se parecen, pero cuestan más.
2. La venta corta de industrias y divisas tiene un costo de préstamo que no se modela.
3. Las industrias de los años 30 tienen pocas empresas y mucho ruido.
4. Los bonos se reconstruyen con la tasa del día, no con precios de mercado.
5. Las redes se entrenan solo 2 épocas por bloque. Es un límite de cómputo fijado de antemano para no ajustar hiperparámetros mirando resultados.
