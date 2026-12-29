#!/usr/bin/env bash
# Compila blood/probable.blood (dos simulaciones pesadas). Es opcional: sin esto, PROBABLE hace lo mismo en Python.
#   bash herramientas/compilar_blood.sh
# Blood es muy nuevo y cambia sin avisar: la versión y su huella van fijas. Se baja a la caché del usuario, sin tocar el
# sistema, y corre sin las variables de entorno (claves) de quien lo llama. Solo Linux x86-64, con Clang 16 o más.
set -euo pipefail
cd "$(dirname "$0")/.."
V=0.0.26
HUELLA=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6
[ "$(uname -sm)" = "Linux x86_64" ] || { echo "Blood solo se compila en Linux x86-64; se sigue con Python."; exit 1; }
base="${XDG_CACHE_HOME:-$HOME/.cache}/probable-blood"
if [ ! -x "$base/$V/blood" ]; then
  mkdir -p "$base"
  tmp=$(mktemp -d "$base/baja.XXXXXX"); trap 'rm -rf "$tmp"' EXIT
  curl -fsSL --retry 3 -o "$tmp/b.tar.gz" "https://github.com/anomalyco/blood/releases/download/v$V/blood-$V-linux-x86_64.tar.gz"
  echo "$HUELLA  $tmp/b.tar.gz" | sha256sum -c --quiet
  mkdir "$tmp/x" && tar -xzf "$tmp/b.tar.gz" -C "$tmp/x"
  chmod +x "$tmp/x/blood" && mv "$tmp/x" "$base/$V"
fi
huella=$(cat blood/package.blood blood/probable.blood | tr -d '\r' | sha256sum | cut -c1-16)
mkdir -p blood/compilado "$base/casa"
sale="$PWD/blood/compilado/probable-$huella.so"
(cd blood && env -i HOME="$base/casa" PATH=/usr/bin:/bin BLOOD_TOOLCHAIN=local "$base/$V/blood" build probable --emit cdylib --opt 3 -o "$sale.nuevo")
mv "$sale.nuevo" "$sale"
echo "Listo: $sale"
