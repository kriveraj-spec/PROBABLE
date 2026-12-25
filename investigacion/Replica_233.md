# Réplica de la primera noche del experimentador

La [corrida 51177519692](https://github.com/kriveraj-spec/PROBABLE/actions/runs/51177519692)
dejó su [pre-registro](https://github.com/kriveraj-spec/PROBABLE/commit/51f73ca0a3e42e09ee516019cda5f7b3f4a1bcb9)
y [resultados](https://github.com/kriveraj-spec/PROBABLE/commit/5ac45bad4c0c319dc9af0077d7405e0aa1410f90)
en la rama de investigación. Se repitió con la versión de
[código #233](https://github.com/kriveraj-spec/PROBABLE/commit/5b8a795981688721c6f50c1b3bae88580bbd0a32),
el estado inicial vacío y la semilla original 20261222. El objetivo era
comprobar los resultados publicados antes de cambiar el motor.

**Los 200 registros coincidieron íntegramente** en el mismo orden, incluidos
los motivos, especificaciones, puntuaciones de curiosidad e identificadores.
El número de observaciones de diseño y el veredicto coincidieron también en
200 de 200. La mediana de la diferencia absoluta entre las medias de diseño
publicadas y las externas fue 0,20 pb por ventana. Sólo dos reglas llegaron
al juicio. Ambas fallaron de nuevo.

| Regla | N diseño / juicio | Diseño SIP / externo, pb | Juicio SIP / externo, pb | Acierto juicio externo / referencia | p juicio SIP / externo |
|---|---:|---:|---:|---:|---:|
| X-76307e4cd3 · GOOGL sigue cinco sesiones, ancla subasta | 216 / 132 | +31,31 / +31,21 | −51,11 / −51,15 | 42,42 % / 47,07 % | 0,7553 / 0,7554 |
| X-657423ce2a · MS corto dos sesiones, ancla Fed | 47 / 24 | +93,76 / +93,66 | −19,66 / −19,66 | 37,50 % / 45,41 % | 0,5115 / 0,5115 |

Los aciertos son ventanas con ganancia neta positiva. La referencia es la
misma regla en días cualesquiera que usa #233. El p contrasta la media.
La correspondencia entre fuentes también reproduce los defectos del código.

## Ventanas problemáticas en la tanda congelada

Conteo geométrico de las especificaciones y las sesiones NYSE, antes de
comprobar huecos individuales y aplicar el filtro que deja pasar a juicio.

- 70 de las 200 reglas deciden el sentido con el mismo cierre al que entran.
- En 20 reglas hay alguna ancla de diseño cuya salida cae en 2022. En 7
  hay alguna ancla de juicio cuya entrada cae en 2021. Son oportunidades de
  contaminación. El segundo conteo incluye reglas que se quedaron en diseño.
- X-76307e4cd3 registra desfase −3. La fórmula de #233 resta además una
  sesión y abre en T−4 para salir en T+1. La
  [fecha de anuncio oficial](flujo_fuentes_anuncios.md) supera la de entrada
  en 38 de las 216 ventanas de diseño y en 30 de las 132 de juicio.
  Hay otras 64 y 45 respectivamente con anuncio ese mismo día, sin acreditar
  la hora. El calendario tentativo anterior podría justificar parte de ellas.
- En GOOGL hay solapamiento. Las 216 ventanas de cinco sesiones de diseño
  emplean 727 días distintos para 1.080 retornos diarios implícitos. En juicio,
  399 días distintos para 660. No deben considerarse ventanas independientes.

## Método y reproducción

Desde la raíz, con las dependencias del repositorio y Git completo.

```powershell
git fetch origin experimentador
python -m herramientas.replica_233 --descargar
python -m herramientas.replica_233
python -m pytest -q tests/test_replica_233.py
```

[El script](../herramientas/replica_233.py) extrae sólo los archivos necesarios
con git archive en una carpeta temporal local. Ejecuta las funciones originales
preregistrar y probar del comando herramientas.experimentador. El reloj de
preregistrar se fija en 2026-12-22 21:44:03 UTC, fecha de publicación, sin
consultar precios de esa fecha. Se sustituyó la carga de mercado para evitar
dependencias de credenciales y se usaron los
[calendarios documentados](flujo_fuentes_anuncios.md) de 2016–24. El motor
siguió usando sus costes de LAB-39, incluido el sustituto de 6 pb de ida
y vuelta para GOOGL y MS.

Faltaba la caché diaria SIP de los 79 símbolos. Se usaron cierres ajustados
de Yahoo Finance con [descarga acotada en origen](../herramientas/flujo_etf_externos.py).
Dos ejecuciones con los mismos archivos locales dieron idénticos recuentos,
medias y veredictos. Fueron 2.264 sesiones y 79 series. CPER tenía 47 huecos
que quedaron sin imputar. SHA-256 del CSV de la matriz de cierres ajustados,
con índice, orden de universo original y finales LF
`b65f52c5ee505dbc626cfd5285e977fec64368246d67b7111764ad91b1970b50`.

El proveedor puede revisar sus precios. Cambiar de fuente comprueba la
sensibilidad en las mismas fechas y no añade una muestra independiente.
Los archivos originales de precios y la comparación completa por ID quedan
en `salidas/replica233/`, fuera de Git. La segunda orden sólo usa esa caché.
Los cambios de filtros introducidos después del PR #233 no forman parte
de esta réplica.
