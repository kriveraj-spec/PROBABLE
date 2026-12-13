# Comprobación adicional de SPY y fuente prospectiva

Corrida retrospectiva de diseño con parámetros del PR #72 congelados. Archivo fuente: los doce CSV spy-*.2015.csv de [equity-minute-data](https://github.com/erikmattheis/equity-minute-data/tree/1e03f34c7991df5b7f07887bafb425d494ffc5f3). Muestra del 27 de marzo al 2 de julio de 2015. Se interpretó el horario sin zona 08:30–14:59 como hora de Chicago (09:30–15:59 en Nueva York) y la marca como inicio del minuto. Es una inferencia basada en las 390 barras de cada sesión. Sin redistribuir precios.

Concatenar los CSV, conservar minuto/apertura/cierre, quitar duplicados idénticos, excluir minutos contradictorios (0 encontrados). Agregar primera apertura y último cierre en bloques con 15 minutos distintos completos: 1768 barras, 68 sesiones. Convertir al parquet habitual con symbol=SPY. Ejecutar herramientas.estres_spy y herramientas.rango_spy con --corte 2015-07-02T16:00:00-04:00.

320 ventanas después de formación. Mantener 301, reducir 17 y salir 2. Con apertura simulada a los 15 minutos y 5 pb por lado: reducir −6,41 pb y salir −15,85 pb de media respecto de mantener en sus respectivas horas. Con 10 pb por lado, −11,41 y −25,86 pb. Menor puntuación de intervalo para la normal (0,005919) que para el modelo (0,006275); coberturas 74,7 % y 78,4 %. Apertura→última media hora: 28 de 67 frente a 27 de 67 de anticipar siempre una subida, un empate final. Continuación de la hora previa: 159 de 319 frente a 152 de 319. No se promueve la regla. Esta muestra es distinta de la de 2019–2020; sigue pendiente la corrida SIP 2016–2021 del estrés nuevo.

## Captura prospectiva

    uv run --locked python -m herramientas.rutina --sip-spy

Una invocación con credenciales locales y acceso SIP consulta barras de mercado cerradas de 15 min desde el 9-dic-2026, almacena en SQLite y al repetir refresca desde un día antes de la última barra. La fuente directa y el parquet local conservan diarios lógicos distintos. El informe identifica la fuente. Para registrar una ventana hay que invocar la rutina al inicio y llegar antes de que venza el primer minuto. Con un proceso iniciado después se pueden calificar observaciones existentes, pero no reconstruir una emisión puntual. El comando corre una vez. No activa un plan de datos ni un servicio permanente. El flujo se probó con un proveedor simulado; se requiere una observación real para verificar la puntualidad del proveedor y la autorización de la cuenta.
