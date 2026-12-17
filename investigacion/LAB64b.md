# LAB-64b · gimnasio a ciegas que solo premia la dirección (protocolo)

Autor: Claude. Fecha: 2026-12-17. Sigue a LAB-64 (pedido de Rivera: «corre todo miles de veces como si no supiera la respuesta y que aprenda con cada corrida»). Pre-registro: este archivo, `probable/gimnasio.py` (`objetivo="sobre_deriva"`, arreglo de `signos`) y `herramientas/lab64b.py` se fusionan antes de la primera corrida (`laboratorio.yml`, opción `lab64b`).

## Qué falló en LAB-64 y qué cambia

1. **Premiaba la deriva.** La nota de cada vida era pb netos por oportunidad. En 2016–2021 comprar siempre a 5 días ya da ~+40 pb, así que el gimnasio aprendió a «comprar siempre» (la elegida entra el 100 % y dice sube siempre: +27 pb netos en 2022–2024, pero 0,00 pb sobre «siempre sube»). La prueba pre-registrada lo atajó (H1 no pasa). **Ahora** la nota es lo que gana por encima de «siempre sube» en el mismo plazo, por oportunidad (esperar = 0, comprar siempre = 0). Solo puntúa acertar la dirección.
2. **Rasgos fijos parecían robustos.** `noticias` vale 0 en toda la historia (solo el vivo la llena) y salía «100 % estable». **Ahora** un rasgo que no varía en un mundo cuenta como medio arriba y medio abajo, así nunca es robusto.

Todo lo demás es igual a LAB-64: mundos de 25 bloques de 20 sesiones de 2016–2021 con 8 activos al azar; decide antes del resultado y aprende con el retraso real; Thompson sobre 216 formas de aprender (qué mira, olvido, previa, umbral); rasgos robustos fijados a las 300 vidas; hasta 5.000 vidas o 25 minutos por corrida; estado propio en `calibraciones/lab64b_gimnasio.json`, que cada corrida continúa. 2022–2024 solo se verifica; 2025+ sellado.

## Prueba (2022–2024, orden de reloj, 16 activos)

- **H1:** cuando entra, neto tras costos > 0 **y** supera a «siempre sube» en el mismo plazo. Bootstrap por días, semilla 64, unilateral, el mayor p < 0,05, ≥ 40 días con apuestas.
- **H2:** la elegida rinde más por oportunidad y sesión que la forma por defecto (todo, 0,99995, 2.000, umbral 0), p < 0,05.
- **H3:** la elegida gana a esperar siempre (pb netos por oportunidad > 0, p < 0,05).
- **Descriptivo:** curva de aprendizaje (nota del gimnasio frente a la verificación, neta y sobre la deriva), formas de aprender, qué mirar y rasgos robustos.

Solo la primera corrida da el veredicto pre-registrado; las siguientes son descriptivas.

## Adopción

Igual que LAB-64: si H1 y H3 pasan, `cerebro-gimnasio` entra en vivo como competidor; si no, a la memoria de errores y a las lecciones, y el gimnasio sigue corriendo.

## Adenda C7

Objeción: «Es la sexta prueba sobre 2022–2024 y se corrigió después de ver LAB-64». Respuesta: sí. El cambio no usa lo que pasó en 2022–2024 para elegir nada: corrige una nota que premiaba algo que ya se sabía que no es ventaja (la deriva, L36/L45) y un error de datos. Cualquier pase lleva solo a evidencia prospectiva.

Objeción: «Sin la deriva en la nota, el cerebro aprenderá a no entrar nunca». Respuesta: puede pasar, y sería la respuesta honesta (como v2 y v3). Entonces la nota de todas las formas de aprender será ≈ 0 y se verá en la curva.
