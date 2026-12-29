# LAB-ER1 · ¿Suben las acciones en los días previos a su reporte de ganancias? (protocolo)

Autor: Claude. Fecha: 29-dic-2026 (Lima), antes de correr. Rivera: «metiéndole investigaciones a mi ultron, que funcione bien su indagación». Sigue L-CN1 (información distinta del precio) y L-PO1 (muchas empresas y fechas a la vez).

Lo que mejor le ha ido a PROBABLE son fechas conocidas. Cada empresa grande reporta cuatro veces al año y avisa la fecha semanas antes. LAB-51 probó 60 empresas: en las cinco sesiones previas sumaron +17 pb en 2022–24 y +2 en 2016–21, sin alcanzar (p 0,13). Tenía pocos casos. Esta prueba repite **solo esa regla en empresas que LAB-51 no miró**, unas 430.

## Datos

- Empresas del S&P 500 de hoy, cada una desde el día en que entró al índice, **sin las 60 de LAB-27 y LAB-51** (tampoco la otra clase de acción de la misma empresa).
- Fecha y hora de sus reportes: 8-K con ítem 2.02, julio de 2016 a 2024, de data.sec.gov. Entre dos a menos de 30 sesiones vale el primero.
- Precios diarios SIP ajustados de Alpaca. Nada de 2025 en adelante.

## Regla única

1. La sesión 0 es la primera que cierra después del reporte.
2. Comprar en el cierre de la sesión −6 y vender en el cierre de la −1. Se sale **antes** de que salga el reporte.
3. Se mide contra el promedio de todas las empresas del índice en esas mismas sesiones y se resta el costo de la empresa y de SPY.

## Prueba, una vez

Pasa si se cumplen las cuatro:

- 5.000 casos o más y ganancia neta positiva en todo el periodo, con p < 0,05 (signos al azar por mes);
- neta positiva en 2016–21 por separado;
- neta positiva en 2022–24 por separado;
- neta positiva en los reportes **previsibles**: los que cayeron a 7 días o menos de un año después (364 días) de otro reporte de la empresa. Es el control de que la fecha se podía saber al entrar (L-SUB1).

No se prueba otra ventana ni otro lado aunque queden cerca.

## Si pasa

Entra como pieza que se escucha, sin voto, y se anota en vivo con fechas publicadas de antemano. Ninguna orden. Antes de votar tendría que pasar los siete ataques del retador.

## Límites conocidos

- Faltan las empresas que salieron del índice. El promedio contra el que se mide tiene el mismo sesgo.
- El 8-K dice cuándo reportó, no cuándo anunció la fecha. El control de los previsibles lo aproxima.
- Los años ya se miraron en las otras 60 empresas; lo nuevo son las empresas, no las fechas.

```propuesta
{"id": "LAB-ER1", "mecanismo": "Antes de un reporte sube la atención y quienes venden en corto o cubren riesgo reducen posiciones; los que compran por atención empujan el precio en los días previos", "referencia": "Frazzini y Lamont (2007), The Earnings Announcement Premium and Trading Volume; Barber, De George, Lehavy y Trueman (2013), The earnings announcement premium around the globe", "informacion": "fecha y hora de los reportes de ganancias de unas 430 empresas de EE. UU., dato que no sale del precio", "frecuencia": "diaria", "variantes": 1, "n_esperado": 13000, "sigma": 0.035, "efecto_esperado": 0.0015}
```

## Adenda C7

Objeción: «LAB-51 ya no pasó; esto es insistir». Respuesta: insistir sería buscar otra ventana en las mismas empresas. Aquí la regla queda fija y cambian las empresas, con siete veces más casos; si no pasa, la idea se cierra. Otra: «con +17 pb y costos de unos 5 a 10, poco queda». Es cierto, y por eso se juzga lo neto.
