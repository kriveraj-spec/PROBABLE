# El hilo de PROBABLE

Escrito por ella el 2027-01-02 06:54 (UTC). Cada resultado le deja una pregunta y la prueba sola. Reglas en `probable/flujo.py`. Simulación con historia: nada de esto opera.

De 273 preguntas, 7.3 % pasó la primera parte del examen; de las ideas sueltas, 1.2 %. Que sea más no prueba nada: con precios al azar también pasa (5,6 % contra 1,2 %), porque salen de lo que ya se veía bien en esos años. Lo que cuenta es el examen con años que no miré: aguantaron 1 de 20, y por suerte aguanta 1 de cada 20.

## Lo último que se preguntó

- **Vio:** Vender DIA 1 cierre(s) después de que su RSI de 2 sesiones cae bajo 10, solo si el activo está a menos de 2 % de su máximo de un año, y mantener 3 sesión(es): ganó, pero solo se dio 17 veces. ¿Sigue ganando con más casos?
  **Probó:** Vender DIA 1 cierre(s) después de que su RSI de 2 sesiones cae bajo 10, y mantener 3 sesión(es). **Respuesta:** no (-8 pb por operación, p 0.27). Fin de este hilo.
- **Vio:** Comprar las fondos de sectores más cerca de su máximo del año contra su grupo entero 1 cierre(s) después de que SPY cae más de 2 veces lo normal en un día, solo si SPY está sobre su media de 50 sesiones, y mantener 5 sesión(es): ganó, pero solo se dio 12 veces. ¿Sigue ganando con más casos?
  **Probó:** Comprar las fondos de sectores más cerca de su máximo del año contra su grupo entero 1 cierre(s) después de que SPY cae más de 2 veces lo normal en un día, y mantener 5 sesión(es). **Respuesta:** no (+6 pb por operación, p 0.32). Fin de este hilo.
- **Vio:** Vender KRE el mismo día del evento (vencimiento trimestral de futuros y opciones), y mantener 3 sesión(es): solo ganó en la segunda mitad de los seis años. ¿Depende de cómo está el mercado?
  **Probó:** Vender KRE el mismo día del evento (vencimiento trimestral de futuros y opciones), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es). **Respuesta:** no alcanzan los casos (14).
- **Vio:** Comprar TSLA contra TLT 3 sesión(es) antes del evento (aportes quincenales a planes de jubilación (día 15)), y mantener 1 sesión(es): casi. Si es real, entrar un día antes o después también debería ganar algo. ¿Pasa?
  **Probó:** Comprar TSLA contra TLT 5 sesión(es) antes del evento (aportes quincenales a planes de jubilación (día 15)), y mantener 1 sesión(es). **Respuesta:** no (-48 pb por operación, p 0.93). Fin de este hilo.
- **Vio:** Vender SPY 1 cierre(s) después de que su RSI de 2 sesiones cae bajo 10, solo si el activo está a menos de 2 % de su máximo de un año, y mantener 3 sesión(es): solo ganó en la segunda mitad de los seis años. ¿Depende de cómo está el mercado?
  **Probó:** Vender DIA 1 cierre(s) después de que su RSI de 2 sesiones cae bajo 10, solo si el activo está a menos de 2 % de su máximo de un año, y mantener 3 sesión(es). **Respuesta:** no alcanzan los casos (17).
- **Vio:** Comprar TSLA contra TLT 3 sesión(es) antes del evento (aportes quincenales a planes de jubilación (día 15)), solo si el activo está a menos de 2 % de su máximo de un año, y mantener 1 sesión(es): ganó, pero solo se dio 8 veces. ¿Sigue ganando con más casos?
  **Probó:** Comprar TSLA contra TLT 3 sesión(es) antes del evento (aportes quincenales a planes de jubilación (día 15)), y mantener 1 sesión(es). **Respuesta:** algo, no lo suficiente (+94 pb por operación, p 0.05).
- **Vio:** Vender XLU 5 sesión(es) antes del evento (sesión antes de un feriado bursátil), solo si el activo está a menos de 2 % de su máximo de un año, y mantener 2 sesión(es): ganó, pero solo se dio 16 veces. ¿Sigue ganando con más casos?
  **Probó:** Vender XLU 5 sesión(es) antes del evento (sesión antes de un feriado bursátil), y mantener 2 sesión(es). **Respuesta:** no (+13 pb por operación, p 0.09). Fin de este hilo.
- **Vio:** Vender las empresas grandes con mejor semana contra su grupo entero 2 sesión(es) antes del evento (informe de empleo (8:30 NY)), solo si SPY está bajo su media de 50 sesiones, y mantener 1 sesión(es): ganó, pero solo se dio 16 veces. ¿Sigue ganando con más casos?
  **Probó:** Vender las empresas grandes con mejor semana contra su grupo entero 2 sesión(es) antes del evento (informe de empleo (8:30 NY)), y mantener 1 sesión(es). **Respuesta:** no (-2 pb por operación, p 0.19). Fin de este hilo.
- **Vio:** Comprar las empresas grandes con mejor año contra su grupo entero 1 sesión(es) después del evento (último día hábil del mes), solo si SPY está bajo su media de 50 sesiones, y mantener 3 sesión(es): ganó, pero solo se dio 13 veces. ¿Sigue ganando con más casos?
  **Probó:** Comprar las empresas grandes con mejor año contra su grupo entero 1 sesión(es) después del evento (último día hábil del mes), y mantener 3 sesión(es). **Respuesta:** no (-2 pb por operación, p 0.29). Fin de este hilo.
- **Vio:** Vender XLF 1 sesión(es) después del evento (vencimiento trimestral de futuros y opciones), y mantener 3 sesión(es): solo ganó en la primera mitad de los seis años. ¿Depende de cómo está el mercado?
  **Probó:** Vender XLF 1 sesión(es) después del evento (vencimiento trimestral de futuros y opciones), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es). **Respuesta:** no alcanzan los casos (13). Fin de este hilo.
- **Vio:** Seguir el movimiento de 5 sesiones de ORCL 1 cierre(s) después de que sube tres sesiones seguidas, y mantener 2 sesión(es): casi. Si es real, entrar un día antes o después también debería ganar algo. ¿Pasa?
  **Probó:** Seguir el movimiento de 5 sesiones de ORCL 2 cierre(s) después de que sube tres sesiones seguidas, y mantener 2 sesión(es). **Respuesta:** no (+15 pb por operación, p 0.25). Fin de este hilo.
- **Vio:** Comprar las empresas grandes más lejos de su máximo del año contra su grupo entero 2 sesión(es) antes del evento (publicación del IPC (inflación, 8:30 NY)), solo si SPY está sobre su media de 50 sesiones, y mantener 1 sesión(es): solo ganó en la segunda mitad de los seis años. ¿Depende de cómo está el mercado?
  **Probó:** Comprar las fondos de sectores más lejos de su máximo del año contra su grupo entero 2 sesión(es) antes del evento (publicación del IPC (inflación, 8:30 NY)), solo si SPY está sobre su media de 50 sesiones, y mantener 1 sesión(es). **Respuesta:** no (+1 pb por operación, p 0.19). Fin de este hilo.
- **Vio:** Vender las empresas grandes con mejor semana contra su grupo entero 1 sesión(es) después del evento (sesión después de un feriado bursátil), solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 2 sesión(es): solo ganó en la segunda mitad de los seis años. ¿Depende de cómo está el mercado?
  **Probó:** Vender las fondos de sectores con mejor semana contra su grupo entero 1 sesión(es) después del evento (sesión después de un feriado bursátil), solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 2 sesión(es). **Respuesta:** no (+4 pb por operación, p 0.21). Fin de este hilo.
- **Vio:** Vender las fondos de sectores con mejor semana contra su grupo entero 1 sesión(es) antes del evento (anuncio del reembolso trimestral del Tesoro), solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 1 sesión(es): casi. Si es real, entrar un día antes o después también debería ganar algo. ¿Pasa?
  **Probó:** Vender las fondos de sectores con mejor semana contra su grupo entero 2 sesión(es) antes del evento (anuncio del reembolso trimestral del Tesoro), solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 1 sesión(es). **Respuesta:** no (-13 pb por operación, p 0.57). Fin de este hilo.
- **Vio:** Vender DIA 2 cierre(s) después de que su MACD cruza hacia abajo, solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 2 sesión(es): funcionó. ¿Es verdad o es suerte de ese mercado? Tendría que verse también en uno parecido
  **Probó:** Vender SPY 2 cierre(s) después de que su MACD cruza hacia abajo, solo si HYG contra IEF está sobre su media de 50 sesiones, y mantener 2 sesión(es). **Respuesta:** no (+1 pb por operación, p 0.22). Fin de este hilo.

## Lo que quiere saber ahora (1 en la cola)

- Vender KRE el mismo día del evento (vencimiento trimestral de futuros y opciones), solo si su volatilidad de 20 sesiones está sobre su mediana histórica, y mantener 3 sesión(es): ganó, pero solo se dio 14 veces. ¿Sigue ganando con más casos?
