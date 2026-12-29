---
name: probable
description: Cómo trabajar en PROBABLE con pocos tokens. Úsala al empezar cualquier tarea del repositorio (hipótesis LAB, pronóstico, ficha de activos, rutina diaria).
---

# Trabajar en PROBABLE

1. No leas carpetas enteras. Busca primero en el mapa: `grep -n "<palabra>" coordinacion/MAPA.md`.
   - `MOD`: módulos.
   - `CMD`: comandos.
   - `HIP`: hipótesis con su resultado.
   - `REGLA`: reglas fijas.
   - `DOC`: documentos clave.
2. Abre solo el archivo que el mapa señala, y solo la parte que necesitas (`grep -n` y luego un rango).
3. ¿Una idea nueva? Antes de proponerla, busca si ya se probó: `grep -in "<tema>" coordinacion/MAPA.md coordinacion/contexto/lecciones.md`.
4. Flujo de una hipótesis, en este orden:
   1. Escribe `investigacion/LABN.md` con la adenda C7.
   2. Pásalo por `herramientas.etiquetar.comprobar`.
   3. Agrégala al registro.
   4. Corre `probable.explicador`, haz el commit y etiquétala.
   5. Corre el estudio y registra la evidencia.
   6. Corre `probable.explicador` otra vez. También regenera el mapa.
   7. Actualiza la memoria y las lecciones, y abre el PR.
5. Si cambias módulos, corre `uv run python -m herramientas.mapa` para que el mapa siga al día.
6. En la nube: entorno con `bash herramientas/entorno_nube.sh` y pruebas con `bash herramientas/pruebas_rapidas.sh` (acepta archivos sueltos para repetir solo lo que falló).
7. Simulaciones pesadas: `bash herramientas/compilar_blood.sh` compila en Blood el remuestreo del laboratorio y las miles de cuentas (Linux). Es opcional: sin eso corren en Python con los mismos números. Antes de pasar otro cálculo a Blood, mide y prueba primero NumPy; no lo uses en lo que manda órdenes. Ver `probable/blood.py`.
