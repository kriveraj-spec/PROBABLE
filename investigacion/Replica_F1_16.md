# Réplica de F1 en 16 activos y verificación de la memoria

12 de diciembre de 2026 · Base local del PR #115 en `6d7e35a`. Repetición retrospectiva de [F1](Fiabilidad_2h.md), [F2](Recuperacion_F2.md) y [F3](Recuperacion_F3.md). Sin hipótesis de rentabilidad nueva. El registro del cerebro y las fases permanecen intactos. No se abre 2022 en adelante.

## Réplica literal ya realizada

Dos procesos por experimento en Windows con Python 3.12.16. El [paquete multiactivo](../coordinacion/F2_16.json) incluye el control de los 16 archivos originales y las ocho series admisibles. Ninguna imputación. F1 conserva un voto por sesión y dos contrastes Holm por activo, con Bonferroni por los 16 previstos. El único activo con los dos resultados ajustados por debajo de 0,05 fue GLD. Este resultado de diseño ya es conocido. No seleccionarlo para ajustar otra variante. Los [resultados históricos de F1](../coordinacion/F1.json) coinciden numéricamente. La extracción de `fallos_diarios` en `e5e8041` cambió la huella del programa. En F2 coinciden los escenarios y SPY. En F3 coincide el paquete entero. Se mantienen los dos descartes.

## Alcance de la comprobación técnica posterior

- Repetir en las mismas sesiones el cálculo del riesgo de salir del intervalo de LAB-38 sin mezcla. Separar el pronóstico de apertura de la incorporación del resultado cerrado. Calendario NYSE de 2018 a 2021, 18 ventanas ordinarias o 6 en sesiones cortas. Conservar el historial por modelo y activo en SQLite, sin mezclar la liga de dirección, el agente mensual ni la cuenta paper.
- Contrastar cada predicción con F1 original. Exigir diferencias de probabilidad menores de 1e−14 y justificar por conteos enteros cualquier cambio de cautela en el 15 % exacto. No optimizar umbrales. Medir el efecto de los empates en los tres generadores con idénticas semillas y criterios. Los fallos sintéticos de redondeo ya se observaron antes de esta comprobación.
- Registrar como autocrítica el Brier frente a ambos controles, por año y global, y el recuento de cambios de cautela. No usar los resultados posteriores para decidir antes. Verificar que reiniciar y repetir preserva el historial y que un hueco, una corrección contradictoria o una etiqueta prematura impiden aprender.
- Publicar solo agregados, huellas, fallos y limitaciones. Toda nueva propuesta predictiva o fase requiere su propio protocolo. No ejecutar la rutina, conectar cuentas ni emitir órdenes.
