# LAB-24 · resultados

Generado por `herramientas/lab24.py` con el protocolo de la etiqueta `LAB-24`.

Ventanas de prueba (2022–2024): 11255; con reporte: 682 (6.1 %). Puntaje medio A 0.15801, B 0.15692.

| h | ventana | cobertura A | cobertura B |
|---:|---|---:|---:|
| 1 | normal | 91.2 % | 90.5 % |
| 1 | reporte | 72.6 % | 91.1 % |
| 2 | normal | 89.8 % | 88.6 % |
| 2 | reporte | 70.4 % | 93.0 % |
| 5 | normal | 90.8 % | 88.3 % |
| 5 | reporte | 79.3 % | 94.9 % |

Factor de ensanchamiento en ventanas de reporte (calibrado hasta 2021): h=1: 2.22, h=2: 2.22, h=5: 1.99.

- **H1, B frente a A:** diferencia 0.001092 (positiva: B mejor), IC 95 % -0.001669 a 0.004289, p = 0.2492 con 60 conglomerados → **no pasa**.
- **Cobertura de B en ventanas de reporte:** 93.7 % (A: 75.7 %).
- **Adopción:** no.

## Lectura

- **Resultado global:** el puntaje mejora poco y no alcanza significancia (p 0,25). No se adopta.
- **Por qué no alcanza:** las ventanas con reporte son solo 6 % del total. Además, quitar los reportes de la calibración estrecha un poco las ventanas normales, y eso compensa casi toda la mejora.
- **Lo descriptivo sí es claro:** con el método actual, el rango acierta solo 73 % a 1 día cuando hay reporte, frente a 91 % en días normales.
- **Qué hace el agente:** la ficha ya avisa en acciones individuales que hay que revisar la fecha del reporte, y ahora muestra la fecha esperada del próximo. El rango no se cambia sin evidencia.
