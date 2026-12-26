# CX04-J · Acotar la reducción de riesgo a las dos horas que pronostica la memoria intradía

## Diez ideas antes de medir

1. Ajustar exclusivamente dos horas centrales con la escala en curso.
2. Frenar al abrir si la noche ya consumió la reserva diaria.
3. Separar alarmas que empiezan de madrugada de las que surgen al cierre.
4. Descontar del riesgo la parte que ya se realizó.
5. Desconfiar de una pausa si el diferencial de compra y venta se ensancha.
6. Dividir el día en presupuestos de pérdidas independientes.
7. Cobrar a cada pausa la subida perdida hasta la siguiente oportunidad.
8. Usar el último fallo de cobertura para ampliar el intervalo, sin vender.
9. Hacer que la memoria reconozca sesiones cortas antes de decidir.
10. Rechazar la señal si depende de cómo se marca la última vela.

Elijo 1 porque I convirtió una alarma en demasiadas jornadas sin posición.
LAB-38 mide cobertura. La prueba comprueba si esa escala permite proteger
una cartera con una pausa corta, sin otorgarle capacidad direccional.

## Regla congelada

Cartera SPY íntegra salvo 11:45–13:45 Nueva York en sesiones completas.
Barras SIP de SPY locales de 15 minutos sólo de 2016–24. Cierre de
barras iniciadas 11:30 y 13:30 para entrada y salida. Señal disponible
al cerrar 11:15 (franja 6). Margen de 30 minutos. Verificar calendario,
símbolo y velas completas. Si hay huecos detenerse sin inventar precios.
Sesiones reducidas siempre invertidas. Usar Stooq ajustado de H para
retorno total entre cierres, dividiendo por el factor SIP de dos horas
para obtener la parte externa. El ajuste de dividendos queda fuera de
la ventana. No mezclar niveles de los dos proveedores.

Perfil horario intradia.perfil fijado con enero a marzo de 2016.
Escala de LAB-38 con sigma de lab25.realizada de ayer en fracción
anual, RV de intradia.rv_sesion hasta franja 6 y peso acumulado hasta
6. Multiplicar sigma combinada por raíz de parte de franjas 9 a 16
dividida por 252, según fórmula sigma × sqrt(parte/252).
Desde abril de 2016 guardar pérdida simple de la ventana dividida por
esa escala. Cuantil 90 lineal de hasta 126 ventanas de jornadas completas
ya terminadas (mínimo 63), a suelo cero. Multiplicar por la escala
de hoy para dimensionar como H con presupuesto de 0,40 % del capital.
Ignorar el resultado de hoy hasta mañana. Nada de datos posteriores
para ajustar el perfil. Calibrar pasivo según H con primeras 63
decisiones válidas y retorno diario bruto que resulta de la pausa.
Dejar una sesión de margen antes de medir. Comparar pasivo y SPY
en el mismo tramo. Sin modificar diseño o juicio.

Apertura inicial y liquidación de la cartera como H. Para cada ventana
vender desde 100 % al peso decidido y regresar al 100 % tras la deriva.
Aplicar el mismo coste de H en ambos cambios y repetir con doble coste.
En el placebo desplazar sólo las decisiones de sesiones completas dentro
de cada año. Los otros requisitos de H siguen vigentes. 20.000 giros
con semilla de H para k=10. Umbral 0,05/110, resolución 1/20.001.
Anotar cobertura de pérdidas, sesiones en espera y días con pérdida
mayor del 1 %. La caída máxima se mide a cierre, no minuto a minuto.

Turno 10 del presupuesto de [CX04](CX04.md). Sin entrenamiento
con el futuro, años ya explorados. Sólo simulación, sin voto en el consejo.

```propuesta
{
  "id": "CX04-J",
  "mecanismo": "Acotar la reducción de riesgo a las dos horas que pronostica la memoria intradía",
  "informacion": "Escala de LAB-38 a las 11:15 y cuantil adaptativo de pérdida SPY entre 11:45 y 13:45",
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
