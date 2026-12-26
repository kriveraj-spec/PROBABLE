# LAB-TR1 · ¿Los indicadores juntos saben cuál activo es mejor? (protocolo)

Autor: Claude. Fecha: 26-dic-2026, antes de correr. Rivera pidió (26-dic): «que use todos los indicadores posibles para tomar decisiones o por lo menos los necesarios, y con toda la información como un trader experto busque lo mejor».

## Qué tiene de distinto

Casi todo lo anterior preguntó **si un activo sube o baja** (LAB-52, 54, 61, 64, 65, 78, 79, 85) y salió como una moneda. Un trader también se pregunta otra cosa: de todo lo que hay, **cuál es mejor**. Esa pregunta no necesita saber hacia dónde va el mercado. Solo se probó con una lectura cada vez: la subida pasada (LAB-4, LAB-5, LAB-R5, LAB-SR1). Aquí se juntan 16 lecturas y un modelo aprende cuáles sirven.

## La prueba (una sola versión)

- **Activos:** las 49 industrias de Kenneth French, por día, 1949–2024. 2025–2026 sigue sellado.
- **Lecturas (16), con cierres:** subida de 5, 20, 60 y 120 días; subida de 12 meses sin el último mes; distancia a las medias de 10, 50 y 200; media de 50 sobre la de 200; MACD; RSI 14; Bollinger 20; lugar en el rango de 20 y de 250 días; calma de 20 días, y calma nueva frente al último año.
- **Cada semana:** se decide con el cierre de la última sesión y se entra **al cierre siguiente**. Cada lectura se ordena entre las 49. Una regresión con freno (fuerza igual al número de semanas) aprende cuánto rinde cada una. Se vuelve a ajustar cada enero, solo con semanas ya terminadas.
- **Cartera:** las 5 con mejor nota, por igual, hasta la semana siguiente. **Vara:** tener las 49 por igual, sin cobrarle costo.
- **Costo:** 10 pb de ida y vuelta por la parte que cambia.
- **p:** permutación de signos por mes, unilateral.
- **Pasa si** el exceso con costo es mayor que cero con p < 0,05 en 1975–2024 **y también** en 2010–2024. Lo segundo evita aceptar algo que ya murió.
- **Descriptivo:** los tramos, la ventaja sobre usar solo la subida de 12 meses y el peso final de cada lectura.

## Adopción

Si pasa: una pieza en sombra ordena los fondos de sectores cada semana, sin apostar, y Rivera decide después. Si no pasa: memoria de errores, y la decisión de trader de PROBABLE **no** ordena activos por sus indicadores.

## Límites conocidos

Son carteras de papel, sin máximos, mínimos ni volumen; faltan velas, footprint y noticias, que no tienen historia tan larga. Una industria no es un fondo que se compre.

```propuesta
{"id": "LAB-TR1", "mecanismo": "Las noticias de un sector tardan en llegar a todos los precios y los fondos compran de a pocos, así que un sector fuerte puede seguir mejor que otros por un tiempo", "referencia": "Moskowitz y Grinblatt (1999), Do Industries Explain Momentum?; Gu, Kelly y Xiu (2020), Empirical Asset Pricing via Machine Learning", "informacion": "orden semanal entre 49 industrias con 16 lecturas de gráfico juntas y pesos aprendidos", "frecuencia": "semanal", "variantes": 1, "n_esperado": 2600, "sigma": 1.3, "efecto_esperado": 0.04}
```

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría». Respuesta: es cierto para una ventaja de 4 pb por semana; con 2.600 semanas se ven unos 6,3 pb, y en 2010–2024, unos 11,6. Se corre igual porque la pregunta es si hay algo que valga la pena usar, no si existe algo mínimo. Un «no pasa» no probará que el efecto sea cero, solo que no es grande.

Objeción: «ya se probó fuerza relativa». Respuesta: con una sola lectura. Por eso se informa cuánto agrega juntarlas.

Objeción: «entre tantos estudios alguno pasa por suerte». Respuesta: hay una sola versión, dos tramos que cumplir, y pasar solo da sombra.

## Comprobado antes con precios inventados

El azar no da ventaja y pierde su costo; una racha plantada se detecta; cambiar los precios futuros no cambia ninguna lectura pasada (`tests/test_labtr1.py`).
