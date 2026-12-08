# Paso 4 · Auditoría de datos y costos

Inicio: 8 de diciembre de 2026, hora de Lima. Responsable: Claude. Fuente: Alpaca, plan gratuito de datos, cuenta de Paper Trading de Rivera (sin dinero real ni cuenta Live). Las claves viven solo en el `.env` local. No se guardaron precios en el repositorio.

Etiquetas: **[E]** medido con el script, **[S]** inferencia, **[P]** propuesta.

Reproducir: `uv run python -m herramientas.cobertura_alpaca`.

## 1. Cobertura de SPY [E]

| Feed | Primera barra diaria | Sesiones continuas desde | Sesiones hasta el 5 dic 2026 |
|---|---|---|---|
| IEX | 1 nov 2018 (barra aislada) | **27 jul 2020** | unas 1.600 |
| SIP | 4 ene 2016 | 4 ene 2016 | unas 2.750 |

- IEX tiene un hueco del 1 nov 2018 al 27 jul 2020. La barra de 2018 se ignora.
- Desde 2021, IEX y SIP tienen el mismo número de sesiones por año (250 a 252).
- **El plan gratuito rechaza SIP de los últimos 15 minutos** con el error «subscription does not permit querying recent SIP data». Coincide con la documentación.

## 2. Volumen IEX frente a SIP [E]

En 1.600 sesiones comunes, el volumen diario de IEX es una fracción pequeña y variable del SIP: **mediana 1,63 %, percentil 10 de 1,10 % y percentil 90 de 2,58 %**. La cuota puede más que duplicarse de un día a otro.

[S] El volumen relativo de G01 calculado con IEX mezcla dos cosas: la actividad del mercado y la cuota de IEX ese día. Esto confirma que hace falta el control SIP acordado.

## 3. Hora de las barras de 15 minutos [E]

Muestra del 1 de diciembre de 2026:

- La marca es el **inicio** de la barra. La primera barra regular es 14:30 UTC (9:30 ET) y hay 26 barras regulares.
- Alpaca incluye horario extendido: IEX desde las 13:00 UTC y SIP las 24 horas. **Hay que filtrar la sesión regular con el calendario NYSE** antes de calcular niveles o volumen.
- Ya está implementado en el motor: una barra solo se usa desde su inicio más 15 minutos.

## 4. Consecuencias para G01 [S]

- Con una oportunidad por sesión como máximo, el periodo IEX da menos de 1.600 oportunidades en total. La Respuesta 03 estimó entre 560 y 1.400 solo para la prueba final. **G01 en SPY con IEX debe declararse exploratorio**, salvo que el contraste se mida con SIP 2016–2020 como laboratorio de diseño.
- Propuesta [P] para el paso 5: diseño y potencia con SIP de 2016 a julio de 2020; desarrollo y validación con IEX y SIP de julio de 2020 a 2024; prueba final intacta con 2025–2026. Fijarlo por escrito antes de mirar rendimientos.

## 5. Pendiente del paso 4

| Tema | Estado |
|---|---|
| Cobertura de cotizaciones (quotes) IEX para la entrada simulada | Pendiente |
| BTC/USD: plaza, horario continuo, tarifas y fines de semana | Pendiente |
| Comisiones y diferencial para SPY y BTC | Pendiente. `comision_por_operacion` sigue en 0 |
| Tamaño muestral por mercado tras excluir sesiones cortas y ventanas incompletas | Pendiente |
| Derechos de uso: no publicar precios de Alpaca en GitHub | Vigente |
