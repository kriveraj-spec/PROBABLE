# LAB-RT2 · Retar la víspera de la Fed (protocolo)

Escrito el 25-dic-2026 antes de correr. LAB-RT1 no pudo atacarla porque entra y sale a una hora del día. Es la señal con más
peso del consejo, así que es la que más falta hace intentar romper.

## Qué se mide

- **2016–2024:** la regla tal cual (LAB-44 H2): SPY, QQQ, IWM y DIA a partes iguales, de las 14:00 de la víspera a las 13:45
  del día del anuncio, con velas de 15 minutos SIP. Los demás días se miden igual.
- **1994–2015:** no hay velas gratis de esos años. Se usa del cierre de la víspera al cierre del día con los sustitutos de
  LAB-ML1. **No es la misma ventana:** pierde dos horas de la víspera e incluye las dos horas después del anuncio. Si gana,
  apoya la idea; no la demuestra.
- 2025 en adelante no se toca. Costos de las cuatro patas incluidos.

## Los siete ataques

Los mismos seis primeros de [LAB-RT1](LAB_RT1.md), con el mismo código, umbrales y semilla: años viejos, costos dobles, sin
su suerte, fecha corrida, todas las épocas y sin las crisis. El séptimo, «sin muletas», cambia porque la regla no usa filtro
ni cambia de lado: aquí aguanta si gana neto **en cada uno de los cuatro índices por separado** en 2016–2024.

## Qué cambia (solo puede quitar peso)

- Si falla el ataque 1 o aguanta menos de 4, la pieza `fed` recibe una duda escrita: la regla del consejo le quita la mitad
  del peso.
- Pasar los siete **no** sube el peso.
- El libro paper de la Fed no se toca pase lo que pase: su primera orden está prevista para enero y la decide Rivera.

Lo que ya se sabía: la subida previa al anuncio está publicada con datos de 1994 a 2011 (Lucca y Moench, 2015), así que el
ataque 1 no es ciego. Por eso el informe muestra aparte 2012–2015, los años posteriores a esa muestra. LAB-44 ya
había mostrado que entre 2016 y 2019 la ventaja fue chica (+8 pb antes de costos).
