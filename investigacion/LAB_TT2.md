# LAB-TT2 · Dos tiempos por operación (protocolo)

Escrito el 29 de diciembre de 2026, antes de correr nada con precios reales y antes de ver el resultado de [LAB-TT1](LAB_TT1.md). Idea de Rivera (29-dic, 10:39 de Lima): «si ese limite pasa un tiempo o se está manteniendo en ese tramo respecto a el tiempo primero ideal que tu mismo pusiste […] luego un respectivo tiempo para moverse dentro de los limites o lelgar al objetivo».

## Las reglas

El objetivo, el freno y el cierre porque el gráfico deja de dar la razón siguen iguales. Solo cambia el plazo.

- **Hoy:** un plazo único de 26 velas (corta) o 130 (larga).
- **Tiempo ideal:** lo que tardaron en llegar a su objetivo la mitad de las operaciones iguales que llegaron, ya cerradas antes de ese trimestre (`probable/tiempos.py`).
- **Cerrar al pasar el tiempo ideal:** si sigue abierta, se cierra.
- **Revisar y dar un segundo tiempo:** si sigue abierta, se mira en ese momento. Si va ganando después de costos, sigue otro tiempo igual, sin pasar del plazo de hoy. Si no, se cierra.

## Examen

Las mismas entradas para las tres salidas, en bolsa, 2018–2021, con velas SIP de 30 minutos. LAB-TM1 no miró esos años. 2025 en adelante sigue sellado.

- **H1:** cerrar al pasar el tiempo ideal deja más que la salida de hoy.
- **H2:** revisar y dar un segundo tiempo deja más que la salida de hoy.

Se compara operación por operación, con costos, y el dinero que se libera antes no gana nada: si una regla pasa así, pasa de verdad. Cada día vale una observación; bootstrap en bloques de 20 días, semilla 81232; Holm sobre 2 al 5 %. Además debe mejorar en 2018–2019 y en 2020–2021. Se describe, sin prueba, lo mismo en bolsa y coins de 2022–2024 y cuánto rinde cada día de dinero puesto.

## Ensayo previo con precios inventados

En 16 mundos sin nada que leer, H1 pasó en 1 y H2 en ninguno. Allí las tres salidas dieron casi lo mismo, con diferencias de hasta 2 pb: cambiar cuándo se sale no crea ganancia si el precio no tiene memoria.

## Adopción

Si una regla pasa, se propone probarla en simulación, aparte de la cuenta en vivo, con el sí de Rivera. Si no pasa, el tiempo ideal se puede mostrar como información, sin cambiar las salidas.

## Propuesta

El revisor C7 no puso objeciones.

```propuesta
{"id": "LAB-TT2", "mecanismo": "Si una entrada tenía razón, el movimiento suele llegar pronto; una operación estancada pasado su tiempo habitual dice que la razón ya no está, y mantenerla solo deja el dinero expuesto", "referencia": "Lopez de Prado 2018 (Advances in Financial Machine Learning, triple barrera y límite de tiempo); Kaminski y Lo 2014 (When do stop-loss rules stop losses?, J. Financial Markets)", "informacion": "velas SIP de 30 minutos de la cuenta de todos los mercados: salida según el tiempo que tardaron las operaciones iguales", "frecuencia": "30 minutos", "variantes": 2, "n_esperado": 1000, "sigma": 0.003, "efecto_esperado": 0.0003}
```
