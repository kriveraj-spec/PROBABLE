# Diagnóstico: qué funciona y qué no (después de 34 estudios)

Autor: Claude. Fecha: 2026-12-10. Fuente: el registro de hipótesis (`coordinacion/MAPA.md`, líneas `HIP`).

## Lo que no funciona

**Predecir la dirección (qué comprar o vender, y cuándo).** Se probó por todos los caminos y ninguno sobrevivió con datos que no vio:

| camino | estudios | qué pasó |
|---|---|---|
| Reversión y momentum de corto plazo | LAB-1, LAB-2/3, LAB-15, LAB-26 | p 0,86 a 0,99 |
| Leer el gráfico con IA (CNN, LSTM, boosting) | LAB-11, LAB-12 | La réplica fuera de muestra dio p 0,993 |
| Fábricas de tendencias y de bajo riesgo | LAB-13, LAB-14, LAB-16 | p 0,056 a 0,6 |
| Predicción del mercado con macro | LAB-7, LAB-19 | p 0,21 y 0,67 |
| Reacción a los reportes de resultados | LAB-24, LAB-27 | p 0,25 y 0,10; LAB-28 sigue en vivo |
| Búsqueda autónoma de 9.254 reglas | LAB-34 | La mejor no supera al azar (p 0,16); 0 de 10 en la prueba |

Por qué falla, en tres causas que se repiten:

1. **Los costos se comen las ventajas pequeñas.** Lo que opera seguido pierde siempre (LAB-34).
2. **Lo que gana en una época no gana en la siguiente.** Varias ideas pasaron con la historia larga (LAB-5, LAB-8, LAB-9, LAB-10) y no añadieron nada frente al mercado en los años recientes.
3. **Con 3 años de prueba no hay potencia** para detectar ventajas de pocos puntos básicos por día.

## Lo que sí funciona

- **Medir el riesgo:**
  - la volatilidad de 15 minutos (LAB-25, p 0,0003);
  - la mezcla del VIX con la volatilidad propia (LAB-30, p < 0,001).
  - Son rangos más angostos sin perder cobertura.
- **Ejecutar mejor:** operar a la apertura siguiente (LAB-23, p 0,03).
- **El método:** pre-registro, el revisor C7 y el bloque sellado evitaron adoptar al menos cinco «hallazgos» que eran suerte.

## El problema abierto que sí se puede atacar

El rango a 5 sesiones promete 90 % y en 2022–2024 cubrió 87 % (LAB-32, LAB-33).

- Recalibrar la forma no lo arregla.
- La corrección de escala que se usa hoy (`ajuste_aprendido`) reacciona lento: usa todos los errores acumulados y no espera a que fallen los recientes.

## Ciclo de propuestas (proponer, aplicar y, si falla, la siguiente)

1. **LAB-35:** que el rango aprenda de cada acierto y cada fallo (inferencia conforme adaptativa, ACI) en vez de la escala acumulada.
   - **Resultado:** no pasa (p 0,81). La escala aprendida vigente ya cubre 89,2 %.
2. **LAB-36:** la mezcla VIX + volatilidad propia en el pronóstico diario de los 8 ETF, junto con la escala aprendida, como funcionaría en vivo.
   - **Resultado:** no pasa (p 0,18). La escala aprendida absorbe la ventaja, y el rango diario ya cubre 89–90 %.
3. Si no pasa: tamaño de posición por riesgo con el rango mejorado, medido como caída máxima de la cuenta simulada (no dirección).
4. La dirección solo se sigue midiendo en vivo (LAB-28 y los diarios), sin más búsquedas en datos viejos.
