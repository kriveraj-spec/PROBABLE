# PROBABLE · Estado y siguiente paso

## Punto de partida

La rama de relevo reúne el trabajo de los PR [1](https://github.com/kriveraj-spec/PROBABLE/pull/1) (revisión G01), [2](https://github.com/kriveraj-spec/PROBABLE/pull/2) (diagnóstico), [3](https://github.com/kriveraj-spec/PROBABLE/pull/3) (arquitectura y bitácora) y [4](https://github.com/kriveraj-spec/PROBABLE/pull/4) (entorno local). En la preparación del relevo seguían abiertos. No volver a aplicar sus cambios sobre esta rama. Revisar el estado actual antes de integrar y elegir una sola vía de integración.

**Primera sesión con Claude.** Trabaja en la copia de C:\dev\PROBABLE. Confirma ruta, rama y estado local. Desde la raíz, una vez en la rama de relevo, ejecuta lo siguiente en PowerShell.

```powershell
git status --short --branch
uv sync --locked
uv run --locked pytest -o addopts='' -q
uv run --locked ruff check tests
```

La referencia de Codex es Python 3.12.16 en Linux, 31 pruebas y 12 subpruebas superadas, Ruff sin observaciones. En Windows Claude había validado 24 pruebas de entorno antes de incorporar las siete de bitácora. Si aparecen solo 24, comprueba que tests/test_bitacora.py esté presente. Si falla la instalación, conserva uv.lock y diagnostica el primer error. No regeneres dependencias a ciegas.

## Estado vigente (8 dic 2026, Lima)

- **Paso 0 cumplido.** En Windows, rama `codex/relevo-claude`, Python 3.12.16: 31 pruebas y 12 subpruebas superadas, Ruff sin observaciones. Igual que la referencia de Codex.
- **Paso 1 entregado para revisión.** `demos/paso1_futuro_oculto.py` con datos ficticios y sin red. Distingue rechazo por mecha, espera de cotización posterior, bloqueo por cotización atrasada y vencimiento de la señal. Nunca abre posiciones porque los límites ficticios no están aprobados. Siete pruebas nuevas en `tests/test_paso1_futuro_oculto.py`, incluida la de futuro oculto. Total: 38 pruebas y 12 subpruebas.
- **Siguiente:** paso 2, decisión de Rivera. Parámetros provisionales que debe fijar: caducidad de la señal (5 min en la demo), tolerancia de atraso de cotización (2 s), límites de la cartera ficticia y conducta al terminar la sesión.

Ejecutar la demostración: `uv run python -m demos.paso1_futuro_oculto`.

## Trabajo por etapas

| Paso | Tarea | Evidencia para avanzar |
|---|---|---|
| 0 | Reproducir la base en Windows | Rama, versión de Python, conteos de pytest y Ruff. Informar diferencias. |
| 1 | Preparar una demostración manual con futuro oculto | Mostrar una vela que solo atraviesa un nivel con la mecha, otra que cierra encima y una cotización atrasada. Distinguir rechazo, espera y bloqueo. Usar datos ficticios sin cuenta. |
| 2 | Pedir a Rivera decidir si arranca el prototipo local | Acordar alcance inicial, caducidad de datos, límites de simulación y comportamiento al acabar la sesión. No asumir permiso para operar. |
| 3 | Si se aprueba, construir la primera reproducción sin red | Repetir el mismo flujo al reiniciar, sin duplicados. Alterar datos futuros sin cambiar decisiones previas. Simular desconexión y recuperación. Sin interfaz ni órdenes reales. |
| 4 | Auditar datos y costos antes del estudio | Fuente, plaza, derechos, sesiones, huecos, cotización ejecutable, demoras, comisiones y tamaño muestral por mercado. Verificar horas de barras de 15 minutos. |
| 5 | Cerrar G01 antes de mirar rendimientos | Protocolo fechado, mercados separados, corte cronológico, controles, costos y criterio de incertidumbre. Luego evaluar fuera de muestra. |
| 6 | Evaluar vigilancia en tiempo real y memoria | Solo tras validar las fases previas. Medir latencia, falsas alarmas, incidentes, recuperación y degradación con IA desconectada. |

## Decisiones sobre G01 todavía pendientes

Leer [G01](../investigacion/G01.md) y [la revisión de Claude](Respuesta_Claude_03.md) al llegar a este estudio. El borrador original no recoge todavía todas las correcciones. El experimento es independiente del desarrollo del observatorio.

- Barras de 15 minutos, máximo de las 20 anteriores, cierre estrictamente superior y horizonte fijo de cuatro horas desde la entrada. Excluir ventanas incompletas. El ejemplo gráfico tiene menos barras y solo ilustra el concepto.
- Mantener siempre el control aleatorio de igual frecuencia por franja. Una correlación baja solo podría retirar el placebo de rango. El umbral de 1,5 es provisional. Falta fijar regla de volumen y periodos de desarrollo, validación y prueba. Recalcular potencia para el contraste elegido.
- SPY con IEX como fuente candidata para historia y vivo. Contrastar SIP por separado y medir discrepancias. Verificar cobertura real, sin dar por confirmado el primer año. Alinear por hora de Nueva York, incluidos cambios estacionales y cierres anticipados. BTC/USD queda pendiente de plaza, tarifas y separación de laborables y fines de semana.
- Si los datos no alcanzan, informar que el resultado es exploratorio. Las salidas anticipadas pertenecen a otro experimento. Los modelos de lenguaje no deciden la validez de su propio entrenamiento.

## Registro de relevo

Al cierre añade una línea con fecha, rama, cambio comprobado, prueba, bloqueo y siguiente acción. Mantén arriba el estado vigente. No copies secretos ni transcripciones completas.

| Fecha | Responsable | Resultado | Siguiente acción |
|---|---|---|---|
| 7 dic 2026, Lima | Codex | Entorno y pruebas de bitácora combinados en copia aislada. Se pausó la revisión diaria de Codex. | Claude verifica la base conjunta en Windows. |
| 8 dic 2026, Lima | Claude | Paso 0 reproducido en Windows (31 + 12). Paso 1 en rama `claude/paso1-futuro-oculto`: demo ficticia y 7 pruebas, 38 + 12 superadas, Ruff limpio. Sin red ni cuentas. | Rivera revisa la demo y decide el paso 2. |
