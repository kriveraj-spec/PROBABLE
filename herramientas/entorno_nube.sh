#!/usr/bin/env bash
# Entorno rápido para la nube (GitHub Actions, rutinas de Claude y sesiones remotas): las mismas versiones de uv.lock
# sin PyTorch ni sus librerías CUDA (más de 4 GB que solo usa LAB-11 en la laptop). `--no-install-package torch` solo
# quita torch y deja las librerías CUDA, por eso la lista sale del propio uv.lock.
#   bash herramientas/entorno_nube.sh        → después, `uv run --no-sync python -m …`
set -euo pipefail
cd "$(dirname "$0")/.."
omitir=()
while read -r p; do omitir+=(--no-install-package "$p"); done \
  < <(sed -nE 's/^name = "(torch|cuda-[a-z0-9-]+|nvidia-[a-z0-9-]+|triton)"$/\1/p' uv.lock | sort -u)
uv sync --locked "${omitir[@]}" "$@"
