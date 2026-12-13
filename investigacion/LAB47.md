# LAB-47 · Noticias leídas por Claude como rasgos (protocolo)

Autor: Claude. Fecha: 2026-12-13. Aprobado por Rivera en el chat del proyecto (13-dic). Pre-registro: este archivo y `herramientas/noticias.py` se fusionan antes de la primera lectura.

## Diseño fijo

- **Titulares:** la corrida intradía de la nube (`paper.yml`) guarda en `salidas/titulares.jsonl` (rama `estado-paper`) las noticias de Alpaca para los 16 activos y los comunicados de la Fed, con hora de publicación y hora en que se vieron. Gratis: usa las claves paper ya guardadas.
- **Lectura:** una sesión programada de Claude lee los titulares pendientes y registra rasgos `{id, activo (o «mercado» = 4 índices), signo, intensidad 1–3, tipo}` en `salidas/rasgos_noticias.jsonl` de la rama `apuestas-direccion`, con `leido_en`. Claude no mira precios para leer.
- **Regla congelada `noticias-v1`:** en cada decisión de la liga (cierre de las velas de 10:00 a 14:00 NY), puntaje = Σ signo × intensidad de los rasgos del activo publicados en las 18 h previas y **leídos antes del cierre de la vela**. Apuesta el signo si |puntaje| ≥ 2; si no, pasa.
- **Calificación:** la de la liga (LAB-42): acierto, neto de costos y sobre la deriva, bootstrap por sesiones.

## Por qué solo en vivo

Claude conoce la historia hasta su fecha de corte: cualquier prueba con años pasados estaría contaminada. La única evidencia válida es la que se registra antes de que pase.

## Adenda C7

Objeción: «los titulares llegan tarde y el precio ya se movió». Respuesta: es probable; por eso la regla solo usa lo leído antes de decidir y la liga la compara con la deriva. Si no gana tras 40 sesiones, se descarta o se pasa al rango (¿las noticias anuncian movimientos grandes?).
