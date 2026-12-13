# LAB-44b · Rango de 2 horas en días de la Fed que aprende reunión a reunión (protocolo)

Autor: Claude. Fecha: 2026-12-13. Pre-registro: este archivo y `herramientas/lab44b.py` se fusionan en `main` antes de la corrida en la nube (`laboratorio.yml`, opción `lab44b`).

## Por qué

LAB-44 H1 mostró que el rango de 2 horas en vivo cubre solo 49 % de las ventanas que cruzan el anuncio de las 14:00 (89 % en días normales). Un rango ×2,1 subió a 79 %, aún lejos del 85 % pedido. Ese factor se eligió con los mismos datos, así que no sirve como prueba. Aquí se prueba una regla sin elegir nada a mano: el rango de cada reunión usa solo lo que pasó en las reuniones **anteriores**.

## Diseño fijo

- **Datos y ventanas:** los mismos de LAB-44 (16 activos, SIP 15 min, 2016–2024, `lab44.ventanas`: escala en curso de LAB-38, z = r/s, evento = día FOMC y franja que cruza las 14:00). 2025+ sellado.
- **Regla (rango que aprende):** para la reunión k ≥ 17 (16 previas como mínimo), cuantiles 5 % y 95 % de z de todas las ventanas FOMC de las reuniones 1..k−1, todos los activos juntos; rango = cuantil × s de la ventana.
- **Referencia (rango normal):** cuantiles 5–95 % de z por activo en días sin FOMC, 2016–2021 (como el rango A de LAB-44).
- **Métrica:** puntaje de Winkler al 90 %; diferencia normal − aprende por ventana; bootstrap por reunión (10.000 réplicas, semilla de LAB-44), unilateral.
- **Pasa si:** p < 0,05, diferencia > 0 y cobertura del rango que aprende entre 85 % y 95 %.

## Adopción

- Si pasa: `calibraciones/fomc_rango_2h.json` guarda los cuantiles con todas las reuniones; el rango de 2 h en vivo los usa en ventanas que cruzan las 14:00 de un día FOMC **cuando termine la congelación del vivo**. Mientras tanto Situación ya avisa el día FOMC.
- Si no pasa: se mantiene el aviso y no se toca el rango.

## Adenda C7

Objeción: «es una segunda vuelta sobre datos ya vistos en LAB-44».

Respuesta: se acepta. Lo que se mira es una regla sin parámetros elegidos (cuantiles fijos 5–95 %, mínimo de 16 reuniones fijado antes) y evaluada siempre fuera de muestra en el tiempo. Un pase se trata como «probable», a confirmar con las reuniones de 2027 en vivo.
