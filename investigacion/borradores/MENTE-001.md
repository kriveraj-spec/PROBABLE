# MENTE-001 · Buscar más eventos con flujo obligado y fecha conocida (borrador de PROBABLE)

Redactado por la mente de PROBABLE el 2026-12-20 18:04 Lima. **Borrador sin etiqueta: todavía no es un pre-registro.**

## Por qué lo propongo

Las 3 señales que pasaron comparten causa: alguien tiene que comprar o vender en una fecha que se conoce antes (Fed, Tesoro, fondos que rebalancean). Es la única familia con tasa de éxito clara (eventos, direccion). Candidatos que mi memoria no tiene como probados: reinversión de cupones e intereses del Tesoro a mitad y fin de mes; aportes quincenales de planes de jubilación 401k; reinversión de dividendos trimestrales del SPY tras la fecha ex-dividendo; ventana de silencio de recompras de acciones antes de resultados; repatriación por cierre del año fiscal japonés en marzo; ventas por pérdidas fiscales en diciembre y rebote de enero. Descarté 2 porque ya fallaron: vencimiento trimestral de opciones y futuros (LAB-76); fin de trimestre de fondos de pensiones y rebalanceo trimestral (LAB-76).

Evidencia en mi memoria: LAB-24, LAB-27, LAB-44, LAB-45, LAB-46, LAB-50, LAB-51, LAB-62, LAB-71, LAB-72, LAB-73, LAB-74, LAB-75, LAB-76.

## Diseño que propongo (fijo antes de mirar)

- Mecanismo: quién está obligado a comprar o vender, y en qué fecha conocida de antemano.
- Datos: barras SIP diarias y de 15 min 2016–2024; calendario oficial de cada evento con la fecha en que se publicó.
- Diseño 2016–2021; verificación 2022–2024 una sola vez, en orden de reloj; 2025–2026 sigue sellado.
- Costo real de ida y vuelta de cada pata; placebo con fechas desplazadas; corrección de Holm por el número de eventos.
- Pasa si: neto > 0 en los dos tramos, p de Holm < 0,05 en verificación y mejor que su placebo.
- Si pasa: entra a vigilancia en vivo sin órdenes; las órdenes paper las decide la regla de adopción, no yo.

## Lo que falta antes de correr

1. Elegir los eventos concretos y escribir el protocolo completo con la adenda C7.
2. `herramientas.etiquetar` (pre-registro) y alta en el registro.
3. Correr, registrar y anotar el resultado en errores.json y lecciones (también si pasa).
