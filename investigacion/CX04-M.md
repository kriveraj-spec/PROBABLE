# CX04-M · ¿Cuándo levantar una pausa sin esperar a que caduque la alarma?

La mente consultada en local no encontró un precedente directo. L12 y la
réplica de Claude con Alpaca advierten que reducir tamaño ya controla
riesgo y cuesta rendimiento. La pregunta nueva es si el día de regreso
aporta algo al mantener iguales los días invertidos por tamaño y año.

## Diez ideas antes de medir

1. Levantar la pausa al observar la primera pérdida dentro del pronóstico.
2. Exigir al regreso recuperar la mitad del deterioro acumulado en la alarma.
3. Volver sólo cuando se reduzca la discrepancia de riesgo entre dos horizontes.
4. Aprender el tiempo de espera de episodios completos separados por un mes.
5. Simular un centinela que sólo observa el precio nocturno mientras esperamos.
6. Reactivar la inversión cuando dejen de coincidir los errores de tres sectores.
7. Reservar un único intento de regreso por trimestre y medir el coste de agotarlo.
8. Comparar el regreso de un agente con memoria intacta y otro que olvida la crisis.
9. Pedir a un crítico que estime el coste de otra sesión en efectivo sin ver SPY.
10. Separar una alarma debida a un salto único de una secuencia de pérdidas pequeñas.

Elijo 1. Permite observar qué pasa en una sesión fuera y distinguir
la utilidad de esa información del mero ahorro de tiempo en efectivo.

## Una regla y un contraste de decisión

Mantener datos, calentamiento, cortes y cálculo de [H](CX04-H.md).
SPY ajustado local de Stooq, calendario NYSE 2016–2024. Para el retorno
t del cierre t−1 al t sólo sabemos hasta t−2. Aplicar la alarma de
[I](CX04-I.md) con tres o más pérdidas estrictamente superiores al
cuantil de H entre las diez últimas observaciones válidas consecutivas.
Un episodio es una racha contigua de alarma, sin reinicio al cambiar de
año. Al empezar, pasar a efectivo. Desde el tercer día de alarma, volver
al tamaño de H si alguna sesión del episodio ya conocida tuvo −r ≤ q
(incluye subidas). Seguir H hasta la próxima racha, incluso si vuelve
a fallar el pronóstico. Sin alarma, H. Conservar la memoria al iniciar
juicio con capital nuevo. Si H pide cero, respetarlo.

Cartera de H con deriva, 1,18 pb por lado sobre lo negociado, incluida
liquidación, sin intereses ni deuda. Diseño desde el 8 de agosto de 2016
hasta 2021. Juicio desde el cierre del 3 de enero de 2022 hasta el último
cierre de 2024. Comparar en ambos con H, I, SPY, efectivo y compra
pasiva sin reajustar calibrada con las primeras 63 observaciones como H.
En juicio añadir otra compra pasiva con peso mínimo entre 1 y el cociente
de volatilidades realizadas de M y SPY en diseño.

Azar condicional. Sólo entre días de alarma desde el tercero con H > 0,
permutar los pesos de M dentro del mismo año y tamaño de H. Conservar
el resto intacto. Cada calendario mantiene los días en cada tamaño,
puede fragmentar pausas y pagar más costes. Es un diagnóstico retrospectivo
de fechas, sin suponer que el azar sea ejecutable. Contar posibilidades
como producto de combinaciones. Si hay hasta 20.000, enumerar y usar
p exacta con empates. Si hay más, 20.000 sorteos uniformes independientes
con reemplazo, generador NumPy 26113 reiniciado por tramo, p = (1 + casos
con riqueza log ≥ observada − 1e−12) / 20.001. Mediana neta como referencia.
Los dos primeros días se mantienen fijos. Informar además si el azar
negocia más y su mediana sin costes frente a M sin costes, sin otro p.

Turno 13. Exigir p de juicio < 0,05/182. La simulación permite 1/20.001,
pero si el soporte real impide aprobar se registra como inconcluso y no
se cambia el contraste. Diseño sólo diagnóstico. Exigir en ambos tramos
ganar a todas las referencias netas, menor caída máxima que SPY y que
H, y superar a SPY duplicando costes y al quitar los cinco mejores
excesos diarios logarítmicos. Exigir además superar a la mediana sin
costes en ambos y al pasivo de diseño en juicio. Contar días recuperados
frente a I y su signo, episodios con cambios y exceso frente a I al
quitar el mejor episodio (incluido el primer día posterior para costes).
Sin promoción ni acceso al periodo reservado. Años ya explorados.

```propuesta
{
  "id": "CX04-M",
  "mecanismo": "Reabrir una pausa cuando el primer resultado observado en efectivo respeta el pronóstico de pérdida",
  "informacion": "Errores maduros de la pausa actual y placebo condicionado a tamaño y año",
  "referencia": "investigacion/CX04.md",
  "frecuencia": "diaria",
  "variantes": 1,
  "n_esperado": 1000,
  "sigma": 0.01,
  "efecto_esperado": 0
}
```

## Adenda C7

«el efecto esperado tras costos debe ser positivo». No hay evidencia
para atribuirle una ventaja positiva. Se intenta refutar la reentrada.
El tamaño esperado describe sesiones del diseño, no días independientes
de reentrada. Sin voto ni uso operativo.
