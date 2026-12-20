# Tendencia comparada · resultados del ensayo sintético

19 de diciembre de 2026 · [Protocolo fijado antes del ensayo](Tendencia_comparada_v1.md) en `a5f7606` · [Código del ensayo](https://github.com/kriveraj-spec/PROBABLE/tree/12c907c8936c5e788731d8859e6bbfee63f83b45) · Semilla 197.

**La combinación aprendió una tendencia persistente, pero reaccionó tarde cuando el patrón cambió de signo.** En esa transición perdió dinero simulado y su error de probabilidad superó al de la referencia del 50 %. Se conserva la regla inicial y el resultado adverso. Ninguna cifra valida una estrategia de mercado.

## Comparación con métodos anteriores

- [LAB-62](LAB62_resultados.md) publicó 75 eventos de 2022–2024. La referencia de tomar todos dio +60,8 pb por evento y el filtro de fuerza +35,2 pb. A igualdad de exposición el filtro quedó 3,2 pb por debajo (p = 0,780). Por eso se compara cada evento con la señal simple, en la ventana y los activos de [LAB-44](LAB44.md) o [LAB-50](LAB50.md). Una fuerza desconocida queda fuera del par y sigue en el control de todos. El resultado histórico motiva la comparación y no establece el rendimiento futuro.
- [LAB-67b](LAB67b_resultados.md) mostró que el resultado descriptivo de SPY cambiaba de +2,23 a −0,07 pb por día al añadir 45 minutos de demora. La nueva calificación de tendencia usa el signo, el orden y la hora de observación archivados. Recalcular una señal con precios SIP definitivos solo sirve para el camino ideal. Un cierre IEX provisional no permite dar por finalizado el día. La diferencia entre ambos recorridos incluye la discrepancia de fuentes y la demora.
- La predicción a dos horas conserva en una misma fila las probabilidades de tres cerebros, las referencias neutral y de frecuencia anterior, el componente gráfico y la mezcla sin ese componente. Los eventos no cuentan como votos de dos horas. Los rangos aportan un requisito de vigencia. La oposición unánime de pares comparables o noticias contrarias puede frenar la propuesta experimental. Esperar sigue siendo una decisión medible.

## Resultados reproducibles

Cuatro historias de 160 sesiones artificiales. Los tres pronósticos de entrada son simulados. En el ensayo, v1 vale 0,65 o 0,35 según la señal y v2 y v3 valen 0,50. Los seis indicadores están deliberadamente alineados. Esto comprueba el mecanismo de aprendizaje y sus fallos, sin medir la pericia de los pesos reales ni el cálculo de indicadores sobre precios reales.

| Entorno | Brier integrado ↓ | Sin componente gráfico ↓ | Base previa ↓ | Entradas / 160 | Neto integrado | Costo doble | Seguir siempre la señal |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tendencia persistente | 0,18807 | 0,19298 | 0,25670 | 80 | +11,25 | +10,00 | +26,25 |
| Inversión a mitad | 0,25198 | 0,25147 | 0,25515 | 13 | −1,77 | −1,97 | +1,25 |
| Ruido | 0,25212 | 0,25132 | 0,25348 | 0 | 0,00 | 0,00 | −3,75 |
| Pérdidas grandes infrecuentes | 0,11886 | 0,15927 | 0,25664 | 0 | 0,00 | 0,00 | −14,50 |

Neto en puntos básicos por oportunidad, contando cada espera como cero. Costo de 2,5 pb por entrada y 5 pb bajo estrés, sin cambiar las señales. En este ensayo el retorno ejecutable coincide con el nominal. Las pruebas de retraso son independientes. Brier es el error cuadrático medio de predecir una subida. Menor es mejor y pronosticar siempre 50 % da 0,25.

- **Persistencia.** Hubo 75 % de aciertos en las 80 entradas. El componente gráfico redujo el Brier frente a la misma mezcla sin ese componente. Seguir siempre el patrón generó mayor neto. El gráfico aislado obtuvo Brier 0,18501, también mejor que la mezcla.
- **Cambio de régimen.** Las 13 entradas llegaron después de la inversión y solo acertaron el 30,8 %. El Brier en la segunda mitad subió a 0,32004. El umbral histórico de evidencia no detectó el cambio a tiempo.
- **Ruido y cola.** El modelo esperó en ambos. En el último caso, seguir siempre la dirección acertó el 90 % y aun así perdió 14,50 pb por oportunidad. Las esperas evitaron la exposición, sin demostrar acierto de entradas.

## Cómo funciona dentro del proyecto

[El ciclo de decisión](../herramientas/cerebro_vivo.py) guarda `contraste_2h` en el registro v3 de `salidas/cerebro_decisiones.jsonl`. Solo se forma la combinación si se conocen los tres pronósticos a tiempo. El campo conserva rasgos, niveles de evidencia, pesos, motivo de abstención, costo en el registro padre y el cierre de origen. No se reescribe el voto de ningún cerebro. Los días del mismo activo pesan por igual y se excluyen resultados actuales y futuros del aprendizaje.

[El informe](../herramientas/contraste_cerebro.py) incluye Brier y frecuencia de subida por bandas de probabilidad. La comparación económica comienza en la primera apertura posterior al sello y termina en el cierre objetivo original. Exige las ocho barras cerradas y únicas. Las ventanas superpuestas impiden interpretar la suma como resultado de cartera. Si el proveedor revisa las barras del desenlace, la evaluación puede cambiar al reconstruirse. El precio inicial y los pronósticos originales permanecen archivados.

[El contraste de eventos](../herramientas/contraste_eventos.py) exige una cesta completa para la Fed y los cierres oficiales para TLT. Los eventos anteriores sin los nuevos campos de auditoría no se rellenan retrospectivamente. Los lectores de eventos y de tendencia acotan la consulta al periodo de vigilancia. Con historia insuficiente, la fuerza de eventos queda ausente y la tendencia puede esperar durante el arranque.

## Verificación sin mercado

```powershell
python -m herramientas.estres_tendencia_comparada
python -m pytest -o addopts='' -q undefined
python -m herramientas.auditar_registro --base acb3ec302294edabd57bc596eb9723530745d96a
ruff check .
```

**Siguiente investigación.** Registrar una prueba nueva para comparar la memoria acumulada con un detector de deterioro que observe únicamente errores ya vencidos. Separar las trayectorias de evaluación de estas cuatro, medir el costo de falsas alarmas y conservar la regla v1 como referencia congelada. Sin selección retrospectiva de parámetros ni promoción a la cuenta.
