#!/usr/bin/env bash
# Installe pitch-replay (MIT, Sujar Henry) dans externe/, à une version fixée et testée.
#   outils/installer-pitch-replay.sh            rejouer / exporter des données de tracking
#   outils/installer-pitch-replay.sh extract    + extraction depuis une vidéo (torch, lourd)
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=ad04c016ee34b46ac389d6dbb6d4b2e926fe9077
D=externe/pitch-replay
command -v uv >/dev/null || { echo "uv est requis : https://docs.astral.sh/uv/"; exit 1; }
if [ ! -d "$D/.git" ]; then
  mkdir -p externe
  git clone -q https://github.com/Sujar-Henry/pitch-replay "$D"
fi
git -C "$D" checkout -q "$VERSION"
cd "$D"
[ -d .venv ] || uv venv -q --python 3.12
if [ "${1:-}" = extract ]; then uv pip install -q -e ".[extract]"; else uv pip install -q -e .; fi
.venv/bin/pitch-replay --help >/dev/null || {
  echo "Installé, mais le rendu ne démarre pas. Sous Linux : apt-get install -y libegl1 libgl1"; exit 1; }
echo "OK : $D/.venv/bin/pitch-replay"
