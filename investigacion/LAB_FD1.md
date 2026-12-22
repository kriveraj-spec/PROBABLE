# LAB-FD1 · seis fechas nuevas de flujos obligados o anuncios (protocolo)

Autor: Claude. Fecha: 2026-12-22. Pedido de Rivera (22-dic): más señales para subir la probabilidad. Lo único que ha pasado hasta hoy son fechas conocidas con alguien obligado a operar (Fed, fin de mes; subastas quedó frágil). Aquí se prueban seis fechas **que no están en `errores.json`**, cada una con causa publicada. Pre-registro: este archivo, `herramientas/labfd1.py` y las fechas de `calibraciones/wasde_fechas.json` se suben a GitHub antes de la primera corrida (`laboratorio.yml`, opción `labfd1`).

## Las seis pruebas (regla fija, una sola versión de cada una)

| id | causa | regla | fuente |
|---|---|---|---|
| F1 cobertura de divisas | Los fondos extranjeros con acciones de EE. UU. venden dólares a fin de mes si las acciones subieron | Señal: signo de SPY en el mes hasta el cierre de T−2 (T = último día de bolsa). Largo FXE, FXB, FXY, FXA, FXC y FXF a partes iguales si SPY sube, corto si baja; de T−2 a T | Melvin y Prins (2015) |
| F2 pago de dividendos | El dinero de los dividendos se reinvierte el día que llega, y la fecha se anuncia semanas antes | Largo SPY el día en que lo pagado hoy y ayer está en el 20 % más alto de las 252 sesiones previas | Hartzmark y Solomon (2025, AER) |
| F3 inventario de gas | El informe semanal de la EIA concentra la caída del gas | Corto UNG del cierre del miércoles al cierre del jueves. Se omiten las semanas con feriado federal en miércoles o jueves y la del 5-dic-2018 | Prokopczuk, Wese Simen y Wichmann (2021) |
| F4 efectivo de fin de mes | Los fondos venden acciones para tener efectivo el último día y la presión se revierte | Con liquidación a L días (3 hasta el 4-sep-2017, 2 hasta el 27-may-2024, 1 después), la presión termina en E = T−(L+1). Operar SPY contra el signo de las 5 sesiones que terminan en E, de E a T | Etula, Rinne, Suominen y Vaittinen (2020) |
| F5 rebalanceo entre países | Los fondos globales con pesos fijos venden la región que ganó en el mes | Como LAB-74, pero SPY−EFA y SPY−EEM (promedio de los dos pares): contra el ganador del mes en las 5 sesiones finales | Camanho, Hau y Rey (2022) |
| F6 informe WASDE | Prima por cargar granos durante el informe mensual del USDA | Largo CORN, SOYB y WEAT a partes iguales, del cierre anterior al cierre del día del informe | Savor y Wilson (2013), extendido por nosotros a granos: la causa más débil de las seis |

F2 usa unas 70 empresas grandes: rendimiento del dividendo (dividendo / precio sin ajustar) × capitalización fija aproximada de 2019. Las fechas y montos salen de Alpaca. Es una aproximación al pago total del mercado.

## Prueba

- Resultado por evento: signo × (rendimiento − media de los días sin evento del mismo tramo × días) − costo. Restar la media evita premiar la simple tendencia del activo.
- Costo: `lab39.costo` por pata. UNG y granos pagan 12 pb ida y vuelta por su spread mayor. Los cortos pagan préstamo (UNG 5 % anual, el resto 1 %). En F2, días seguidos pagan una sola entrada y una sola salida.
- **Juicio 2022–2024, una sola vez:** p por permutación de signos por mes (`lab76.permutacion`), Holm al 5 % sobre las seis. Además: resultado de 2016–2021 > 0 y neto sin restar la media > 0 en 2022–2024. 2025–2026 sigue sellado.
- Si faltan datos (menos del 90 % de los eventos esperados, o menos del 80 % de las empresas en F2), p = 1 y se informa como «faltan datos».
- Descriptivo, no decide: costo doble, sin el 10 % mejor y media por año.

## Cuántas ideas van

Con esta tanda, el proyecto suma unas 30 pruebas de fechas (LAB-44, 45, 46, 50, 51, 52, 71, 74, 75, 76, SUB1 y esta). Con 30 ideas sin valor se espera 1,5 con p < 0,05 por azar. Por eso se informa también una **barra dura**: p < 0,05/30 = 0,0017.

## Adopción

- Pasa Holm: vigilancia en vivo **sin órdenes**, con umbral escrito antes de empezar.
- Pasa Holm y la barra dura: se propone además un libro paper con placebo.
- No pasa: memoria de errores y lección. No se prueban variantes de la misma regla con estos años.

## Adenda C7

Objeción: «Pocos eventos: F1, F4, F5 y F6 tienen unos 36 en 2022–2024». Respuesta: cierto. Solo se detectan efectos grandes. Un «no pasa» significa «no demostrado», no «no existe».

Objeción: «F2 tiene poca potencia». Respuesta: cierto. Se esperan unos 6 pb por día y el error típico será de unos 9 pb.

Objeción: «F5 se parece a LAB-75 y F4 a LAB-5». Respuesta: LAB-75 fue acciones contra bonos; aquí son acciones contra acciones. LAB-5 compraba siempre; aquí la dirección depende de la presión previa y la fecha se mueve con la regla de liquidación. Aun así cuentan como pruebas nuevas.

Objeción: «Son efectos ya publicados y pueden haberse agotado». Respuesta: es justo lo que mide 2022–2024. Los propios autores de F3 señalan que el efecto venía bajando.

## Fe de errata (22-dic-2026, después de la primera corrida)

La revisión de Codex en el PR 230 encontró dos diferencias entre el código y este protocolo. Los rendimientos de varias sesiones se sumaban en vez de componerse (afecta a F1, F4 y F5). La cobertura del 90 % se medía por sesiones y no por eventos. Se corrige el código y se repite la corrida. Las reglas, los tramos y la forma de juzgar no cambian. Primera corrida, en exceso y p de 2022–2024: F1 −2,0 (0,60); F2 −6,0 (0,75); F3 +13,7 (0,34); F4 +28,9 (0,18); F5 +6,3 (0,39); F6 −32,0 (0,90).

Segunda corrida (22-dic-2026, código corregido): mismos veredictos. El mayor cambio es de 0,5 pb.
