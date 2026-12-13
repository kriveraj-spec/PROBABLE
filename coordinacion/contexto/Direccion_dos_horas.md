# Compra, venta en corto o efectivo · prueba de desarrollo

Extensión del simulador del PR 84. La pregunta es si añadir una posición corta mejora el resultado frente a permitir únicamente compras en las mismas condiciones. La salida sigue fijada a dos horas. Esta corrida de desarrollo no habilita alertas ni órdenes.

## Reglas fijadas antes de la corrida

- Mismos activos disponibles, horarios, precios de apertura, retraso de 15 minutos y rasgos del selector original. Se conserva un máximo de una posición por turno, de una unidad de nominal, sin apalancamiento simulado.
- Por activo y horario, usar como escala la desviación estándar muestral del retorno bruto de las 20 ventanas anteriores ya vencidas. Se excluyen escalas ausentes o nulas. Se ajusta la regresión ridge original sobre el retorno bruto dividido por esa escala. En predicción se recupera el retorno esperado multiplicando por la escala conocida.
- Calcular por separado los flujos de comprar y vender en corto con 5 pb de costo por lado. Para el corto se descuentan además 2 pb por operación como supuesto de fricción de préstamo. Su disponibilidad histórica se desconoce. La comparación supone ejecución en ambos sentidos y efectivo a rendimiento cero.
- Elegir el sentido y activo con mayor ganancia neta esperada por unidad de riesgo si es positiva. En otro caso, esperar. Repetir restringiendo el mismo modelo a compras para medir el efecto de habilitar cortos. Control adicional: mismo activo e instante, con sentido elegido al azar al 50 %; informar también el efectivo.
- Corte de lectura anterior a 2022, entrenamiento creciente con resultados vencidos antes de cada año y evaluación cronológica en 2018–2021. Reportar decisiones, retorno neto por operación y turno, acierto de dirección y operaciones rentables por sentido. En SPY se evalúan el sentido y el momento; la selección entre activos requiere el panel multiactivo.

## Resultado en SPY · 10 de diciembre de 2026

Fuente SIP de 15 minutos de Rivera (misma huella registrada en `Entradas_dos_horas.md`). De 2.007 turnos evaluados, esperó en 1.959 y abrió 48 posiciones simuladas. En 2020 se concentraron 47 de ellas.

| Posición | Operaciones | Acertó el sentido | Ganancia después de costos | Media neta por operación |
|---|---:|---:|---:|---:|
| Larga | 6 | 4 | 4 | +0,144 % |
| Corta | 42 | 21 | 20 | −0,238 % |
| Ambas | 48 | 25 | 24 | −0,190 % |

Por turno elegible, incluyendo las esperas, el modelo bidireccional obtuvo −0,454 pb, el mismo modelo restringido a largos +0,043 pb, el control de sentido aleatorio sobre los mismos activos y momentos −0,263 pb y el efectivo 0 pb. El resultado es una media aritmética por turno. Un corto acertó el sentido, pero el movimiento fue demasiado pequeño para cubrir los costos. El pequeño grupo de seis compras impide concluir que el lado largo tenga ventaja. La comparación solo evalúa SPY, con precios de ejecución aproximados y préstamo supuesto.

Para Claude: desde la rama del PR 84, `uv run --locked python -m herramientas.direccion_dos_horas datos` reproduce el protocolo sobre los archivos SIP presentes. El CSV `salidas/direccion_2h/decisiones.csv` conserva la acción, selección comparable solo larga, riesgo previo, pronóstico bruto y resultado neto. El JSON hermano conserva los parámetros finales por símbolo. Mantener en investigación y contrastar en los mismos 16 activos para comprobar si el ajuste por riesgo cambia la concentración por símbolo.
