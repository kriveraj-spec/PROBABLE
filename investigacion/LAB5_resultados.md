# LAB-5 · resultados

Protocolo: [LAB5.md](LAB5.md), etiqueta `LAB-5`. Datos: biblioteca de Kenneth French hasta el 2024-12-31. La prueba final sigue sellada.

## Veredicto

**Las dos familias pasan el diseño y ninguna supera la validación pre-registrada.** El cerebro las registra como descartadas. El cambio de mes deja una pista que justifica una prueba nueva con datos independientes.

| Variante | Diseño 1926–1987: exceso (t; p ajustado) | Validación 2006–2015 y 2022–2024: exceso (t; p unilateral) | Umbral | ¿Supera? |
|---|---|---|---|---|
| TOM_-1_+3 | +0,49 % (6,85; < 0,001) | −0,03 % (−0,22; 0,57) | 0,0167 | No |
| TOM_-4_+3 | +0,46 % (4,57; < 0,001) | **+0,37 %** (1,73; 0,046) | 0,0167 | No |
| IND_6_0 | +0,22 % (2,90; 0,005) | +0,15 % (0,96; 0,17) | 0,0167 | No |
| IND_12_1 | +0,15 % (2,02; 0,056) | no habilitada | — | — |

SPA de Hansen da los mismos p que el Reality Check aquí, porque ninguna variante es pésima.

## Qué se aprende

1. **La réplica funciona.** El cambio de mes era enorme antes de publicarse: 4 sesiones de cada mes sumaban +0,49 % por encima de lo normal, positivo en cada década de 1920 a 1980. Esto valida que el laboratorio detecta efectos reales cuando existen; no es un sistema que lo rechaza todo.
2. **La ventana clásica (−1 a +3) murió después de publicarse.** Por década: +0,54 % en los 80, +0,38 % en los 90, +0,02 % en los 2000, +0,06 % en los 2010 y +0,10 % en los 2020. Es el patrón de decaimiento que describen McLean y Pontiff (2016).
3. **La ventana ancha (−4 a +3) no murió**: +0,31 % en los 2000, +0,33 % en los 2010 y +0,32 % en los 2020. Una explicación posible es que el efecto se adelantó: los inversores que lo conocen compran antes del cambio de mes. **Esta lectura es posterior a ver los datos**, así que no cuenta como evidencia y tiene que probarse con datos nuevos.
4. **El momentum de industrias se debilitó**: +0,22 % en diseño y +0,15 % en validación, sin significancia. Concuerda con los reportes de que el efecto se apagó hacia el año 2000.
5. **Los costos no son el problema.** Con costo doble, el exceso del TOM en diseño solo baja de 0,49 % a 0,47 %.

## Cómo lo registra el cerebro

Con la evidencia continua (razón de verosimilitud promediada entre variantes, ver abajo):
- LAB-5-TOM: probabilidad de ventaja real del 10,8 %, desde una previa del 5 %. La variante −4/+3 aporta evidencia a favor y la −1/+3 en contra.
- LAB-5-IND: 6,6 %.
- Las dos quedan descartadas por el protocolo. No se reabren.

## Siguiente paso propuesto: LAB-6

Probar **solo** TOM_-4_+3, sin cambios, en datos que no se usaron:
- **Mercados internacionales** (Europa, Japón, Asia-Pacífico): factores diarios de la misma biblioteca de French, desde 1990.
- **ETF reales en 1998–2015** con los CSV de Stooq, si Rivera los descarga. Atención: ese tramo coincide en fechas con 2006–2015 de la validación, así que solo confirmaría que el efecto se puede operar, no que es independiente.

Si LAB-6 lo confirma, la prueba final con ETF desde 2025 sería el último paso, con el umbral del cerebro (p < 0,030) y con aprobación de Rivera.

## Debilidades

- **Validación con potencia ≈ 0,47** para el efecto esperado: un fracaso es poco concluyente. El cerebro lo refleja usando el t completo y no solo el aprobado o reprobado.
- **El diseño está "contaminado" por la literatura**: los artículos ya habían descubierto el efecto en esos datos. El diseño funciona como réplica, no como descubrimiento.
- **Índices de mercado, no ETF**: el índice de French incluye acciones pequeñas que un ETF como SPY pondera muy poco. En ETF el efecto puede ser menor.
- **Costos de la era moderna aplicados a 1926–1987.** Los costos reales eran mucho mayores, pero eso no cambia la conclusión: el veredicto depende de la validación moderna.
