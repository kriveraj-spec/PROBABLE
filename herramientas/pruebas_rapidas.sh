#!/usr/bin/env bash
# Todas las pruebas, repartidas por archivo entre los núcleos. Corre lo mismo que `pytest`, solo que en paralelo.
#   bash herramientas/pruebas_rapidas.sh                 todas
#   bash herramientas/pruebas_rapidas.sh tests/test_a.py  solo esos archivos (para repetir lo que falló)
# Sin torch instalado (entorno_nube.sh) omite test_lab11.py y lo dice; en CI y en la laptop sí corre.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python; [ -x "$PY" ] || PY=.venv/Scripts/python.exe
# Antes de fijar los hilos: nproc obedece a OMP_NUM_THREADS y devolvería 1.
nucleos=$(nproc 2>/dev/null || echo 4)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
if [ $# -gt 0 ]; then archivos=("$@"); else archivos=(tests/test_*.py); fi
if ! "$PY" -c "import importlib.util as u, sys; sys.exit(u.find_spec('torch') is None)"; then
  resto=(); for a in "${archivos[@]}"; do [ "$(basename "$a")" = test_lab11.py ] && echo "omitida (sin torch): $a" || resto+=("$a"); done
  archivos=("${resto[@]}")
fi
[ ${#archivos[@]} -gt 0 ] || { echo "Nada que probar."; exit 1; }
salida=$(mktemp -d); trap 'rm -rf "$salida"' EXIT
export PY salida
# Cada archivo es un proceso; su registro solo se muestra si falla.
if printf '%s\0' "${archivos[@]}" | xargs -0 -n 1 -P "$nucleos" bash -c '
  r="$salida/$(basename "$0").log"
  SECONDS=0; "$PY" -m pytest -o addopts= -q -p no:cacheprovider "$0" >"$r" 2>&1 || { mv "$r" "$r.falla"; exit 1; }; echo "$SECONDS $0" >"$salida/$(basename "$0").seg"'; then estado=0; else estado=1; fi
shopt -s nullglob
for f in "$salida"/*.falla; do echo "=== FALLA $(basename "$f" .log.falla)"; tail -n 60 "$f"; done
pasaron=$(cat "$salida"/*.log /dev/null | grep -oE '^[0-9]+ passed' | awk '{s+=$1} END {print s+0}')
echo "${#archivos[@]} archivos, $pasaron pruebas pasaron en los archivos sin fallas."
echo "Más lentos (s): $(cat "$salida"/*.seg /dev/null | sort -rn | head -5 | tr "\n" ";")"
exit $estado
