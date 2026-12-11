# LAB-37 · resultados

Generado por `herramientas/lab37.py` con el protocolo de la etiqueta `LAB-37`.

Ventanas a 5 sesiones (2022–2024): 7480. Puntaje medio A (escala aprendida) 0.11289, M (mezcla) 0.11360. Cobertura A 89.2 %, M 87.4 %.

| activo | puntaje A | puntaje M | cobertura A | cobertura M | w final |
|---|---:|---:|---:|---:|---:|
| SPY | 0.09396 | 0.09523 | 91.4 % | 84.9 % | 0.135 |
| QQQ | 0.12549 | 0.12428 | 90.8 % | 88.2 % | 0.278 |
| IWM | 0.14436 | 0.14500 | 86.8 % | 85.4 % | 0.379 |
| DIA | 0.08595 | 0.08504 | 89.3 % | 88.8 % | 0.351 |
| XLE | 0.15287 | 0.15194 | 90.1 % | 89.6 % | 0.401 |
| XLF | 0.11457 | 0.11426 | 90.9 % | 91.2 % | 0.845 |
| XLK | 0.13947 | 0.14872 | 86.9 % | 78.9 % | 0.039 |
| XLV | 0.08444 | 0.08435 | 88.9 % | 89.4 % | 0.700 |
| TLT | 0.09413 | 0.09375 | 87.3 % | 87.8 % | 0.696 |
| GLD | 0.09370 | 0.09342 | 89.4 % | 89.6 % | 0.565 |

Cobertura por año: 2022: A 90.4 %, M 88.1 %; 2023: A 88.9 %, M 87.4 %; 2024: A 88.2 %, M 86.6 %.

- A 1 sesión(es): puntaje A 0.05040, M 0.05066; cobertura A 89.8 %, M 88.9 %.
- A 2 sesión(es): puntaje A 0.07154, M 0.07211; cobertura A 89.4 %, M 88.3 %.

- **H1, M frente a A:** diferencia -0.000706 (positiva: M mejor), IC 95 % -0.001781 a 0.000253, p = 0.9193 con 120 conglomerados → **no pasa**.
- **Adopción:** no.
## Lectura

- **La mezcla no sirve en el rango diario:** empeora el puntaje (p 0,92) y baja la cobertura a 87,4 %. Se mantiene la escala aprendida vigente.
- **Por qué funciona a 2 horas y no a 5 sesiones [S]:** a 2 horas cada sesión vota con unas 17 ventanas casi independientes. A 5 sesiones vota una ventana por día, y las ventanas vecinas se solapan, así que los votos están muy correlacionados. En los años tranquilos el peso se va hacia la escala fija (XLK termina con w 0,04 y cubre 78,9 %) y queda angosto cuando vuelve la volatilidad.
- **Control:** LAB-35 se reprodujo idéntico con los mismos archivos (p 0,8055).
- **Pre-registro:** el protocolo y el código se publicaron en la rama (commit bf8e7e3) antes de correr. La etiqueta `LAB-37` se creó en local; desde la sesión en la nube no se pueden subir etiquetas.
