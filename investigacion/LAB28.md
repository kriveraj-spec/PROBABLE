# LAB-28 · Deriva tras reportes, evaluada solo con reportes futuros (protocolo)

Autor: Claude. Pre-registrado con `herramientas/etiquetar.py` (etiqueta `LAB-28`). Fecha: 2026-12-09.

## Por qué

LAB-27 no pasó (p 0,10). Aun así, la dirección fue la esperada y el lado vendido mostró −0,94 % en 4 semanas. Elegir ese lado mirando 2022–2024 sería sobreajuste. La única forma honesta de seguirlo es con datos que **aún no existen**: los reportes publicados desde el 2026-12-09, fecha de inicio de la vigilancia en vivo. Aquí la regla es exactamente la de LAB-27, sin cambios, y se deja correr hacia adelante.

## Diseño fijo

- **Universo, reacción, umbral (3 %), horizonte (20 sesiones), cobertura con SPY y costo (4 pb):** idénticos a LAB-27 (`herramientas/lab27.py`).
- **Eventos:** solo los 8-K con ítem 2.02 cuya primera sesión de reacción sea posterior al 2026-12-09. Precios de Alpaca en vivo. No se usa ningún dato del bloque 2025-01-02 a 2026-12-08.
- **Métrica y H1:** las de LAB-27: CAR neto firmado medio mayor que 0. Bootstrap por trimestres; p < 0,05.
- **Cuándo se evalúa:** una sola vez, al completar 300 eventos con señal (más de un año), o al 2028-12-31, lo que llegue primero. No se mira el resultado antes para decidir nada.
- **Adopción:** si H1 pasa, la ficha muestra la alerta «abrir / evitar» tras reportes fuertes y una cuenta simulada la sigue. Mientras tanto, la ficha solo la marca como «en observación, no validada».
- **Descriptivo:** el lado comprado y el vendido por separado.

## Adenda C7

```propuesta
{"id": "LAB-28", "mecanismo": "Los inversores tardan en incorporar por completo la información de un reporte; tras una reacción fuerte el precio sigue en la misma dirección durante semanas (deriva posterior al anuncio). Se evalúa la regla de LAB-27 sin cambios, solo con reportes futuros", "referencia": "Bernard y Thomas 1989; Brandt, Kishore, Santa-Clara y Venkatachalam 2008; LAB-27", "informacion": "fechas de reporte 8-K ítem 2.02 (EDGAR) y reacción del precio en vivo de 59 empresas grandes frente a SPY", "frecuencia": "eventos (trimestral por empresa)", "variantes": 1, "n_esperado": 300, "sigma": 0.06, "efecto_esperado": 0.01}
```
