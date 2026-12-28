# LAB-PO1 · resultados

Generado por `herramientas/labpo1.py`, con precios de 2019–2021. No mira qué idea gana.

- **Ruido:** el error típico de una idea con un solo activo es 49.4 pb; con canasta, 14.6 pb.
- **Lo que tendría que ganar para pasar** (nivel 1e-05): 210.7 pb con un activo y 62.3 pb con canasta, antes de costos. La canasta cuesta 10.7 pb.
- **Falsas alarmas** en 5694 pruebas donde no puede haber nada: 4.9 % bajo 0,05; 0.88 % bajo 0,01; 0.088 % bajo 0,001.

| Ganancia verdadera | La detecta con un activo | La detecta con canasta |
|---|---:|---:|
| 10 pb | 0 % | 0 % |
| 20 pb | 0 % | 3 % |
| 40 pb | 1 % | 24 % |
| 80 pb | 7 % | 64 % |

**Prueba honrada:** sí. **Mitad de ruido o menos:** sí. **Se adopta.**
