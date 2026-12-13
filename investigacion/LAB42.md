# LAB-42 · Liga de dirección en vivo (protocolo prospectivo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-42`). Fecha: 2026-12-11.

## Por qué

Con los datos de 2016–2024 ninguna señal de dirección superó a «siempre sube»: reglas, redes, abstención, noche frente a día, rupturas (LAB-1 a LAB-41). Volver a probar con esos años solo fabrica falsos positivos. Lo que falta es evidencia **nueva**, generada después de fijar cada señal.

También hay competidores que no se pueden probar con el pasado:
- una IA que lee gráficos, porque conoce lo que ocurrió después;
- ideas que salen de mirar los mismos datos, como las pistas post-hoc de LAB-40 y LAB-41.

Para todos ellos la única prueba honesta es en vivo (como LAB-28).

## Diseño fijo

- **Decisiones:**
  - al cierre de las velas de 10:00, 11:00, 12:00, 13:00 y 14:00 de Nueva York;
  - para cada acción o ETF del diario intradía (`salidas/intradia.jsonl`);
  - cripto queda fuera en esta versión.
- **Resultado:** el rendimiento a 2 horas que el diario ya califica: cierre de la vela 8 posiciones después.
- **Competidores fijos:**
  - **Siempre sube:** la deriva, que es la referencia.
  - **Moneda:** control. El signo sale de un hash de (activo, vela), sin mirar precios.
  - **Ruptura sigue:** pista post-hoc de LAB-40. Si la ventana de 2 horas que termina en esa vela se salió de su banda (p05–p95), apuesta a que sigue; si no, pasa.
- **Competidores externos (por ejemplo, Claude):**
  - Apuestan en `salidas/apuestas_direccion.jsonl`, rama `apuestas-direccion`, con autor, activo, vela, dirección y hora.
  - Una apuesta solo vale si se hizo a más tardar 30 minutos después del cierre de su vela. Si no, cuenta como tardía y no se califica.
  - Una sesión automática que solo lee datos ya publicados no puede ver el resultado. La auditoría manual compara la hora declarada con la hora del push en GitHub.
- **Métricas por competidor:**
  - apuestas y sesiones;
  - porcentaje en que dice «sube» y acierto;
  - rendimiento firmado bruto y neto (costo de ida y vuelta del diario);
  - ventaja sobre «siempre sube» en las mismas ventanas.
- **Regla de candidato** (fija, no se cambia al ver datos):
  - al menos 40 sesiones y 200 apuestas;
  - media diaria neta mayor que 0 y media diaria sobre la deriva mayor que 0;
  - ambas con p < 0,05 unilateral en un bootstrap por bloques circulares de 20 sesiones, 4000 réplicas, semilla 42. Las dos deben pasar.
- **Qué pasa con un candidato:**
  - No opera solo.
  - Se revisa con Rivera y, si se aprueba, pasa a un libro paper con su control al azar.
  - Dinero real nunca sin la aprobación de Rivera.
- **Cuándo se agregan competidores:** se pueden sumar después, cada uno con su fecha de entrada. Solo se califican sus apuestas posteriores a esa fecha. Nunca se quita a un competidor por ir perdiendo.

## Adenda C7

Objeción: «potencia insuficiente: con estos datos el efecto esperado no se detectaría».

Respuesta: es cierto para el mínimo de 200 apuestas, que es un piso y no un tamaño final. La liga es prospectiva y sigue acumulando: no hay una fecha de corte que obligue a decidir con poca potencia. Mientras no se cumpla la regla, la lectura es «sin evidencia todavía». No se baja el umbral ni se elige el mejor momento para mirar: la regla se evalúa siempre con todo lo acumulado.

```propuesta
{"id": "LAB-42", "mecanismo": "Evaluación prospectiva: una señal de dirección solo demuestra algo si apuesta antes de que pase; la liga compara cada competidor con la deriva y con una moneda en las mismas ventanas de 2 horas", "referencia": "Harvey, Liu y Zhu 2016 (... and the cross-section of expected returns, RFS: el umbral de evidencia sube con cada prueba); McLean y Pontiff 2016 (Does academic research destroy stock return predictability?, J. Finance); LAB-28 de PROBABLE (vigilancia prospectiva)", "informacion": "diario intradía en vivo (velas de 15 minutos de Alpaca desde 2026-12-09) y apuestas externas con hora", "frecuencia": "intradía (2 horas), 5 decisiones por sesión", "variantes": 1, "n_esperado": 200, "sigma": 0.006, "efecto_esperado": 0.0008}
```
