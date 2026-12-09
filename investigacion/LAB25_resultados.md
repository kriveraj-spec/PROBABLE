# LAB-25 · resultados

Generado por `herramientas/lab25.py` con el protocolo de la etiqueta `LAB-25`.

Ventanas de prueba a 1 sesión (2022–2024): 12032. Puntaje medio A 0.06805, B 0.06761. Cobertura A 89.4 %, B 89.1 %.

| activo | puntaje A | puntaje B | cobertura A | cobertura B | 2 h: puntaje A / B | 2 h: cobertura A / B |
|---|---:|---:|---:|---:|---|---|
| SPY | 0.04417 | 0.04396 | 87.5 % | 87.5 % | 0.01887 / 0.01890 | 88.4 / 87.9 % |
| QQQ | 0.06009 | 0.05978 | 88.6 % | 87.8 % | 0.02420 / 0.02431 | 89.7 / 88.6 % |
| IWM | 0.06076 | 0.06070 | 90.2 % | 91.1 % | 0.02483 / 0.02493 | 91.4 / 91.6 % |
| DIA | 0.03871 | 0.03855 | 87.5 % | 89.2 % | 0.01701 / 0.01689 | 86.2 / 86.4 % |
| XLE | 0.06789 | 0.06723 | 90.0 % | 90.8 % | 0.02610 / 0.02591 | 88.8 / 89.4 % |
| XLF | 0.04992 | 0.04923 | 88.0 % | 88.4 % | 0.01969 / 0.01963 | 86.9 / 86.8 % |
| XLK | 0.06497 | 0.06504 | 87.9 % | 86.4 % | 0.02558 / 0.02563 | 89.6 / 88.5 % |
| XLV | 0.03641 | 0.03613 | 88.4 % | 89.5 % | 0.01589 / 0.01566 | 87.0 / 88.7 % |
| TLT | 0.04592 | 0.04606 | 90.0 % | 87.5 % | 0.01545 / 0.01534 | 92.0 / 90.9 % |
| GLD | 0.04006 | 0.04010 | 89.0 % | 86.8 % | 0.01335 / 0.01328 | 91.1 / 89.7 % |
| CPER | 0.06309 | 0.06212 | 90.7 % | 88.7 % | 0.02029 / 0.02000 | 88.1 / 89.2 % |
| FCX | 0.11382 | 0.11251 | 89.9 % | 89.5 % | 0.03892 / 0.03853 | 90.4 / 90.8 % |
| SCCO | 0.10496 | 0.10399 | 89.9 % | 91.0 % | 0.03310 / 0.03276 | 92.0 / 92.7 % |
| NVDA | 0.14903 | 0.14843 | 90.6 % | 89.6 % | 0.05102 / 0.05118 | 88.9 / 88.0 % |
| AAPL | 0.07379 | 0.07324 | 91.8 % | 91.5 % | 0.02713 / 0.02727 | 86.6 / 87.7 % |
| MSFT | 0.07520 | 0.07475 | 90.4 % | 91.0 % | 0.02749 / 0.02744 | 90.2 / 90.3 % |

- **H1, B frente a A:** diferencia 0.000434 (positiva: B mejor), IC 95 % 0.000173 a 0.000682, p = 0.0003 con 192 conglomerados → **pasa**.
- **Adopción:** sí.

## Lectura

- **Resultado:** la mejora es pequeña (0,6 % del puntaje) pero muy consistente: 13 de 16 activos mejoran y p = 0,0003. La cobertura queda igual de bien calibrada.
- **A 2 horas:** queda prácticamente igual. Ahí la escala ya se reparte con el perfil del día.
- **Adopción, según el protocolo:**
  - El diario a 2 horas y la ficha usan la volatilidad realizada para los activos con volatilidad propia. El VIX se queda en los ETF de acciones.
  - En vivo, la media exponencial arranca con 5 días en vez de 20, para no esperar un mes. Ese arranque no se validó aparte; lo vigilan la escala aprendida y la confianza.
  - Se valida en vivo.
