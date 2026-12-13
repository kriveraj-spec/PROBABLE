# Qué aprendió el agente en seis mercados artificiales

13 de diciembre de 2026 · [Protocolo](LAB42_Codex_v1.md) · [Regla congelada](https://github.com/kriveraj-spec/PROBABLE/tree/LAB-42-CODEX-v1) · [Resultados completos](../coordinacion/Direccion_codex_v1.json)

**El modelo detectó la relación artificial cuando el signo reciente se repetía. Perdió cuando esa relación se invirtió y también cuando varias ganancias pequeñas ocultaron pérdidas grandes.** Son pruebas de comportamiento del software. Sigue sin demostrarse una ventaja direccional en mercado.

Se usaron 128 trayectorias de 240 ventanas en cada escenario. Los seis escenarios reutilizan los mismos sorteos. En total se puntuaron 184.320 pronósticos. Las ventanas de una trayectoria comparten memoria. El Brier incluye todas las predicciones, incluso abstenciones, y cuanto menor es mejor. La referencia constante de 0,5 obtiene 0,25. Las tres últimas columnas solo cuentan decisiones con voto. El neto descuenta 5 puntos básicos por voto. La última columna compara con apostar siempre al alza en esas mismas ventanas.

| Escenario | Brier del modelo | Brier de frecuencia | Votos de 30.720 | Acierto | Neto en pb | Sobre alza en pb |
|---|---:|---:|---:|---:|---:|---:|
| Moneda justa | 0,2525 | 0,2541 | 1.602 | 50,31 % | −4,69 | +0,50 |
| Alza del 60 % sin pista contextual | 0,2436 | 0,2443 | 3.726 | 58,64 % | +3,64 | −0,35 |
| Continuación del signo al 75 % | 0,2068 | 0,2548 | 24.598 | 74,80 % | +19,80 | +24,54 |
| Inversión a mitad | 0,2281 | 0,2548 | 18.020 | 69,56 % | +14,56 | +19,07 |
| Pérdidas grandes e infrecuentes | 0,1438 | 0,1322 | 29 | 86,21 % | −23,97 | 0,00 |
| Movimientos inferiores al costo | 0,2068 | 0,2548 | 0 | — | — | — |

## Errores que deben quedar en la memoria

- **Inercia al cambiar el patrón.** La primera mitad tuvo un neto de +20,01 pb por voto. En los primeros 20 pasos tras el giro se emitieron 1.651 votos en 2.560 oportunidades. Solo acertó el 24,11 % y perdió 30,89 pb por voto. La segunda mitad completa dio +8,28 pb. Sus primeras 20 ventanas están incluidas en ella.
- **El acierto puede engañar.** En el escenario de pérdidas grandes ganó 25 veces y perdió cuatro. El costo y el tamaño de las pérdidas dejaron un neto negativo. Es una muestra seleccionada de solo 29 votos y la frecuencia simple también obtuvo mejor Brier. El informe contrasta ambas cosas y conserva la peor pérdida.
- **La deriva puede explicar el beneficio.** En el escenario alcista el neto fue positivo y aun así siempre subir rindió más en las mismas decisiones. Con moneda justa el modelo tomó riesgos innecesarios en el 5,21 % de las ventanas. Mejorar el Brier reciente de entrenamiento no evita falsos positivos.
- **El costo puede anular una predicción.** Con movimientos de 2 pb y costo de 5 pb hubo cero votos. El acierto de las decisiones queda indefinido. El Brier fue el mismo que en continuación.

La versión permanece congelada con estos errores. Investigar en una propuesta posterior cómo suspender decisiones al detectar cambios de régimen o pérdidas asimétricas. Esa propuesta necesitará datos nuevos y controles propios. No escoger parámetros ni certificar una mejora con estas trayectorias.

## Ensayo de integración con la liga

Se reprodujeron las primeras 24 sesiones NYSE completas desde el 14 de diciembre con barras artificiales. Cada día alternó el signo del movimiento. Para la franja f de 0 a 25 se usó un cierre de 100 más o menos 0,1 × f, banda ±2 % y costo de 5 pb. El diario de ensayo guardó las primeras 18 filas con sus resultados calculados a ocho barras, igual que la estructura del productor. Se adelantó solo el reloj de prueba a 23 minutos después de cada cierre de decisión. El ensayo comprueba compatibilidad y persistencia. No reproduce la disponibilidad real del proveedor.

En cada llamada se releyeron los archivos temporales desde disco. La liga reconoció 120 registros, 60 direcciones y 60 abstenciones. No encontró votos tardíos. Al día siguiente de la última sesión se habían calificado 120 ventanas y 72 cumplían los requisitos de aprendizaje. Repetir la última llamada no alteró un solo byte. No se enviaron estos votos de prueba a la rama compartida.

## Reproducción y uso

```powershell
python -m herramientas.estres_direccion
python -m herramientas.cerebro_direccion diaria
python -m herramientas.cerebro_direccion intradia
python -m herramientas.cerebro_direccion intradia --registrar
```

La primera orden solo genera escenarios sintéticos. Se repitió dos veces con salida idéntica. SHA-256 del JSON UTF-8 con finales de línea LF y salto final `5b692230eb89f3f3def498d0a1463411d69fb2f495490d27791e92325528abc6`. Las demás leen diarios locales prospectivos de `salidas/`. Sin `--registrar` no se escribe ningún voto. En el modo de registro se preservan las filas previas y el reloj se comprueba otra vez al guardar. La memoria se reconstruye desde los votos guardados y los cierres disponibles. Una corrección del proveedor podría cambiar el aprendizaje futuro. Conservar los originales para auditarlo.

**Límite de publicación.** El comando local no publica votos en GitHub. LAB-42 exige sello externo dentro de la tolerancia. El corte de 20 minutos en `intradia_vivo.descargar` deja como máximo diez minutos para entregar el voto. El [workflow existente](../.github/workflows/paper.yml) solo actualiza el diario intradía si ya llegó el minuto 30. La corrida del minuto 05 suele omitir esa actualización y la del 35 ya está fuera de plazo. No se puede depender de ese diario para votar a tiempo. Una fuente puntual de solo lectura tendría que entregar el mismo contrato dentro de la ventana. No contar omisiones como abstenciones deliberadas ni rellenar decisiones después. No se modificaron horarios, proveedor ni credenciales.

El informe diario incluye una simulación paralela de SPY cuando hay panel y diario compatibles. Las cuentas a 2 y 5 sesiones incluyen el desfase de ejecución, los costos y la banda de la cuenta base. El tamaño se reduce únicamente en la copia simulada. El diario no acredita por sí solo cuándo se publicó el VIX. Esta reproducción queda separada de la liga, de las decisiones de cuenta y de las fases de evidencia del registro.

En el modo intradía, el campo `entrega` indica el próximo cierre y su plazo, si ya hay una vela utilizable y qué activos tienen un voto previo. Una abstención requiere una decisión válida con dirección cero. Las ausencias del proveedor y los vencimientos sin voto quedan separados. En la reproducción diaria GLD y TLT pueden comenzar más tarde porque necesitan calcular su propia volatilidad. Cada serie empieza en su primer cierre registrado. No se rellenan lagunas intermedias.
