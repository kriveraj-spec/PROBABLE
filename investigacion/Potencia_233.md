# ¿Qué ventaja detecta el experimentador de PROBABLE?

Auditoría sintética de los PR 233 y 237 sobre el motor de `847146b`. Fecha de referencia 22 dic 2026.
Sólo se sustituye el calendario externo por fechas ficticias. Se llama a
`probable.experimentador.probar` con sus propios filtros, placebo, redondeo y LORD++.

**El primer punto de la rejilla que supera el 80 % de potencia es +75 pb brutos por evento.**
Con +70 pb, se detecta el 77 %. Con +75 pb, el 85 %. Los intervalos de Monte Carlo
aconsejan hablar de un cruce aproximado. No hay una ventaja mínima universal.

## Condiciones

Una regla larga de una sesión por mes en un activo ficticio. Rendimientos diarios independientes
normales de media cero y desviación de 100 pb. Se suma un efecto fijo al retorno del último
día de lunes a viernes de cada mes. El coste supuesto de ida y vuelta es de 4 pb por evento.
El diseño contiene 72 eventos entre 2016 y 2021 y la verificación 36 entre 2022 y 2024.
El motor arranca con estado vacío para cada ensayo. Se mide el primer turno de LORD++,
con nivel 0,0005819103 y 40.000 sorteos en verificación. No se simula la elección
de una ganadora entre 200 ideas.

## Controles con el mismo ruido

Semilla 233. La señal espuria desaparece al terminar el diseño. Ambas señales plantadas
tienen la misma historia hasta el 31 de diciembre de 2021.

| Efecto bruto en diseño / juicio (pb) | Media neta diseño | Media neta juicio | Acierto neto juicio | Resultado |
|---|---:|---:|---:|---|
| Ruido 0 / 0 | −14,63 | — | — | Descartada en diseño |
| Espuria 150 / 0 | +135,37 | −3,49 | 44,44 % | Falla en juicio, p 0,4726 |
| Persistente 150 / 150 | +135,37 | +146,51 | 94,44 % | Pasa en el turno 1 |

## Potencia observada

500 mundos por escalón, reutilizando las mismas semillas de ruido 233 a 732 entre escalones.
La semilla que se entrega a `probar` es la de ruido más 1.000.000. El denominador incluye
los descartes de diseño. Intervalos marginales de Wilson del 95 % para las proporciones.

| Efecto bruto (pb) | Llegan a juicio | Pasan | Potencia | IC 95 % |
|---:|---:|---:|---:|---:|
| 0 | 2 | 0 | 0,0 % | 0,0–0,8 % |
| 25 | 183 | 2 | 0,4 % | 0,1–1,4 % |
| 50 | 483 | 161 | 32,2 % | 28,3–36,4 % |
| 60 | 497 | 275 | 55,0 % | 50,6–59,3 % |
| 65 | 499 | 340 | 68,0 % | 63,8–71,9 % |
| 70 | 500 | 385 | 77,0 % | 73,1–80,5 % |
| 75 | 500 | 425 | 85,0 % | 81,6–87,9 % |
| 80 | 500 | 455 | 91,0 % | 88,2–93,2 % |
| 100 | 500 | 496 | 99,2 % | 98,0–99,7 % |

En el mundo de +75 pb, la ventaja neta esperada es +71 pb. La probabilidad teórica de subida
es 77,34 % y la de ganar tras costes es 76,11 %. La referencia de días cualesquiera incluye
los 36 eventos entre 782 retornos del juicio y gana 49,68 % de las veces. El 85 % mide
la probabilidad de **detectar** la señal con el protocolo completo. Es distinto del
porcentaje de operaciones ganadoras. Cero éxitos con ruido en 500 ensayos no valida
el control de falsos descubrimientos entre estrategias correlacionadas.

## Defecto reproducido en el turno 42

Sin rechazos previos, el nivel de la prueba 42 cae a 0,00002485033, por debajo del mínimo
p posible con 40.000 sorteos y corrección de una unidad, 1/40.001 = 0,00002499938.
La misma señal persistente recibe p = 0,0000 y «PASA» porque `medir` redondea a cuatro
decimales antes de comparar. Hasta una señal verdadera puede recibir un veredicto que
el procedimiento numérico no permite. Comparar el valor íntegro y reservar el redondeo
para el informe. Cuando no alcance la resolución, registrar el límite y fijar antes de
cada prueba un número suficiente de sorteos o un contraste exacto.

## Reproducción

Desde la raíz con las dependencias del proyecto, sin red ni archivos de cotizaciones.

```powershell
python -m herramientas.potencia_233
python -m pytest -q tests/test_potencia_233.py
```
