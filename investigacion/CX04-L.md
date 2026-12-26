# CX04-L · Invertir el mayor tamaño admisible según la frecuencia de pérdidas y la incertidumbre

## Diez ideas antes de medir

1. Elegir el mayor tamaño cuyo riesgo de pérdida grave respete el presupuesto.
2. Cobrar a la memoria los días en efectivo mientras sube el mercado.
3. Comparar el coste de dos formas de esperar, reducir o aplazar la entrada.
4. Exigir más evidencia para pasar de 25 % a 0 % que para bajar de 100 % a 75 %.
5. Contar las alertas por episodios para no confundir duración con evidencia.
6. Usar una memoria que se reinicie al cambiar la distribución de errores.
7. Reservar una parte de la cartera para probar una hipótesis distinta.
8. Separar la vuelta al mercado del tamaño inicial de una posición.
9. Congelar una decisión de esperar hasta comprobar si falló el motivo.
10. Hacer que la memoria explique la diferencia entre 0 % y el menor tamaño positivo.

Elijo 1 porque K confundió proteger con reducir siempre que hubo dudas.
El límite estadístico se usa como margen heurístico, no garantiza cobertura
con observaciones dependientes.

## Regla congelada

Conservar q, datos y cortes de H y los tres grupos, cinco sombras y retraso
de dos cierres de K. Para cada tamaño contar en los últimos 126 ejemplos
del mismo grupo las pérdidas netas estrictamente mayores del 1 %. Con
menos de 20 casos usar H. Desde 20 casos elegir el máximo peso de 25,
50, 75 o 100 % cuyo límite superior unilateral de Wilson al 90 % para
esa frecuencia sea ≤ 10 %. Si ningún tamaño positivo pasa, efectivo.
Seguir evaluando las cinco alternativas todos los días. Anotar cuántas
veces la incertidumbre cambia el tamaño frente al mero porcentaje observado,
sin simular una rentabilidad alternativa.

Conservar las comparaciones, costes, criterios y 20.000 calendarios de H.
Umbral 0,05/156, resolución 1/20.001. Además, en juicio exigir frecuencia
de pérdidas netas >1 % no superior al 10 % y superar una segunda posición
pasiva calibrada con todo el diseño medido. Fijar esa fracción inicial
antes del primer cierre de 2022 al cociente de desviaciones típicas de
retornos diarios netos de la regla y de mantener SPY durante el diseño,
acotado entre 0 y 1. No recalibrar viendo el juicio. Informar del riesgo
real de ambos, sin afirmar igualdad exacta. Sólo un contraste de juicio.

Turno 12 del presupuesto de [CX04](CX04.md). Sin entrenamiento
con el futuro, años ya explorados. Sólo simulación, sin voto en el consejo.

```propuesta
{
  "id": "CX04-L",
  "mecanismo": "Invertir el mayor tamaño admisible según la frecuencia de pérdidas y la incertidumbre",
  "informacion": "Límite superior de Wilson para el riesgo de perder más del 1 % según contexto y tamaño",
  "referencia": "investigacion/CX04.md",
  "frecuencia": "diaria",
  "variantes": 1,
  "n_esperado": 1000,
  "sigma": 0.01,
  "efecto_esperado": 0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». La consulta de memoria
no aportó una expectativa fundada. Se prueba por encargo para aprender
y descartar. El tamaño y la escala de C7 son sólo supuestos de planificación.
